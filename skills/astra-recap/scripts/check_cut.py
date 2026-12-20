"""Check a CFR portrait MP4, measure the decoded mix and sample the cut list."""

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


def measure(file):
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
            "0:v:0",
            "-map",
            "0:a:0",
            "-af",
            "ebur128=peak=true:framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        stderr=subprocess.PIPE,
        text=True,
    )
    if run.returncode:
        raise SystemExit(run.stderr[-1500:])
    summary = run.stderr.split("Summary:")[-1]
    values = [
        re.search(pattern, summary)
        for pattern in (r"I:\s*(-?[0-9.]+) LUFS", r"Peak:\s*(-?[0-9.]+) dBFS")
    ]
    if not all(values):
        raise SystemExit("Missing or silent audio, or no EBU R128 summary")
    return [float(m[1]) for m in values]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("video", type=Path)
    cli.add_argument("new_folder", type=Path)
    cli.add_argument(
        "--cuts", type=Path, help="JSON array of zero-based shot start frames or Mensahe timing.json"
    )
    cli.add_argument("--frames", type=int, help="Intended total decoded frame count")
    cli.add_argument(
        "--at",
        type=float,
        action="append",
        default=[],
        help="Also sample a key moment in seconds (repeatable)",
    )
    args = cli.parse_args()
    file = args.video.resolve(strict=True)
    if args.new_folder.exists():
        cli.error("Use a new review folder")
    streams = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-of", "json", file]
        )
    )["streams"]
    try:
        v, a = [next(s for s in streams if s["codec_type"] == k) for k in ("video", "audio")]
    except StopIteration:
        cli.error("Expected both audio and video")
    fps = float(Fraction(v["avg_frame_rate"]))
    count = int(v["nb_read_frames"])
    chosen = samples(args.cuts, count)
    for seconds in args.at:
        if not 0 <= seconds < count / fps:
            cli.error("Key moment outside clip")
        chosen.append(min(count - 1, round(seconds * fps)))
    chosen = sorted(set(chosen))
    lu, peak = measure(file)

    def start(s):
        return float(s.get("start_time", 0))

    def end(s):
        return start(s) + float(s["duration"])

    checks = {
        "9:16": v["width"] * 16 == v["height"] * 9,
        "h264_aac": (v["codec_name"], a["codec_name"]) == ("h264", "aac"),
        "48k_stereo": (a["sample_rate"], a["channels"]) == ("48000", 2),
        "stream_boundaries_within_one_frame": max(abs(start(a) - start(v)), abs(end(a) - end(v)))
        <= 1 / fps,
        "target_loudness": abs(lu + 14) <= 1,
        "true_peak": peak <= -1.5,
    }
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
        seconds=float(v["duration"]),
        integrated_lufs=lu,
        true_peak_dbtp=peak,
        sampled_frames=chosen,
        checks=checks,
    )
    args.new_folder.mkdir(parents=True)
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
                "-an",
                "-vf",
                f"select='{select}',scale=180:320,tile={grid}:padding=3",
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
