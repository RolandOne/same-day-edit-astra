"""Decode a video, sample shots and check optional delivery targets."""

import argparse
import hashlib
import json
import re
import subprocess
from fractions import Fraction
from pathlib import Path


def samples(cuts, count):
    if cuts is None:
        return sorted({round(i * (count - 1) / 23) for i in range(24)})
    rows = json.loads(cuts.read_text())
    starts = [row[0] if isinstance(row, list) else row for row in rows]
    if not starts or any(type(x) is not int for x in starts) or starts[0] != 0:
        raise ValueError("Expected integer shot starts beginning at frame 0")
    if starts != sorted(set(starts)) or starts[-1] >= count:
        raise ValueError("Shot starts must increase and precede the last frame boundary")
    return [(a + b) // 2 for a, b in zip(starts, starts[1:] + [count])]


def measure(file, video_index, has_audio):
    run = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-hide_banner",
            "-xerror",
            "-nostats",
            "-i",
            file,
            "-map",
            f"0:{video_index}",
            *(["-map", "0:a:0", "-af", "ebur128=peak=true:framelog=verbose"] if has_audio else []),
            "-f",
            "null",
            "-",
        ],
        stderr=subprocess.PIPE,
        text=True,
    )
    if run.returncode:
        raise SystemExit(run.stderr[-1500:])
    if not has_audio:
        return None, None
    summary = run.stderr.split("Summary:")[-1]
    values = [
        re.search(pattern, summary)
        for pattern in (r"I:\s*(-?[0-9.]+) LUFS", r"Peak:\s*(-?[0-9.]+) dBFS")
    ]
    if "Peak: " in summary and "-inf" in summary:
        return None, None
    if not all(values):
        raise SystemExit("Missing or silent audio, or no EBU R128 summary")
    return [float(m[1]) for m in values]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("video", type=Path)
    cli.add_argument("new_folder", type=Path)
    cli.add_argument(
        "--cuts", type=Path, help="JSON array of zero-based shot start frames or rows beginning with a frame number"
    )
    cli.add_argument("--frames", type=int, help="Intended total decoded frame count")
    cli.add_argument(
        "--at",
        type=float,
        action="append",
        default=[],
        help="Also sample a key moment in seconds (repeatable)",
    )
    cli.add_argument(
        "--profile",
        choices=["general", "vertical"],
        default="general",
        help="Vertical requires 9:16 H.264 with 48 kHz stereo AAC and audio level targets",
    )
    cli.add_argument("--aspect", help="Expected display ratio, e.g. 16:9, 4:5 or 1:1")
    cli.add_argument(
        "--audio",
        choices=["auto", "required", "none"],
        default="auto",
        help="Require, forbid or automatically detect an audio stream",
    )
    cli.add_argument("--fps", type=Fraction, help="Expected average fps, e.g. 25 or 30000/1001")
    cli.add_argument("--lufs", type=float, help="Integrated audio target, tolerance ±1 LU")
    cli.add_argument("--peak", type=float, help="Maximum true peak in dBTP")
    args = cli.parse_args()
    if args.profile == "vertical":
        if args.audio == "none" or args.aspect not in (None, "9:16"):
            cli.error("Use the general profile for silent or non-vertical exports")
        args.audio, args.aspect = "required", "9:16"
        args.lufs = -14 if args.lufs is None else args.lufs
        args.peak = -1.5 if args.peak is None else args.peak
    if args.audio == "none" and (args.lufs is not None or args.peak is not None):
        cli.error("Audio level targets require an audio track")
    file = args.video.resolve(strict=True)
    if args.new_folder.exists():
        cli.error("Use a new review folder")
    streams = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-of", "json", file]
        )
    )["streams"]
    v = next(
        (
            s
            for s in streams
            if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")
        ),
        None,
    )
    a = next((s for s in streams if s["codec_type"] == "audio"), None)
    if not v or not v.get("nb_read_frames"):
        cli.error("Expected a decodable video stream")
    rate = v["avg_frame_rate"]
    fps = float(Fraction(rate if rate not in ("0/0", "0/1") else v["r_frame_rate"]))
    count = int(v["nb_read_frames"])
    if fps <= 0 or count < 1:
        cli.error("Cannot determine frame rate or frame count")
    sar = v.get("sample_aspect_ratio", "1:1")
    ratio = Fraction(v["width"], v["height"])
    if sar not in ("N/A", "0:1"):
        ratio *= Fraction(sar.replace(":", "/"))
    rotation = next((side["rotation"] for side in v.get("side_data_list", []) if "rotation" in side), 0)
    if rotation % 180 == 90:
        ratio = 1 / ratio
    chosen = samples(args.cuts, count)
    for seconds in args.at:
        if not 0 <= seconds < count / fps:
            cli.error("Key moment outside clip")
        chosen.append(min(count - 1, round(seconds * fps)))
    chosen = sorted(set(chosen))
    lu, peak = measure(file, v["index"], a is not None)
    checks = {"decoded": True}
    if args.aspect:
        try:
            target = Fraction(args.aspect.replace(":", "/"))
        except (ValueError, ZeroDivisionError):
            cli.error("Use a positive aspect ratio such as 16:9")
        checks["aspect"] = ratio == target
    if args.fps is not None:
        checks["fps"] = abs(fps - float(args.fps)) < 0.001
    if args.audio != "auto":
        checks["audio"] = (a is not None) == (args.audio == "required")
    if args.profile == "vertical":
        checks["h264_aac"] = bool(a and (v["codec_name"], a["codec_name"]) == ("h264", "aac"))
        checks["48k_stereo"] = bool(a and (a["sample_rate"], a["channels"]) == ("48000", 2))
    if a and "duration" in v and "duration" in a:
        delta = float(a.get("start_time", 0)) - float(v.get("start_time", 0))
        end_delta = delta + float(a["duration"]) - float(v["duration"])
        checks["stream_boundaries_within_one_frame"] = max(abs(delta), abs(end_delta)) <= 1 / fps + 1e-6
    if args.lufs is not None:
        checks["target_loudness"] = lu is not None and abs(lu - args.lufs) <= 1
    if args.peak is not None:
        checks["true_peak"] = peak is not None and peak <= args.peak
    if args.frames is not None:
        checks["frame_count"] = count == args.frames
    with file.open("rb") as raw:
        digest = hashlib.file_digest(raw, "sha256").hexdigest()
    report = dict(
        file=file.name,
        sha256=digest,
        fps=fps,
        frames=count,
        size=[v["width"], v["height"]],
        seconds=float(v.get("duration", count / fps)),
        profile=args.profile,
        display_aspect=f"{ratio.numerator}:{ratio.denominator}",
        video_codec=v["codec_name"],
        audio_codec=a["codec_name"] if a else None,
        audio_channels=a["channels"] if a else None,
        audio_rate=int(a["sample_rate"]) if a else None,
        integrated_lufs=lu,
        true_peak_dbtp=peak,
        sampled_frames=chosen,
        checks=checks,
    )
    args.new_folder.mkdir(parents=True)
    width = max(2, 2 * round(160 * min(1, ratio)))
    height = max(2, 2 * round(160 * min(1, 1 / ratio)))
    for index in range(0, len(chosen), 36):
        batch = chosen[index : index + 36]
        select = "+".join(f"eq(n,{n})" for n in batch)
        grid = f"6x{(len(batch) + 5) // 6}"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-n",
                "-i",
                file,
                "-map",
                f"0:{v['index']}",
                "-an",
                "-vf",
                f"select='{select}',scale={width}:{height},setsar=1,tile={grid}:padding=3",
                "-frames:v",
                "1",
                "-q:v",
                "2",
                args.new_folder / f"sheet-{index // 36 + 1}.jpg",
            ],
            check=True,
        )
    text = json.dumps(report, indent=2)
    (args.new_folder / "report.json").write_text(text + "\n")
    print(text)
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
