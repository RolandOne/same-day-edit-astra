"""Resolve local footage and authorized online video excerpts into an assemble.py plan."""

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

# Single public video pages only. Drop tracking parameters before logging or fetching.
PAGES = {
    "youtube.com": r"/(?:watch|shorts|live)/([\w-]{11})",
    "facebook.com": r"/(?:reel/\d+|share/[rv]/[\w-]+|(?:[\w.-]+/)?videos/\d+)",
    "instagram.com": r"/(?:reel|p)/[\w-]+",
    "dailymotion.com": r"/video/([a-zA-Z0-9]+)(?:_[\w-]+)?",
}


def canonical(url):
    if not isinstance(url, str):
        raise ValueError("Expected a video page URL")
    parts = urlsplit(url)
    host = re.sub(r"^(?:www\.|m\.)", "", parts.netloc.lower())
    if parts.scheme != "https" or not parts.netloc.isascii():
        raise ValueError("Use a public HTTPS video page")
    path = parts.path.rstrip("/")
    if host == "youtu.be":
        host, path = "youtube.com", "/watch" + path
    if host in ("facebook.com", "youtube.com") and path == "/watch":
        video = parse_qs(parts.query).get("v", [""])[0]
        if host == "facebook.com" and re.fullmatch("[0-9]+", video):
            return "https://www.facebook.com/watch/?v=" + video
        path = "/watch/" + video
    match = re.fullmatch(PAGES.get(host, r"(?!)"), path, re.ASCII)
    if not match:
        raise ValueError("Unsupported URL. Use a single public video page or a supplied file")
    if host == "youtube.com":
        return "https://www.youtube.com/watch?v=" + match[1]
    if host == "dailymotion.com":
        return "https://www.dailymotion.com/video/" + match[1]
    return "https://www." + host + path + "/"


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def probe(path):
    if not path.is_file():
        raise ValueError(f"Missing footage: {path.name}")
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path
    ], stderr=subprocess.DEVNULL)
    info = json.loads(raw)
    streams = info["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    if video is None:
        raise ValueError("Expected a video stream")
    duration = float(video.get("duration") or info["format"].get("duration") or 0)
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("No measurable video duration")
    return dict(width=video["width"], height=video["height"], duration=duration,
                fps=video.get("avg_frame_rate"), audio=any(s["codec_type"] == "audio" for s in streams))


def ytdlp(url, *opts):
    cmd = ["yt-dlp", "--ignore-config", "--no-plugin-dirs", "--no-remote-components",
           "--no-cache-dir", "--no-playlist", "--playlist-end", "1", "--no-progress",
           "--socket-timeout", "20", "--retries", "1", *opts, "--", url]
    try:
        return subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=600)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        # Network errors can contain temporary URLs, cookies or query parameters.
        raise ValueError("Video unavailable or section fetch failed. Check the page and range "
                         "or use an authorized local copy") from exc


def download(url, start, end, height, folder):
    info = json.loads(ytdlp(url, "--skip-download", "--dump-single-json"))
    if (info.get("_type", "video") != "video" or info.get("is_live") or info.get("is_drm")
            or info.get("has_drm") or info.get("availability") in {"private", "premium_only", "subscriber_only", "needs_auth"}):
        raise ValueError("Only individual, non-live, unprotected video clips are supported")
    title = info.get("title") or ""
    if (info.get("track") or info.get("artist") or info.get("album")
            or "Music" in (info.get("categories") or [])
            or re.search(r"\b(official audio|music video|lyrics?|soundtrack|visualizer)\b", title, re.I)):
        raise ValueError("Music reference only. Use a supplied recording or authorized library")
    if info.get("duration") and end > float(info["duration"]) + 0.1:
        raise ValueError("Section ends after source duration")
    fmt = f"bv[height<={height}]+ba/b[height<={height}]/bv[height<={height}]/b[height<=?{height}]"
    ytdlp(url, "-f", fmt, "--download-sections", f"*{start:.6f}-{end:.6f}",
          "--force-keyframes-at-cuts", "--merge-output-format", "mkv",
          "-o", str(folder / "clip.%(ext)s"))
    files = list(folder.glob("clip.*"))
    if len(files) != 1 or files[0].suffix not in (".mp4", ".webm", ".mkv", ".mov"):
        raise ValueError("Expected a single completed video file")
    return files[0], dict(title=title, uploader=info.get("uploader"), video_id=info["id"],
                          retrieved=datetime.now(timezone.utc).isoformat())


def resolve_remote(shot, start, end, cache, fetch):
    url = canonical(shot["url"])
    height = shot.get("max_height", 1080)
    if type(height) is not int or height <= 0:
        raise ValueError("max_height must be a positive integer")
    if (not isinstance(shot.get("rights"), str)
            or shot["rights"].strip().lower() in {"", "unknown", "unverified", "pending", "public", "tbd"}):
        raise ValueError("Document the authorization for this footage in rights")
    request = dict(url=url, start=start, end=end, max_height=height)
    key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
    receipt = cache / (key + ".json")
    if receipt.exists():
        saved = json.loads(receipt.read_text())
        path = cache / saved["file"]
        if (saved["request"] != request or path.parent != cache or path.is_symlink()
                or not path.is_file() or sha(path) != saved["sha256"]):
            raise ValueError("Cache mismatch. Inspect the receipt or use a fresh cache")
        return path, saved
    if not fetch:
        raise ValueError("No cached excerpt. Use a local file or --fetch for authorized non-music footage")
    cache.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=cache) as temp:
        folder = Path(temp)
        staged, metadata = download(url, start, end, height, folder)
        measured = probe(staged)
        if measured["height"] > height or abs(measured["duration"] - (end - start)) > 0.15:
            raise ValueError("Downloaded size or duration differs from the requested section")
        digest = sha(staged)
        path = cache / (digest + staged.suffix)
        if path.exists():
            if path.is_symlink() or sha(path) != digest:
                raise ValueError("Existing media failed integrity check")
        else:
            staged.replace(path)
        saved = dict(request=request, file=path.name, sha256=digest, **measured, **metadata)
        tmp = folder / "receipt.json"
        tmp.write_text(json.dumps(saved, indent=2) + "\n")
        tmp.replace(receipt)
    return path, saved


def prepare(plan, output, cache=None, fetch=False):
    plan, output = plan.resolve(), output.resolve()
    cache = (cache or plan.parent / "media" / "astra-cache").resolve()
    spec = json.loads(plan.read_text(encoding="utf-8"))
    size, shots = spec["size"], spec["shots"]
    if (not isinstance(size, list) or len(size) != 2
            or not all(type(n) is int and n > 0 and n % 2 == 0 for n in size)):
        raise ValueError("Use two positive even output dimensions")
    fps = spec["fps"]
    if not isinstance(shots, list) or not shots or type(fps) is not int or fps <= 0:
        raise ValueError("Expected shots and a positive integer fps")
    if output.exists():
        raise ValueError("Choose a new output folder")
    local, inputs, records = {}, [], []
    for index, shot in enumerate(shots, 1):
        try:
            a, b = shot["in"], shot["out"]
            if (not all(type(t) in (int, float) and math.isfinite(t) for t in (a, b))
                    or a < 0 or round((b - a) * fps) < 1):
                raise ValueError("Use nonnegative source seconds and at least one frame")
            if "file" in shot:
                path = (plan.parent / shot["file"]).resolve()
                if path not in local:
                    local[path] = dict(**probe(path), sha256=sha(path))
                details = local[path].copy()
                if b > details["duration"] + 0.0001:
                    raise ValueError("Local range exceeds video duration")
                start, end = a, b
                if "url" in shot:
                    details["origin"] = canonical(shot["url"])
            else:
                path, details = resolve_remote(shot, float(a), float(b), cache, fetch)
                start, end = 0, min(b - a, details["duration"])
                if round(end * fps) < 1:
                    raise ValueError("Downloaded range is shorter than one frame")
            inputs.append({"file": os.path.relpath(path, output), "in": start, "out": end})
            records.append(dict(**details, shot=index, source_in=a, source_out=b,
                                credit=shot.get("credit"), rights=shot.get("rights"), local=inputs[-1]))
        except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError) as exc:
            raise ValueError(f"Shot {index}: {exc}") from exc
    result = dict(size=size, fps=fps, shots=inputs)
    output.mkdir(parents=True)
    for name, data in [("sources.json", records), ("plan.json", result)]:
        (output / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {len(inputs)} shots in {output}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("plan", type=Path)
    cli.add_argument("output", type=Path, help="Fresh directory for plan.json and sources.json")
    cli.add_argument("--cache", type=Path, help="Defaults to media/astra-cache beside the source plan")
    cli.add_argument("--fetch", action="store_true", help="Retrieve missing authorized non-music video sections")
    args = cli.parse_args()
    try:
        prepare(args.plan, args.output, args.cache, args.fetch)
    except (OSError, KeyError, TypeError, ValueError) as error:
        cli.error(str(error))
