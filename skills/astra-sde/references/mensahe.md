# Mensahe • how we cut the flashback and the encore

## The first edit

This reconstructs the direction that emerged over several revisions. It assumes access to the local archive. For the exact approved frames and mix, use the replay below.

```text
Use $astra-sde for Laman Loob Studio. Make a private vertical Reel called “Mensahe” from the real Sara Duterte and Bongbong Marcos footage in _discovery/laman-loob-davao-20261219 and its linked archives. Keep the original voices. No animation, narration, watermark or extra punchline. Save a new version.

I want it to feel like a very serious breakup recap right up until the last second. Start outside the church in Davao. Let us hear the reporter ask “Ma’am, may mensahe kayo kay BBM, Ma’am Vice?” with just crowd noise. Give Sara a moment. Cut away before we see her answer.

Flash back to 2022. Let us hear “I love you, BBM!” before the music comes in. Use the existing Sienna Spiro recording of “The End of the World.” Find the clearest shot of them lifting their joined hands. Go from campaigning and proclamation to the Cabinet resignation and DepEd handover. Let the first sung goodbye land there.

Use “Hindi kami magkaibigan,” then Marcos saying “I always thought that we were.” Keep his actual pause before “But maybe I was deceived.” Show the dates so we know these were separate interviews. Use the November briefing silently. Make the first impeachment, the court ruling and the second proceeding easy to follow with quick shots of real actions. Bring back his later “You cannot force anyone to love you” with its own date. Leave room for his voice.

Let the chorus return as the Senate votes. Show the result, then two short shots of the church. Come back to the original camera outside. Clear the text. Slow just the gesture so her middle finger lands on the last sung “goodbye.” Keep her hand in frame on the left. Let her turn away and end.

Aim for about 61 seconds. Give the memories a warm look that cools as the relationship changes. Use small gold dates, cream Tagalog captions and the speaker’s exact words for quotes. Keep the music low under speech. Verify each quote and date, keep separate events distinct, and don’t claim to know what she was thinking. Check the edit with sound and on mute. Deliver the local MP4, source notes, timing and review sheet. Don’t post it.
```

## The follow-up that made the encore

The first version ran 61.3 seconds. Here is a reconstruction of the follow-up prompt for the 73.4-second edit.

```text
Use $astra-sde. Keep the edit through the gesture. Pause on the clearest
frame of the raised finger, then bring the chorus back one more time.
Make it feel huge. Switch from that one raised hand to their joined hands
onstage. Give us a few more recognizable memories with no new dialogue
or punchline. Return to the exact frame we paused on for the last farewell
and let her turn away. Save a new cut and a separate ending preview.
```

| Time in Encore | What the edit does |
|---|---|
| 57.97–59.87 | Freeze on the press recording at source 11.233 seconds. Push in 6.3% over the hold, anchored at the left edge to protect the hand. |
| 59.76 | Restart the song excerpt at zero with a 170 ms equal-power crossfade. The ear hears the change before the picture cuts. |
| 59.87–64.93 | Cut to joined hands, two motorcade angles, the stage and confetti. |
| 64.93–67.03 | Pair two close-ups from the same inauguration photo opportunity. |
| 67.03–69.93 | Shift cooler for two separate briefings, then cut to hands in prayer. |
| 69.93–73.40 | Resume the gesture at the paused source frame. Follow the turn away and fade. |

These are editorial associations across separate events. The sequence does not suggest that any subject is recalling the montage. See [sources for both versions](sources.md).

## Decisions behind the edit

The question does two jobs. It sets up an answer and makes every clip in the middle feel like a possible answer. Two people raising their hands together early on makes the single hand at the end read differently. Let that visual rhyme land without pointing it out in text.

| Seconds | Picture and sound | Editorial purpose |
|---|---|---|
| 0–3.50 | Press question, original crowd. First caption clears at 3.10. | Give the viewer a fraction of a second to anticipate the answer. |
| 3.50–11.68 | Five campaign shots. Rally audio first, song enters at 5.95. Joined hands at 10.08. | Put the strongest contradiction first. |
| 11.68–19.60 | Proclamation, resignation, handover. | Let the first farewell in the song do narrative work. |
| 19.60–27.60 | September and October interviews. Keep the pause inside the October recording. | Change speakers without fabricating a shared scene. |
| 27.60–40.10 | Muted briefing, chamber, signatures, delivery, ruling, court exterior, later proceedings. | Speed up the pictures while each date stays legible. |
| 40.10–44.00 | Later Marcos comment over the instrumental. | Echo the word “love.” The actual question concerned criticism, years after the campaign. |
| 44.00–53.01 | Hearing, three quick voting shots starting at 47.65, result at 50.17. | Restore the chorus and hold long enough to read the result. |
| 53.01–55.45 | Two views of the church. | Bring the audience back to Davao before they recognize the original camera. |
| 55.45–61.30 | Resume the press scene, clear text by 55.92, half speed from 56.90–58.30, recover the turn. | The hand enters from the left. Check 57.70 and 57.95. Allow the exit to play. |

The music source is a 30-second preview. The edit reprises the instrumental at 33.55 from source 13.68 with a 260 ms equal-power join, then returns to source zero at 47.67 with a 190 ms join. These numbers belong to this recording. A different master needs fresh listening.

The extra “Never again” interview was a good alternate ending. Including it here would have answered the reporter early. The airport video obscured the subjects, and the birthday greeting was harder to read than the hand raise. See the [archived source log](sources.md) for provenance and limitations.

## Replay the archive edits

Run at the repository root on the original Mac. The recipe reads the v11 assets, earlier version folders, sibling hearing projects and the existing music excerpt. No media is bundled or fetched. Keep that relative layout intact. It requires Bash, FFmpeg, ffprobe, Python 3.11+ with NumPy, clang++, Cairo and the original macOS fonts. Override `PYTHON` with an absolute interpreter path or `CAIRO_PREFIX` for a different Cairo installation. Choose an unused output name.

```sh
export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"
archive=../_discovery/laman-loob-davao-20261219/v11
tools=skills/astra-sde/scripts
mkdir -p renders
out=renders/mensahe-01
bash "$tools/mensahe/replay.sh" "$archive" "$out"
python3 -B "$tools/check_cut.py" "$out/Mensahe-Extended.mp4" "$out/review" \
  --profile vertical --fps 30 --cuts "$out/work/timing.json" --frames 1839 --at 57.70 --at 57.95
cmp "$archive/Mensahe-Extended.mp4" "$out/Mensahe-Extended.mp4"
```

The tested Mac produced the same 1,839 frames, 720 × 1280 at 30 fps, 48 kHz stereo and 61.30 seconds. Integrated loudness measured −14.4 LUFS and true peak −3.3 dBTP. The approved file has SHA-256 `fefa2459d02960829d4efa058f1617ae39ba5473e3bc031485f512670b94eec4`. Codec and font differences can change the bytes on another system.

For Encore, keep the same v11 input root and the sibling v12 assets. Run the following after defining `archive` and `tools` above.

```sh
out=renders/mensahe-encore-01
bash "$tools/mensahe/replay.sh" "$archive" "$out" encore
python3 -B "$tools/check_cut.py" "$out/Mensahe-Encore.mp4" "$out/review" \
  --profile vertical --fps 30 --cuts "$out/work/timing.json" --frames 2202 --at 57.97 --at 69.93
```

## Where the decisions live

- [shots.py](../scripts/mensahe/shots.py) records 34 shots for Extended and 46 for Encore. The timing rows are `[start_frame, source_path, source_in_seconds, [x, y, width, height], speed, dissolve_frames]`. Start times round to the nearest frame. A short dissolve uses the previous final frame.
- [mix.py](../scripts/mensahe/mix.py) places dialogue and music separately. Each stem specifies source, source in-point, timeline start, duration, target loudness and a gain envelope in local seconds.
- [grade.cpp](../scripts/mensahe/grade.cpp) draws timed cards, vignette, grain and the final fade. Captions and frame count are specific to this film.
- [replay.sh](../scripts/mensahe/replay.sh) checks inputs and builds in a new folder. The replay is for private review. The source log records no distribution or monetization clearance.
