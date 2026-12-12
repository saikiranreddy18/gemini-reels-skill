# Real-footage talking head (someone's camera clip)

## Quality enhance (ffmpeg only, no AI upscaler)

```
nlmeans=s=2.2:p=5:r=11,deband=1thr=0.012:2thr=0.012:3thr=0.012,scale=720:1280:flags=lanczos,cas=0.45,
scale=1080:1920:flags=lanczos,cas=0.55, <COLOUR GRADE HERE> ,noise=alls=4:allf=t
```

## Colour grade (warm skin, teal shadows, cooler wall, more contrast, vignette)

```
colorbalance=rs=-0.07:gs=-0.01:bs=0.09:rm=0.035:bm=-0.03:rh=0.02:bh=-0.02,
curves=master='0/0.02 0.22/0.17 0.5/0.5 0.78/0.83 1/0.98',
eq=contrast=1.06:saturation=1.12:gamma=0.97,vibrance=intensity=0.18,vignette=angle=PI/5:mode=forward
```

Encode the graded clip once (libx264 crf 14, bt709 tags), use it muted in the page, mux the original audio + SFX afterwards. Rebuild the glitch frames from the graded first frame. Keep the wall neutral/cool, warm only the skin (a too-yellow first grade was a past mistake).

## "UI motion" style

- **Split-screen**: footage shrinks into a rounded window (x90, y380, 900x770, 6px white border, radius 40) over its own blurred, darkened copy + thin white grid lines; a glassy white card below.
- **Glassy white UI cards** (radius 34, inner white highlight, app tile with a red gradient icon, "..." pill): segmented toggle with a red knob, red gradient slider with labels.
- **Red gradient full-screen scene** revealed by a red blob wipe (clip-path circle from the bottom-right corner), white headings, tilted white cards, stamp, pill.
- **Pixel / mosaic transition**: 90x90 red squares cover the frame, then fade out in a deterministic random order revealing the footage.
- Heading on the wall above the head (group top 52, heading 150 px); cards on the table below the hands (y >= 1600). Nothing over the face or hands.

## Watermark (user's name)

Segoe UI Black 250 px, white at ~30% opacity with a light white stroke + soft shadow, rotated 28 deg, centred near y 1000, over the whole video (PNG made with PIL, ffmpeg overlay, re-encode crf 15, audio copied). Always semi-transparent, never solid.
