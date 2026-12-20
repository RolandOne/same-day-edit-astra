---
name: astra-recap
description: Cut real footage into a vertical, music-led flashback recap for private review. Use when asked for a Mensahe-style edit, a then-and-now montage, a news or sports callback, or a Reel that interrupts a question and returns to its real answer on a musical cue. Covers archive research, dialogue, song timing, portrait crops, rendering and review.
---

# Astra Recap

Build the story around a real moment that changes meaning once viewers see its history. Let the audience make the connection. Use the requested language, original voices and real footage. Keep the edit local.

For an example prompt, cue sheet and exact local rebuild, read [Mensahe](references/mensahe.md). For a new story, derive the timing from its recordings. Only use the replay script for the archived example.

## 1. Find the ending first

- Identify the channel, episode, requested output and latest approved version. Inspect the project, source media, existing notes and reference before asking for missing inputs. Work in a fresh version folder. Leave originals, accepted cuts and unrelated work intact.
- Watch and listen around the decisive moment. Mark the last word of the question, the natural pause, the first frame that gives anything away, the peak of the answer or action, and the turn away. Save an uncut excerpt as a continuity reference.
- Write one sentence describing what viewers expect at the pause and which earlier moment will change that expectation. If the premise needs imagined dialogue or a false reaction, choose a better contrast.
- If the user wants research or a timeline, stop at that deliverable. For an authorized edit, continue through local export. Resolve any outstanding excerpt or audio choice required by the project. Carry forward choices already made.

## 2. Investigate and audition the archive

1. Search the existing bins first. For missing events, search exact phrases in the source language, original broadcasts, full interviews and official records. Check dates, identity and context against reliable sources. Separate event dates from upload dates. Open and review the recording before calling it a usable clip.
2. Log one row per candidate with event date, source link or local file, source in/out, speaker, question, exact words, visible action, rights status and reason to keep or reject. Distinguish verified recordings from leads. Use permitted sources and tools. If a file is unavailable, identify the gap and use a verified alternate where possible.
3. Compare the strongest two or three options for each key beat at phone size. Favor one legible two-shot, a concrete action and a surprising line over repeated podium shots. Reject an excellent quote if it gives the ending away.
4. For separate appearances, date them on screen. Preserve qualifying words, replies and meaningful pauses. Never imply a conversation, motive, inner thought or causal link the recordings cannot establish. Identify satire as editorial juxtaposition in the notes. Keep an audio bridge truthful to its event.

## 3. Cut dialogue and music before polishing picture

- Start with the actual question or setup and room tone. Cut away before the answer. Use a small hold only if the natural hesitation is too short. Make the first flashback unmistakable with a date, changed location and a specific line or action.
- Assemble the voices alone. Hear the setup, the earlier promise, the reversal and the callback in sequence. Drop any line that repeats one of those jobs. Keep sync speech at normal speed. Use original audio under related cutaways only where attribution stays clear.
- Audition the approved recording. Mark the vocal pickup, instrumental gaps, swells and landing word by ear. Work backward from the action peak. For a continuous passage, music start = action time − (song accent − song in-point). Recompute this for every reprise. Listen across each join. If a song is missing, prepare a dialogue cut with cue markers and disclose the gap.
- Delay music until the first line lands. Automate the bed down around speech, restore it between voices, and move competing lyrics away from important words. Compare the final beat a few frames early and late. Choose the version that works without explanation.

## 4. Plan and render

- Keep a frame-based edit list. Record each start frame, source, source in-point, crop, speed and transition. The next start ends the prior shot. Include the final frame count and separate audio envelopes. Write a JSON array of shot start frames beginning at 0 for review.
- Give each change of stakes its own beat. Alternate wide context, human interaction, tight detail and consequence. Hold a date across related quick cuts. For a longer version, add evidence that changes the story or let a pause play. Remove redundant examples first.
- Inspect each crop at the start, middle and end. Protect hands, eyelines and other faces. For wide material, retain the meaningful width over a dim, softened extension. Favor direct cuts, reserving short dissolves for time changes. Keep dates and concise captions legible on mute and clear of app controls.
- Return to the same scene and camera with matching movement and ambience. Slow only the decisive movement when source cadence supports it. Clear overlays before the reveal. Allow a short natural exit. Skip the explanation, repeat gag and end card unless requested.
- Render locally with the project's tools and export spec. Typical review master is 9:16 CFR, 30 fps, H.264, AAC stereo 48 kHz, about −14 LUFS and true peak at or below −1.5 dBTP. Keep editable code and a source log alongside the cut. Do not overwrite the approved master.

## 5. Check and deliver

Run from this skill directory with Python 3.11+, FFmpeg and ffprobe. Use absolute paths to the episode files or adjust the example. Omit `--cuts` for evenly distributed samples. Repeat `--at` for precise checks in seconds.

```sh
python3 -B scripts/check_cut.py "$CUT" "$NEW_REVIEW_DIR" --cuts "$SHOT_STARTS" --frames "$TOTAL_FRAMES" --at "$PAYOFF_SECONDS"
```

Inspect the JSON and sheets. The script decodes the export, measures audio, compares stream boundaries and checks the default targets. It cannot judge lip sync, cadence or editorial accuracy. Play at normal speed with audio, then review muted at phone size. Check the first and last frames, caption changes, music joins and the entire gesture. If playback is unavailable, describe exactly what was sampled. Fix issues in a new version and rerun the checks.

Return the local video, strongest timing decision, source log, checks and unresolved limitations. Keep rejected alternatives separate. Never publish from this skill or assume music and footage are cleared. If using faceless-studio, return the version and review status to the same episode.
