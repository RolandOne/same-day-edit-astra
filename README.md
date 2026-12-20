# Same Day Edit by Astra

**How we edited *Mensahe* with GPT-6.3 Astra in Codex**

We gave Astra a question, a stack of news clips and a music cue. The best edit came from a follow-up request. Freeze the answer, play the chorus again and cut from one raised hand to two hands joined onstage.

[Read the prompts and timeline](skills/astra-sde/references/mensahe.md) · [See the edit code](skills/astra-sde/scripts/mensahe/) · [Check an export](skills/astra-sde/scripts/check_cut.py)

## Try it with your footage

`$astra-sde` is a [Codex skill](https://developers.openai.com/codex/skills/). It gives the assistant an editing workflow. You choose the model in Codex and supply your own recordings. No separate model API key is required by the scripts.

1. Clone this repo and open the folder in Codex, or copy [skills/astra-sde](skills/astra-sde) into your project's `.agents/skills/astra-sde` directory. The repo already includes a discovery link. If your system does not preserve symlinks, use the copy method in a separate project.
2. Put an interview, two or three earlier clips and a music cue you can use in a local `media/` folder. Keep originals untouched. You can skip the song for a dialogue edit.
3. Ask Codex to use `$astra-sde`. If the skill does not appear, open a fresh session. Start with a plan, then ask for a local render when you like the timing.

```text
Use $astra-sde. Watch the clips in media/ and find a question with
a great answer. Give me a 30-second vertical edit plan. Start on the
question with room tone. Just before the answer, cut to two earlier
moments that change how we hear it. Return to the real answer on a
musical accent. Keep original speech intact. List source timecodes,
the exact music cue and any missing material. Stop at the plan.
```

```text
Use $astra-sde to render that plan into a new folder under renders/.
Keep the dialogue clear, captions readable and hands in frame.
Check the export and give me the video, timeline and review sheets.
```

## How we made the Reel

We chose the story, music and revisions. GPT-6.3 Astra helped research the archive and wrote the editing code in Codex. Python placed the shots and mixed the dialogue with the music. FFmpeg cropped, retimed and encoded the footage. C++ and Cairo drew the captions and applied the finishing touches. The voices came from the recordings.

| Version | What changed |
|---|---|
| 61.3 seconds | A reporter asks a question. A dated flashback interrupts it. We come back to the answer on the musical farewell. |
| 73.4 seconds | We hold the gesture for 57 frames, restart the chorus and play ten quick memory shots before the camera resumes. |

The [case study](skills/astra-sde/references/mensahe.md) includes reconstructed prompts, source notes and the precise timing of both edits. The archival footage and music stay out of this repository. The replay scripts depend on those files. You can use the general skill and review helper without them.

## Other ways to use the skill

**Same-day highlights**

> Use $astra-sde to make a 90-second widescreen wedding film for tonight’s reception. Sync both cameras to the ceremony audio. Let the vows tie the day together, keep the room laughter and end on the first dance. Export a local review copy.

**Tutorial**

> Use $astra-sde to turn this screen recording into a clear beginner tutorial. Open with the finished result. Trim the waiting, keep each click visible and add captions. No background music.

**Documentary research**

> Use $astra-sde to research the rise and fall of Nokia’s handset business. Pitch three different openings for an eight-minute documentary, with dated sources and archive leads. Stop before scripting or rendering.

**Social cut**

> Use $astra-sde to cut a 20-second square product teaser and a vertical version from my launch footage. Make the benefit clear on mute. Reframe the product and text for each screen.

**Flashback recap**

> Use $astra-sde to make a music-led recap. Open on the question, cut to the earlier promise, then return to the original answer on the musical accent. Keep the separate appearances dated.

## Check your own video

The review helper uses Python 3.11+, FFmpeg and ffprobe. It decodes the video, measures the first audio stream when present and generates a JSON report and contact sheets. Pass the intended settings to check a specific export. Use a fresh review directory each time.

```sh
python3 -B skills/astra-sde/scripts/check_cut.py film.mp4 review-01 --aspect 16:9 --fps 25 --audio required
```

For a vertical Reel, use the included profile to check framing, audio, loudness and stream alignment.

```sh
python3 -B skills/astra-sde/scripts/check_cut.py renders/reel.mp4 review-02 --profile vertical --fps 30
```

Open the generated contact sheets and listen to the result. A successful decode cannot tell you whether the joke lands.
