---
name: avatar-motion-reels
description: Edit talking-head videos into premium motion-graphics edits (9:16 reels or 16:9 YouTube clips) from AI-avatar clips (Google Flow), a keyed still photo, or real camera footage - red Inter Tight kinetic headings, glitch hook, presenter window moves and zooms, 0.2 s holds, counters, UI cards, giant word behind the head, synthesised SFX, no music. Use when the user asks to edit a talking-head clip "in this style", with "this font, placement, animation, SFX and workflow", or mentions the Full Guide / Harsh's method.
---

# Avatar motion-graphics edits

Turns a talking-head clip into a kinetic-typography + UI motion-design edit. Every spoken keyword becomes a big animated red heading; cards, counters and icons act out each line; the presenter moves and zooms; SFX hit every animation; it ends on a close look with a giant word behind the head.

Based on "The Full Guide" (by Harsh), extended with what worked on real footage in 16:9. Works in any agent that reads SKILL.md (Gemini CLI, Antigravity, Claude, Codex, Cursor). Follow this spec exactly unless the user says otherwise.

## Ground rules

- **Font + placement are the most important rule** - Inter Tight, red #b8000a headings, exact CSS in `references/style-spec.md`. Never change them.
- **Paid AI generations (Google Flow credits): the user approves every one, one request at a time.** Never "Always approve". State clip count and credits first.
- NO background music. Voice + SFX only.
- Nothing (text, cards) over the presenter's face or hands.
- A video is "done" only after: final render -> audio mux -> frames checked from the FINAL file -> loudness ~-14 LUFS.
- Delete files only when the user says so (Recycle Bin). Never overwrite an archived final; check what is installed before installing.
- The user's own standing rules win over this skill unless they ask for this style for that clip (e.g. a "clean tutorial, no zooms/SFX" rule).

## Tools

ffmpeg, Python (numpy / scipy / PIL / OpenCV / faster-whisper / rembg / playwright), GSAP + Inter Tight (npm: `gsap`, `@fontsource/inter-tight` - load fonts locally, not from Google Fonts). Rendering: HyperFrames (`npx hyperframes`) if installed, otherwise `scripts/render.py` (Playwright seek-render, frame-exact). Google Flow for avatar clips, Chatterbox for a voice clone (optional).

## Workflow

- **Look at the footage first**: probe it (size, fps, duration), make a contact sheet, decide the source type and the frame (9:16 or 16:9 - keep the source's shape unless asked).
- **Transcribe** with faster-whisper small, `word_timestamps=True` -> `words.json`. Telugu/Hindi speech: transcribe with `language="en"` to get English keywords with timings (the on-screen text is English); confirm wording with the user if unsure. Pass audio as a numpy array if `av.open` errors.
- **Prepare the presenter**:
  - AI avatar: photos + Flow clips (`references/avatar-flow.md`), key with `scripts/talk4.py`.
  - Still photo: `scripts/greenkey.py`; voice via Chatterbox (`references/audio.md`).
  - Real footage: remove any watermark (ffmpeg `delogo`), grade + enhance, extract frames at 1080p (`references/real-footage.md`). For the close look, cut the presenter out with `scripts/cutout.py` on the ending frames only.
- **Glitch hook frames**: `scripts/glitch.py first_frame.jpg page/assets`.
- **Build the page**: one heading per sentence, graphic on the spoken word, 0.2 s hold, exits after the hold. Start from `templates/real-footage-16x9.html` for 16:9 real footage; for 9:16 follow `references/style-spec.md` directly.
- **Snapshot** key moments (every heading, card, move, transition) and look at them; fix; repeat.
- **SFX + mix**: `scripts/sfx.py` (rewrite CUES per video), then two-pass loudnorm to -14 LUFS / -1.7 dBTP.
- **Render, encode, mux, verify the final file, deliver, archive** (`references/render-and-mistakes.md`).

## Standard checklist

- Font + placement exactly per spec; long headings auto-fit to the column (never overflow).
- Glitch hook (6 frames, 0-0.34 s) + fast zoom-out 1.85x -> 1x in 0.62 s (expo.out).
- 0.2 s hold after every heading / sentence end; exits and camera moves start after it.
- Presenter moves left/right for cards AND zooms in/out in places (slow -> fast).
- Every number counts up (en-IN commas) with the number-roll + ding SFX.
- Creative UI graphics (sliders, toggles, search bar typing, doc with link chip, subscribe button with cursor click, comment bubble + reply) instead of plain text cards.
- Close look ending: giant red gradient word behind the head (+ outline copy), swaps with the keywords of the last line; CTA cards on the empty sides.
- Ends on last word + 0.2 s hold; no idle tail. No music.

## Files

- `references/style-spec.md` - font/placement + CSS, look & components, hook, movement, holds, GSAP helpers.
- `references/real-footage-16x9.md` - the 16:9 real-footage layout (window on a light set), grade numbers that worked, close-look matte, renderer contract.
- `references/real-footage.md` - ffmpeg enhance + colour grade, UI-motion style, watermark.
- `references/avatar-flow.md` - Google Flow steps, credits, prompts, clip placement.
- `references/audio.md` - voice-over, full SFX palette and cue points, mix levels.
- `references/render-and-mistakes.md` - render/verify/archive + mistakes never to repeat.
- `templates/real-footage-16x9.html` - working page (Nano Banana Part 4 edit): hook, 3 window scenes, close look; replace texts, cue times and cards.
- `scripts/` - `greenkey.py` (photo key), `talk4.py` (Flow clips -> alpha webms + voice), `glitch.py` (hook frames), `cutout.py` (person matte), `render.py` (Playwright frame render), `sfx.py` (SFX synth + mix).
