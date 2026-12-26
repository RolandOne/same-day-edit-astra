---
name: astra-sde
description: Plan, create, recut and review videos from an idea, brief, local files or authorized video links. Use for same-day edits, long-form stories, short clips, demonstrations, explainers, trailers and montages, including sourcing footage, shot selection, sound, pacing and local export.
---

# Same Day Edit by Astra

Start from what the audience should understand, feel or do. Choose the form that best serves that goal. A same-day turnaround, real footage, vertical framing, music, voiceover and flashbacks are all optional.

## Define the deliverable

- Read the brief, applicable project instructions, approved references and latest cut. Reuse settled decisions. For revisions, preserve everything outside the requested change, especially approved timing, dialogue and music.
- Identify the audience, destination, duration, language, screen shape, sound requirements, deadline and requested stage. Infer safe defaults from project settings and material. Ask only when a missing decision would materially change the result.
- For research, pitches, scripts, storyboards, timelines or review only, stop at that deliverable. For a requested build, carry the work through local render and verification within the project's permissions. Save each revision separately.
- With a real deadline, reserve time for export and playback. Build a complete rough cut early, prioritize irreplaceable moments and make optional polish removable.

## Choose an editorial approach

Pick or combine approaches. Invent a different structure when the brief calls for one.

| Intent | Start with | Editing decision |
|---|---|---|
| Event, wedding, travel or sports | A moment that captures what it felt like to be there | Sync camera clocks and sound. Build anticipation with details, keep the action readable and leave space for the actual reaction. |
| Documentary, interview or podcast | A question, discovery or strong exchange | Assemble a coherent speech edit first. Cover trims with relevant visuals. Preserve context and speaker identity. |
| Tutorial, product demo or explainer | The outcome or problem viewers care about | Show cause and effect in order. Keep controls, hands, units and results visible long enough to follow. Test the steps. |
| Narrative, fiction or animation | A character, goal and change | Block the action and test timing in a rough storyboard or animatic. Track continuity, screen direction and sound across shots. |
| Trailer, ad or social teaser | The promise of an experience | Build intrigue or show proof. Choose deliberately whether to reveal the outcome. Include a call to action only when it serves the brief. |
| Music video, highlights or visual loop | A rhythmic phrase, movement or visual motif | Map the strongest accents, vary shot lengths and design the last-to-first transition for loops. |
| Comedy, flashback or retrospective | The ending whose meaning changes with context | Interrupt the setup, show the contrast and return to the original moment. |

For longer work, outline chapters, each with a purpose and a transition. For short edits, remove beats that repeat the same idea. A single continuous shot is valid when continuity matters more than coverage.

## Source and assemble

1. Inspect the actual material and listen where sound matters. Mark usable ranges, sync points, image quality, missing coverage and any restrictions. Separate confirmed clips from unreviewed leads. For factual content, verify claims, dates and quotes, log source links and preserve qualifications. Avoid manufacturing reactions or connections across separate events.
2. When starting with only a topic, develop the concept, script or visual sequence and a feasible asset plan. Use available authorized recordings, graphics, diagrams, screens, original renders or other appropriate media. Mark placeholders and unresolved permissions. Never silently substitute a different voice, song or source.
3. Choose a timing anchor such as dialogue, action, narration, a score or a demonstration. Make a rough assembly around it before adding effects. For multiple cameras, align shared events or waveform peaks and check drift near the end. For mixed frame rates, preserve real-time sync before retiming selected moments.
4. Keep an editable timeline or reproducible code. Record source ranges, timeline positions, transforms, transitions, captions and sound changes as appropriate. Maintain enough handles for revisions. Compare alternate versions only where they answer a real editorial question.
5. Watch the whole sequence for clarity, rhythm and continuity. Let silence or ambience carry a beat where useful. If mixing, preserve intelligibility, smooth audio edits and measure after encoding. Use captions, titles, grading and effects to guide attention. Review every requested aspect ratio independently, especially text, hands, faces and screen details.

## Source footage from files or video links

1. Determine whether a link is a style reference, evidence for research or footage for the cut. For research, inspect the accessible page and log useful timestamps. For an edit, check the project, previous source logs and supplied files first. A local-only edit can go straight to the assembler.
2. For missing shots, locate the original publisher and verify the footage, date, speaker and actual reuse basis. Prefer the original over a repost. Use existing authorization without asking for it again. A public link alone does not establish permission. Keep protected music, including music embedded in online videos, out of remote acquisition. Follow the audio guidance below.
3. Use [source_media.py](scripts/source_media.py) to prepare local files and cached sections. Add `--fetch` only for authorized, non-music footage. Request specific ranges in source seconds, including any handles needed for a recut. Choose a resolution suited to the crop. See [source plans and commands](references/video-sources.md).
4. Inspect the first and last frames and listen to each selected passage. Check the speaker, timing, source credit, picture quality and audio before assembly. Keep the generated `sources.json` with the edit. Use the generated `plan.json` for assembly so source offsets are applied only once.
5. If a site blocks access, a recording is unavailable or permission is unresolved, identify the missing shot and keep working on independent parts. Use a supplied export or another authorized source when available. Never bypass access controls, invent provenance or present an unreviewed placeholder as verified footage.

## Find and reuse audio

- When asked how a previous edit got its sound, trace the final mix back through its timeline, mix scripts, credits and source logs. Identify the dialogue, music and effects separately. Distinguish the reference that inspired the edit from the recording actually used. If the evidence ends at a filename, say so.
- For a recut, check the supplied footage, audio tracks, approved stems and authorized local or connected library first. Match the recording and version by ear. Use the original audio from supplied video when requested. A song can come from the user's video or audio file without a catalog lookup.
- Treat external song links, including YouTube and streaming previews, as references. Do not download protected music from them. If the recording is missing, ask for the file or access to an authorized library and continue with dialogue, room tone and timing markers. Keep publication clearance separate from file availability.
- For repeated musical accents, mark the spoken word or action that triggers each one. Put the selected excerpt from the supplied recording on a separate track. Align its first audible hit to each marker, leave room for the voice and trim or fade overlapping tails. Keep the opening dry if requested. Compare the first, middle and last hits at normal speed after encoding.
- Save the recording title and version, source credit, file or library identifier, source in/out points, timeline triggers, fades and gain with the edit. Log any unverified rights. Preserve the dialogue-only mix so the music can be changed independently.

## Make a rough cut from local clips

When simple cuts fit the brief, use [assemble.py](scripts/assemble.py) from this skill directory. Create a JSON plan with `size` as [width, height], an integer `fps`, and ordered `shots`. Each shot has a `file` relative to the plan, plus `in` and `out` in source seconds. Use even dimensions and square-pixel sources. The helper fits the full picture with padding and keeps the first audio track where available. Use a custom edit for transitions, reframing, graphics or music mixing.

```sh
python3 -B scripts/assemble.py "$PLAN" "$NEW_OUTPUT_DIR"
python3 -B scripts/check_cut.py "$NEW_OUTPUT_DIR/rough.mp4" "$NEW_OUTPUT_DIR/review" --cuts "$NEW_OUTPUT_DIR/cuts.json"
```

## Export and review

Use the requested output settings, then applicable project defaults. Otherwise preserve the intended composition and cadence. A local H.264 MP4 with AAC when audio is present is a practical review copy. Keep any requested master, transparency, multichannel audio or other format requirements separate.

For local checks, the [review helper](scripts/check_cut.py) needs Python 3.11+, FFmpeg and ffprobe. Run from the skill directory with a new review folder. Supply only the targets relevant to this cut.

```sh
python3 -B scripts/check_cut.py "$VIDEO" "$NEW_REVIEW_DIR"
```

- Add `--aspect 16:9`, `--audio required` or `--audio none`, `--fps 25`, `--frames 500` or other targets as needed. Use `--help` for details. `--profile vertical` checks 9:16 H.264 with stereo 48 kHz AAC, −14 ±1 LUFS and a −1.5 dBTP peak ceiling.
- Pass `--cuts` a JSON array of zero-based shot start frames beginning at 0, or rows with the start frame first. Without it, the helper samples evenly. Repeat `--at` for key moments in seconds on constant-frame-rate exports.
- Inspect the report and contact sheets. Check the requested specs separately when the helper does not cover them. Play at normal speed with the intended sound, check sync and transitions, then check at the destination size. For mute-first viewing, review silently too. Report any untested playback or missing material.

Deliver the requested artifact, key creative decision, verification and remaining limitations. Keep work local. Leave distribution to the user.
