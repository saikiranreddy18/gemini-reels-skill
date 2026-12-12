# AI avatar with Google Flow

Flow = flow.google.com (plan with credits needed). Model: Omni 1.2 Flash (Flow agent), vertical 9:16, 6 s or 8 s per clip.

**Credits: the user approves each generation, one request at a time (never "Always approve in project").** Costs seen: 6 s clip = 18 credits, 8 s clip ~ 24-30; 7 clips ~ 140-150 credits. Count clips and credits before generating and tell the user.

## A1. Prepare the photo (before Flow)

- Start from a full-body green-screen photo, 900x1600 (seated on a stool, hands clasped). Check the person box with `scripts/greenkey.py` (example: x 178-749, y 165-1552).
- **Wide upload** = photo resized to 1080x1920 (`photo_wide_green.jpg`). Used for every line except the last.
- **Close upload** = crop x 145..783, y 0..1134 of the 900x1600 photo, resized to 1080x1920 (`photo_close_green.jpg`). Only for the last line (close look). This crop maps exactly onto the wide photo in the page (left 310.4, top 523, 459.36x816.48 inside the stage).

## A2. In Flow

- flow.google.com -> New project.
- Upload both photos: + (Add media) -> Upload.
- Prompt box -> + (Add ingredients) -> click the wide photo -> Add to prompt.
- Type the clip 1 prompt (A3) -> Enter. The agent shows "Generate 1 video, costing 18 credits?" -> user approves (only this one).
- "Something went wrong. Please try again." -> click Try again (no credits used).
- Check clip 1: face identical, hands clasped, whole line spoken, green background clean. Clip 1 fixes the voice.
- Attach the wide photo again and send ONE request for all other wide lines (batch prompt) -> approve that one request.
- Attach the close photo and send the close-up prompt for the last line -> approve.
- Download each clip: right-click tile -> Download -> 720p Original size. Files arrive as `Man_speaking_to_camera_xxxx.mp4`.
- Move them into `assets/talk/dl`, transcribe each with faster-whisper to map clip -> line, copy as `raw1..rawN.mp4` in line order. Keep the originals for the archive (plus copies named "my avtar 1..N").

One clip per line: 6 s for short lines, 8 s for long lines.

## A3. Prompts

**Clip 1 (wide photo, alone - sets the voice):**

```
Create ONE vertical 9:16 video, 6 seconds, with Omni 1.2 Flash, that animates this attached photo using it as the exact first frame (no character entity). IDENTITY LOCK: the man's face must stay exactly identical to the photo in every frame: same face shape, eyes, eyebrows, nose, lips, beard, skin tone, hairline and swept-up hairstyle; do not beautify, smooth, slim, age or alter any facial feature. Keep the exact same <outfit + shoes + watch + stool description>. Keep the plain flat bright green chroma-key background and the soft floor shadow exactly as in the photo; the background must stay pure even green. He stays seated and speaks directly to the camera with accurate, natural lip-sync in a clear, warm, confident young Indian male voice with a light Indian English accent. PACING: he starts speaking right away (within half a second) at a calm, natural, relaxed conversational pace (not rushed), one continuous flow with only tiny breaths at commas, and says this WHOLE line clearly without cutting any words: '<LINE 1>'. After the last word he stays quiet with his mouth closed and a light smile until the video ends. Natural expressions with a light friendly smile; only mouth and jaw move for speech. No posing: his hands stay clasped on his knee the whole time, no hand gestures, no change of posture. Natural blinking, very small head nods only. Locked-off static camera, full body in frame, no camera movement, no zoom, no text, no captions, no music, no sound effects, only his voice.
```

**Other wide lines in one request:**

```
Create 5 separate vertical 9:16 videos with Omni 1.2 Flash, exactly like the previous video of this man (same rules, same voice): each one animates this attached photo, using it as the exact first frame (no character entity). IDENTITY LOCK: ... (same as clip 1) ... He stays seated and speaks directly to the camera with accurate lip-sync in the SAME voice as the previous video: ... PACING: ... after the last word he stays quiet with his mouth closed and a light smile until the video ends. He must say the WHOLE line clearly, do not cut or skip any words. ... (same rules) ...
The lines: Video 1 (8 seconds): '<LINE 2>' Video 2 (8 seconds): '<LINE 3>' with a short natural pause after 'find you', 'trust you' and 'choose you'. Video 3 (8 seconds): '<LINE 4>' Video 4 (8 seconds): '<LINE 5>' Video 5 (6 seconds): '<LINE 6>'
```

(Expand the "..." parts with the full clip-1 wording when sending.)

**Last line (close photo):**

```
Create ONE vertical 9:16 video, 6 seconds, with Omni 1.2 Flash, exactly like the previous videos of this man (same rules, same voice), but it animates THIS attached close-up photo, using it as the exact first frame (no character entity) and keeping this closer framing. IDENTITY LOCK: ... Keep the plain flat bright green chroma-key background exactly as in the photo ... after the last word he stays quiet with his mouth closed and a warm smile until the video ends. He must say the WHOLE line clearly: 'If you need a video editor, DM me now.' ... No posing: his hands stay clasped the whole time ... Locked-off static camera, no camera movement, no zoom, no text ... only his voice.
```

Rules: describe the exact outfit / stool of the photo; 8 s for long lines, 6 s for short; add "with a short natural pause after ..." only where a heading needs a 0.2 s hold inside the line; never ask for gestures (poses look fake); one take per clip unless a word is missing.

## Keying and placing the clips

Run `scripts/talk4.py` (see SKILL.md). It patches the Flow sparkle watermark (x 0.785-0.880 W, y 0.878-0.935 H) from the source photo, keys person + floor shadow into VP9 alpha webms, cuts silences (silencedetect -36 dB / 0.12 s; -28 dB if room tone), lead-in -0.03, tail +0.08, internal pauses > 0.25 s -> 0.08 s, heading pauses kept at 0.2 s, 0.2 s idle hold after the last word.

```html
<div id="wideVid" class="a" style="left:206px;top:523px;width:648px;height:1152px;z-index:5"> wide clips </div>
<div id="closeVid" class="a" style="left:310.4px;top:523px;width:459.36px;height:816.48px;z-index:5;opacity:0"> close clip </div>
<video class="clip" src="assets/talk/t{k}_alpha.webm" muted playsinline data-start="{start}" data-duration="{dur}"
 data-media-start="{ms}" data-track-index="{40+i}"
 style="position:absolute;left:0;top:0;width:100%;height:100%"></video>
```

```js
// hook: glitch frames over the still, the talking clip takes over at 0.34 s
gsap.set("#wideVid",{opacity:0}); tl.set("#wideVid",{opacity:1},0.34);
// close look: hard cut to the close clip; keep only the legs of the wide clip (no double head)
tl.set("#closeVid",{opacity:1},L7); tl.set("#wideVid",{clipPath:"inset(816px 0px 0px 0px)"},L7);
```

When the close clip starts, keep the last wide clip running ~0.75 s under it, clipped to the legs, with a hard cut - otherwise you get a double head.

Check after keying: a frame on light grey shows no green rim, no watermark speck at bottom-right, soft shadow under the stool, fingers / shoelaces not cut off.
