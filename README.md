<div align="center">

<img src="assets/banner.png" alt="Avatar Motion Reels" width="100%">

<br>

**An agent skill that turns a talking-head clip into a premium motion-graphics edit.**<br>
Every spoken keyword becomes a big animated red heading, UI cards act out each line, the presenter moves and zooms, and every animation lands on a sound effect.

<br>

![Format](https://img.shields.io/badge/format-9%3A16%20%C2%B7%2016%3A9-b8000a?style=flat-square)
![Agents](https://img.shields.io/badge/agents-Gemini%20CLI%20%C2%B7%20Antigravity%20%C2%B7%20Claude%20Code-2b2b2f?style=flat-square)
![Render](https://img.shields.io/badge/render-GSAP%20%2B%20Playwright%20%2B%20ffmpeg-55555b?style=flat-square)
![Music](https://img.shields.io/badge/music-none-e6e6e8?style=flat-square)

</div>

---

## Before → After

<div align="center">

| Before (raw camera clip) | After (edited with this skill) |
|:---:|:---:|
| <img src="assets/before.gif" alt="Before: raw 14-second talking-head clip" width="100%"> | <img src="assets/after.gif" alt="After: motion-graphics edit" width="100%"> |
| [▶ before.mp4](assets/before.mp4) | [▶ after.mp4](assets/after.mp4) |

<sub>Both videos are muted (no sound). Same 14-second 16:9 clip: glitch hook, presenter window on a light set, red headings, UI cards, and a close look with a giant word behind the head.</sub>
<br><br>
<img src="assets/preview.jpg" alt="Frames from the edit" width="100%">
</div>

---

## What you get

| | |
|---|---|
| **Kinetic typography** | Inter Tight 900, deep red `#b8000a`, letters fly in with blur; small words slide apart above, a subline blurs in below. Exact sizes and positions, never improvised. |
| **Glitch hook** | Six baked glitch frames in the first 0.34 s plus a 1.85x to 1x zoom-out in 0.62 s. |
| **Presenter movement** | The presenter slides left or right to make room for cards, and zooms in and out (slow to fast) for emphasis. |
| **UI motion cards** | Sliders, toggles, a search bar that types, documents with link chips, a subscribe button with a cursor click, comment bubbles with replies. Every number counts up. |
| **Close-look ending** | A giant red gradient word sits *behind* the presenter's head (person cut-out), with call-to-action cards on the empty sides. |
| **Timing that breathes** | A 0.2 s hold after every heading; exits and camera moves only start after it. Graphics land on the spoken word, using word timestamps. |
| **Synthesised sound** | 22+ licence-free SFX made in code (whooshes, pops, number roll + ding, hits, braam, glitch). Voice + SFX only, no music, mixed to -14 LUFS. |

## Three ways in

- **AI avatar**: a photo becomes lip-synced clips in Google Flow, which are keyed into transparent video (`talk4.py`).
- **Still photo**: a green-screen photo is keyed with its floor shadow kept (`greenkey.py`), with a cloned voice.
- **Real camera footage**: watermark removal, a colour grade, and the presenter placed in a white-bordered window on a light-grey set (16:9) or full-frame (9:16).

## Install

The skill is a plain `SKILL.md` folder ([Agent Skills](https://agentskills.io) format), so it works in any agent that reads skills.

| Agent | Put the `avatar-motion-reels` folder in |
|---|---|
| **Gemini CLI** | `~/.gemini/skills/` (or `gemini skills link <path>`), then check with `/skills` |
| **Antigravity** | `~/.gemini/config/skills/` or `<project>/.agents/skills/` |
| **Claude Code** | `~/.claude/skills/` |
| **Codex / Cursor / others** | the agent's skills folder, or point it at `SKILL.md` |

```bash
git clone https://github.com/saikiranreddy18/avatar-motion-reels.git ~/.gemini/skills/avatar-motion-reels
```

**Requirements**

```bash
# Python
pip install numpy scipy pillow opencv-python faster-whisper rembg playwright
playwright install chromium
# Node (inside your video project)
npm i gsap @fontsource/inter-tight
# plus ffmpeg on your PATH
```

## Use it

Attach your clip and ask:

> Edit this clip in the avatar-motion-reels style.

The agent then works through these steps:

- Probes the footage and makes a contact sheet.
- Transcribes with word timestamps (Telugu and Hindi speech get English keywords).
- Grades the footage and builds the hook.
- Lays out one heading and one graphic per sentence.
- Snapshots key moments to check them, then synthesises and mixes the SFX.
- Renders, verifies frames from the final file, and delivers.

## Inside

```
avatar-motion-reels/
├── SKILL.md                      workflow, ground rules, checklist
├── references/
│   ├── style-spec.md             font, placement, CSS, components, hook, movement, GSAP helpers
│   ├── real-footage-16x9.md      16:9 window layout, grade, close-look matte, renderer contract
│   ├── real-footage.md           enhance + grade chain, UI-motion style, watermark
│   ├── avatar-flow.md            Google Flow steps, credits, full prompts
│   ├── audio.md                  voice-over rules, full SFX palette and cue points, mix
│   └── render-and-mistakes.md    render / verify / archive, mistakes never to repeat
├── templates/
│   └── real-footage-16x9.html    the working page from the demo edit
├── scripts/
│   ├── glitch.py                 hook glitch frames
│   ├── cutout.py                 person matte for the word-behind-head ending
│   ├── render.py                 frame-exact Playwright renderer (no HyperFrames needed)
│   ├── sfx.py                    SFX synth + voice mix
│   ├── greenkey.py               green-screen photo key with floor shadow
│   └── talk4.py                  Flow clips to keyed alpha webms + voice track
└── assets/                       banner, before/after videos (muted) and preview for this README
```

## Ground rules the skill follows

- The font and placement are fixed and never change.
- No background music.
- Nothing goes over the face or hands.
- Paid AI generations are approved one at a time.
- A video counts as done only after the final file's frames and loudness are checked.

## Credits

Built from **Harsh's "Full Claude Guide"** (the editing spec, Flow prompts and keying scripts), then extended and made agent-neutral by [Sai Kiran Reddy](https://github.com/saikiranreddy18) (Tech With Saikiran). The 16:9 real-footage workflow, renderer, SFX synth, glitch and cut-out scripts were added and tested on a real edit.

<div align="center"><br><sub>Made with care for creators who want premium, not cartoon.</sub></div>
