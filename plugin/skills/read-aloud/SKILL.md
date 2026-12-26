---
name: read-aloud
description: Read a text aloud into an audio file with voice2avatar, in Turkish, English and other languages, with a ready voice or the user's own cloned voice. Use when the user wants a voice-over, a text spoken, or their own voice cloned.
argument-hint: "[text]"
---

# Read a text aloud

1. **First use**: call `check_setup` and pass on what it says is missing. The first reading downloads 5 GB: say so before.
2. **Text**: write numbers, dates and abbreviations the way they should be spoken when they could be read in two ways.
3. **Voice**: `list_voices` shows the ready voices and the user's own. Without a wish, take `female`.
4. **Read**: `read_aloud(text, out_path, voice)`. Give the user the path and the length.

## The user's own voice

Ask whether it is their own voice or whether its owner allowed it, and wait for the answer; only then call
`clone_voice(..., owner_agreed=true)`. Good recordings are 15-30 s, quiet room, one speaker, normal speed. The voice stays on
this computer; `voice2avatar forget NAME` deletes it.

## With an avatar

`voice2avatar web --avatar avatar.glb` opens a page where an avatar from photo2avatar speaks and talks back.
