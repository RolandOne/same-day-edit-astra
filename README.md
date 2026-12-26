# Same Day Edit by Astra

A video editing skill for Codex. Use `$astra-sde` to plan a story, cut your footage, refine an existing edit or check a finished export.

[Editing workflow](skills/astra-sde/SKILL.md) · [Source footage](skills/astra-sde/references/video-sources.md) · [Rough cut tool](skills/astra-sde/scripts/assemble.py) · [Export checks](skills/astra-sde/scripts/check_cut.py)

## Get started

1. Clone this repo and open it in Codex. For an existing project, copy [skills/astra-sde](skills/astra-sde) into that project's `.agents/skills/astra-sde` folder. The repo already has a discovery link. If symlinks are unavailable, use the copy method in your own project.
2. Put your footage in `media/` or tell Codex where it is. For planning, you can start with just an idea.
3. Type `$astra-sde` and describe the result. Include the audience, the moment you want viewers to remember, and anything the edit must preserve.

The [Codex skill](https://developers.openai.com/codex/skills/) supplies editing instructions. You select the model. For example, GPT-6.3 Astra can turn a brief into shot choices and write code to render them locally. The bundled scripts need Python 3.11+, FFmpeg with libx264 and ffprobe. They need no separate API key.

## Write a useful prompt

```text
Use $astra-sde to turn [source files or idea] into a [length and format]
video for [audience]. Open with [moment]. Build toward [payoff].
Keep [important details] intact. Use [sound and caption preferences].
Deliver [a plan, a rough cut, a finished export or review notes].
```

### Event highlights

> Use $astra-sde to make a 90-second widescreen wedding film from media/. Sync both cameras to the ceremony audio. Let the vows carry the story. Keep the room laughter and end on the first dance. Save a local review copy.

### Repeating a music cue

> Use $astra-sde to cut these interviews into a montage. Start with voices only. Each time someone says “ready,” restart the same short cue from the track I supplied. Keep every word clear. Save a dialogue-only mix and the cue times with the edit.

For an earlier project, ask which recording the final mix used. The [audio workflow](skills/astra-sde/SKILL.md#find-and-reuse-audio) covers source checks and timing. Supply the recording as audio, as part of your video, or through an authorized library.

### Screen recording

> Use $astra-sde to turn my screen recording into a beginner tutorial. Open with the finished result. Trim waiting time, keep each click visible and caption the keyboard shortcuts. Leave out music.

### Documentary planning

> Use $astra-sde to plan a five-minute documentary about our neighborhood market. Find three potential openings in the interviews and list timecodes, missing context and pickup shots. Stop at the plan.

### Recut for social

> Use $astra-sde to make square and vertical versions of my product demo. Show the benefit in the first three seconds. Keep the product and captions visible in both versions. Preserve the original audio timing and export each version separately.

### Combine your footage with a video link

> Use $astra-sde to cut a 30-second recap from my event footage. Use the interview in media/ and the 02:10–02:18 demonstration from my published video at [link]. Check for an existing copy first. Preserve the speaker’s audio and give me a source log with the local edit.

The optional [sourcing helper](skills/astra-sde/references/video-sources.md) accepts local files and selected sections of authorized, non-music videos on YouTube, Facebook, Instagram and Dailymotion. It uses `yt-dlp` for remote sections only. Availability depends on the page and platform. Local editing works without it.

## Run a rough cut yourself

Save the following as `plan.json` beside your `media/` folder. Change the filenames and time ranges to match your clips. Times are in source seconds. Use even output dimensions, an integer frame rate and square-pixel source footage.

```json
{
  "size": [1280, 720],
  "fps": 30,
  "shots": [
    {"file": "media/wide.mp4", "in": 0.5, "out": 3.5},
    {"file": "media/detail.mp4", "in": 1, "out": 3}
  ]
}
```

Run from the repository root with a fresh destination.

```sh
python3 -B skills/astra-sde/scripts/assemble.py plan.json renders/v1
python3 -B skills/astra-sde/scripts/check_cut.py renders/v1/rough.mp4 renders/v1/review \
  --cuts renders/v1/cuts.json --aspect 16:9 --fps 30 --frames 150
```

The assembler makes straight cuts, fits each shot inside the frame with padding and keeps the first audio track. It fills missing audio with silence when mixing voiced and silent clips. A fully silent sequence stays video-only. For custom reframing, music, titles or transitions, ask Codex to build those into the edit.

## Check any export

```sh
python3 -B skills/astra-sde/scripts/check_cut.py film.mp4 review-01 --at 1.5
```

The review folder contains a JSON report and contact sheets. Add `--profile vertical` for a 9:16 H.264 export with 48 kHz stereo AAC and loudness checks. Use `--help` for other targets. Listen at normal speed and review the pictures at the intended screen size before sharing.
