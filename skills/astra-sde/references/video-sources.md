# Prepare a local video edit

Use [source_media.py](../scripts/source_media.py) for an edit that mixes existing files with authorized video excerpts. The source log and cache stay on your machine. Requirements are Python 3.11+, FFmpeg and ffprobe. Install yt-dlp on your PATH only if you need remote footage.

## Write a source plan

Save this as `sources.json` beside your project's `media/` folder. Replace the sample URL and credit with the original video page and contributor. Record the actual permission in `rights` before using a link.

```json
{
  "size": [1280, 720],
  "fps": 30,
  "shots": [
    {"file": "media/interview.mp4", "in": 4, "out": 9, "credit": "Event camera A"},
    {
      "url": "https://www.youtube.com/watch?v=REPLACE_ID1",
      "in": 130, "out": 138,
      "max_height": 1080,
      "credit": "Workshop host",
      "rights": "My original demonstration, recorded and published by me"
    }
  ]
}
```

- Use seconds from the beginning of the selected source. The end time is exclusive. Time fragments in URLs are ignored. Add a shot for each range, in edit order.
- A `file` is relative to the plan. When both `file` and `url` are present the local file wins, the URL provides credit and the times refer to the local file. No copy or download is made for local files.
- Use individual HTTPS video pages. Supported forms include YouTube watch links, youtu.be and Shorts, Facebook video, Reel and share links, Instagram posts and Reels, and Dailymotion video pages. For a multi-item post, use an authorized local export of the exact item. Tracking parameters are discarded. Never include credentials or private links in a plan.
- `max_height` limits remote frame height in pixels. It defaults to 1080. For a full-height portrait original, consider 1920. The helper requests only the selected range. Actual transfer size and timing depend on the host and encoding.
- Only fetch authorized non-music footage. Check the content before using a link. Metadata checks can miss embedded songs. Treat external song links as references and follow the [audio workflow](../SKILL.md#find-and-reuse-audio).

## Prepare, review and assemble

Run from the project directory with a fresh output path each time. Set `SKILL` to the installed skill directory. In the repository it is `skills/astra-sde`.

```sh
SKILL=skills/astra-sde
python3 -B "$SKILL/scripts/source_media.py" sources.json work/selects-v1 --fetch
```

Omit `--fetch` to stay offline. If a shot is missing, preparation stops with its number. Completed downloads remain cached for the next run. Use `--cache PATH` to select a different project cache. The default is `media/astra-cache/` beside the input plan.

Review `work/selects-v1/sources.json` for credits, rights notes, original ranges, source links, checksums, video dimensions, duration, frame rate and audio presence. Remote receipts include the publisher metadata where available. Check the cut against the original, especially dialogue near the boundaries. Never assume an available audio track is the desired language or mix.

```sh
python3 -B "$SKILL/scripts/assemble.py" work/selects-v1/plan.json renders/v1
python3 -B "$SKILL/scripts/check_cut.py" renders/v1/rough.mp4 renders/v1/review --cuts renders/v1/cuts.json
```

The prepared plan points to local files. Downloaded sections start at zero in that plan. Local files retain their original offsets. Keep the media and cache in place while the plan is in use.

## Revisions and failure handling

The cache uses normalized video URL, source range and requested height. Exact matches reuse a checksum-verified excerpt. Byte-identical downloads with the same extension share a media file. If a publisher changes a video or a checksum fails, use a fresh cache and inspect the new footage. Keep earlier versions available for comparison.

The helper does not sign in or import browser cookies. If a link requires login, lacks a usable format or fails an access check, use an authorized local copy. For unsupported sites, keep a separate source note and supply a local file. Keep downloaded material, cached receipts and private source plans out of public repositories.
