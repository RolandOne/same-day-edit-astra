"""Turn a local JSON shot list into a straight-cut MP4 and shot start frames."""

import argparse
import json
import math
import subprocess
from pathlib import Path


def probe(path):
    if not path.is_file():
        raise ValueError(f"Missing file: {path}")
    streams = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", path])
    )["streams"]
    video = next(
        (
            s
            for s in streams
            if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")
        ),
        None,
    )
    if video is None:
        raise ValueError(f"No video stream: {path}")
    return video, any(s["codec_type"] == "audio" for s in streams)


def assemble(plan, destination):
    spec = json.loads(plan.read_text(encoding="utf-8"))
    width, height = spec["size"]
    fps, shots = spec["fps"], spec["shots"]
    if not all(type(v) is int and v > 0 for v in (width, height, fps)) or width % 2 or height % 2:
        raise ValueError("Use even positive dimensions and a positive integer frame rate")
    if not isinstance(shots, list) or not shots:
        raise ValueError("Add at least one shot")
    if destination.exists():
        raise ValueError("Choose a new output folder")

    inputs, filters, starts, audio_tracks = [], [], [], []
    total = 0
    for i, shot in enumerate(shots):
        path = (plan.parent / shot["file"]).resolve()
        start, end = shot["in"], shot["out"]
        if not all(type(t) in (int, float) and math.isfinite(t) for t in (start, end)):
            raise ValueError(f"Shot {i + 1} needs numeric in and out times")
        frames = round((end - start) * fps)
        if start < 0 or frames < 1:
            raise ValueError(f"Invalid time range for shot {i + 1}")
        video, audio = probe(path)
        if end > float(video.get("duration", "inf")) + 0.0001:
            raise ValueError(f"Shot {i + 1} extends past the source video")
        inputs.extend(["-ss", str(start), "-t", str(end - start), "-i", str(path)])
        starts.append(total)
        total += frames
        filters.append(
            f"[{i}:{video['index']}]setpts=PTS-STARTPTS,fps={fps},"
            f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p,"
            f"tpad=stop_mode=clone:stop_duration=1,trim=end_frame={frames}[v{i}]"
        )
        audio_tracks.append((audio, frames))

    def join(label, flags):
        sources = "".join(f"[{label}{i}]" for i in range(len(shots)))
        filters.append(f"{sources}concat=n={len(shots)}:{flags}[{label}]")

    join("v", "v=1:a=0")
    maps = ["-map", "[v]"]
    if any(has_audio for has_audio, _ in audio_tracks):
        for i, (has_audio, frames) in enumerate(audio_tracks):
            source = (
                f"[{i}:a:0]aresample=48000:async=1:first_pts=0,"
                "aformat=sample_fmts=fltp:channel_layouts=stereo,apad"
                if has_audio
                else "anullsrc=r=48000:cl=stereo"
            )
            samples = round(frames * 48000 / fps)
            filters.append(f"{source},atrim=end_sample={samples},asetpts=PTS-STARTPTS[a{i}]")
        join("a", "v=0:a=1")
        maps.extend(["-map", "[a]", "-c:a", "aac", "-b:a", "192k"])

    destination.mkdir(parents=True)
    output = destination / "rough.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-n",
            "-v",
            "error",
            *inputs,
            "-filter_complex",
            ";".join(filters),
            *maps,
            "-c:v",
            "libx264",
            "-crf",
            "18",
            "-r",
            str(fps),
            "-movflags",
            "+faststart",
            output,
        ],
        check=True,
    )
    (destination / "cuts.json").write_text(json.dumps(starts) + "\n")
    print(f"{output} | {total} planned frames, {fps} fps")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("plan", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    try:
        assemble(args.plan, args.destination)
    except (ValueError, TypeError, KeyError, OSError, subprocess.CalledProcessError) as error:
        cli.error(str(error))
