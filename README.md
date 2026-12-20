# Astra Recap

A Codex skill for cutting real footage into a vertical flashback. Open on a question, interrupt it with a history that changes how we hear it, then return to the real answer on a musical cue.

[Full Mensahe prompt and replay](skills/astra-recap/references/mensahe.md) · [Editing workflow](skills/astra-recap/SKILL.md) · [Source log](skills/astra-recap/references/sources.md)

## Try it in Astra

Open this repo or the linked faceless-channels workspace in a new session. Copy the prompt below for the original project. This is a reconstruction of the creative brief across revisions.

```text
Use $astra-recap to make a 60-second vertical Reel from our Sara–BBM archive. Play it like a painfully sincere breakup film. Start with the reporter outside the church asking if Sara has a message for BBM. No music yet. Cut away just before she answers.

Flash back to “I love you, BBM!” and bring in Sienna Spiro’s “The End of the World.” Show their joined hands, the proclamation, the split, both friendship interviews with the real pause, the two impeachment proceedings with the court ruling between them, and the later “You cannot force anyone to love you.” Bring the chorus back for the vote. Use two quick church shots, then return to the same camera outside. Let the gesture land on the last “goodbye.” No text or extra joke at the end.

Use only real recordings. Verify dates, preserve context, and use small gold dates with cream Tagalog captions. Keep quotes in the original language. Save a new local cut with a source log and review sheet. Don’t post it.
```

## Start a different story

```text
Use $astra-recap on [folder or recordings]. Open on [question or unfinished action]. Before [the reveal], flash back to [earlier promise or contrast]. Find and verify the two or three moments that explain what changed. Use [song or local file] and bring it in after [line]. Return to the real ending on [word or musical accent]. Keep [language and visual preferences]. Deliver a private [duration] vertical cut and a checked timeline.
```

For a planning pass, end the prompt with “Give me the source shortlist and timed edit plan first. Stop before rendering.”

## What ships

- `.agents/skills` links to `skills` for project discovery. The skill runs independently or alongside `$faceless-studio`. It does not manage accounts, post content or select an Astra model.
- [check_cut.py](skills/astra-recap/scripts/check_cut.py) decodes a local portrait export, measures audio, checks timing and makes review sheets. It needs only Python 3.11+ and FFmpeg with ffprobe.
- [The Mensahe recipe](skills/astra-recap/scripts/mensahe/) reproduces the approved edit when the original Mac archive is available. The editing instructions work without that archive. Video, music, credentials and rendered files stay out of Git.
