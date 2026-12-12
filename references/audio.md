# Voice-over, SFX and mix

## Voice-over

Always the same approved voice = the voice of the first AI-avatar video (e.g. a clear, warm, confident young Indian male voice with a light Indian English accent). Stock TTS voices sound robotic next to the avatar - avoid them.

| Version | How the voice is made | What to install |
|---|---|---|
| AI avatar (Flow) | Comes from the Flow lip-sync clips. Clip 1 alone first, then the rest "in the SAME voice as the previous video". One script line per clip. `talk4.py` cuts the audio, trims silences, keeps 0.2 s holds, joins into `renders/voice2.wav`. | Nothing - only the Flow clips (720p Original size). |
| Image-only (still photo) | Chatterbox voice clone, `renders/ref_voice.wav` = 12 s of the approved Flow voice. exaggeration 0.5, cfg_weight 0.4, temperature 0.7, one seed per line (4321 + line). Each line separately, silence trimmed (-45 dB), light compressor (threshold -20 dB, ratio 2), lines end to end. | Python 3.12 venv, `pip install chatterbox-tts` (0.1.7). Weights auto-download (ResembleAI/chatterbox). CPU ~1 min per line on 8 GB RAM. |
| Real footage | The person's own camera audio, extracted with ffmpeg, no processing except loudness in the mix. | Nothing. |
| Word timing (all) | faster-whisper small (Systran/faster-whisper-small), `word_timestamps=True`, on the final voice track -> `renders/words.json`. | `pip install faster-whisper`. |

Voice rules:
- Natural, not script-reading: calm, relaxed conversational pace. With the clone, slow every line 8% (`atempo=0.92`). In Flow prompts: "calm, natural, relaxed conversational pace (not rushed)".
- No over-acting (exaggeration 0.8 / cfg 0.3 / extra ?! sounds fake).
- Internal pauses > 0.25 s cut to 0.08 s. 0.2 s hold after every heading / sentence end and comma clauses with their own heading.
- First word within ~0.3-0.5 s (the glitch hook runs over it). End on last word + 0.2 s - no idle tail.
- Transcribe every clip/line and compare with the script; regenerate only a wrong line.
- Files: `renders/voice2.wav`, `renders/voice2_lines.json`, `renders/words.json`. Back up every voice version before changing it.
- The voice is muxed only at the end; the HyperFrames page has all videos muted.

## SFX - every sound + where it goes

All SFX are synthesised with numpy (48 kHz stereo, licence free) and mixed by a small Python script. The same sound within 0.2 s is dropped. Whooshes stay soft. Never shadow helper names in the SFX script (a loop variable `t_` once overwrote the `t_()` helper); print and check the cue count after every change.

| Sound (code) | Where it goes |
|---|---|
| Digital Glitch (s_glitchfx) | Hook (0.04 s), distorted reveal |
| Whoosh / Soft Sweep (s_softwhoosh) | Hook zoom-out, small-words reveals, heading swaps (gain 0.08-0.16); also grey -> light scene |
| UI Pop (s_uipop) | Graphics / photos / app icons popping in |
| Rising Whoosh (s_risewhoosh) | Graphs / bars growing, orbit spinning up, zoom into the close look |
| Transition Whoosh (s_transwhoosh) | Light scene -> grey full-screen scene |
| Digital Ping / UI Click (s_ping, s_uiclick) | Nodes lighting up, steps, cursor clicks, bursts |
| Notification Click (s_notifclick) | Phone notifications, small pills, client photo pops |
| Glitch Hit (s_glitchhit) | Strike-throughs, "overdue", pixel transition |
| Impact Pop (s_impactpop) | Key headings (India, Exist, Won't Work, Likes), stamps |
| Multiple UI Clicks (s_multiclick) | Several chips / spiky graph |
| Toggles (s_toggle) | Ticks, "Done" pills, toggles, sliders, battery-empty blink |
| Soft Impact (s_softimpact) | Most headings landing, landing on the close look |
| Notification Pop (s_notif) | Comment bubble, chat bubble, WOW stickers, notification stack |
| UI Card Pop (s_cardpop) | Every card / phone / reel / tracker entering |
| Cinematic Hit (s_cinehit) | Big words (Relationships, Business, PROMISED, DM ME NOW) - cue 0.45 s early |
| Success Impact (s_success) | Payoff headings (Quality, Choose You, Clear Message) - cue 0.6 s early |
| Soft UI Click (s_softclick) | Tags, document lines, tick boxes |
| CTA Pop (s_ctapop) | DM / Save pills at the end |
| Soft Outro Whoosh (s_outro) | Optional at the very end (low) |
| Slow whoosh (s_slowwhoosh) | Every presenter move / zoom (gain ~0.1) |
| Swish (s_swish) | Cards sliding with motion blur, feed swipes, before/after wipe |
| Number counter (s_rollcount) | EVERY counting number: digital roll rising in pitch + confirm ding (not tick-tick) |

Extended palette:

| Sound (code) | Where it goes |
|---|---|
| Riser / Shepard tone (s_riser) | 1.2 s into a big heading (Relationships, Business) |
| Whip (s_whip) | Fast pushes / zoom-ins, heading swaps, wipes |
| Reverse cymbal / Suckback (s_revcym) | Into a hard cut: light -> grey, into the close look |
| Braam (s_braam) | Biggest dramatic word (Worry, Choose You, PROMISED, DM ME NOW) |
| Sub drop (s_subdrop) | Hook, "Communicate", "Relationships", final giant word, stamp (gain 0.15-0.24) |
| Stinger (s_stinger) | Reveals / strikes ("India", "Exist", "VS", price strike, "Rs 0") |
| Drone (s_drone) | Very low bed under grey full-screen scenes only (gain ~0.07) |
| Static (s_static) | Hook, pixel transition |
| HUD beep (s_hud up/down) | Map building, scanner, counters, battery power-down |
| Camera shutter (s_shutter) | Avatar appears after the glitch, white flash grey -> light |
| Paper flip (s_paper) | Calendar flipping, documents, plan cards |
| Room tone | Not used (adds hiss) |

## Audio mix (no background music)

- Voice loudnorm -15 LUFS; SFX bus loudnorm -29 LUFS (14 LU under the voice); `amix normalize=0`, volume +1..2 dB, `alimiter limit=0.8` -> final about -14 LUFS, true peak about -1.7 dBTP.
- NO music track (the user can add music afterwards around -25 LUFS).
- Normalising the SFX bus means a louder new SFX makes the others quieter: measure SFX-only RMS at key moments before/after (old pops should change by 1-2 dB at most).

```
ffmpeg -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest final.mp4
```
