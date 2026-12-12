# Real footage in 16:9 (what worked on the Nano Banana Part 4 edit)

The guide's real-footage rules assume a 9:16 frame with a wall above the head. A 16:9 camera clip usually has the head near the top and the person centred, so there is no room for headings. This layout fixes that.

## Layout (1920x1080)

- **Light set** behind everything: radial #f6f6f7 -> #e6e6e8 -> #cbcbce, inset vignette, dot grid 26px masked to the centre.
- **Presenter window**: the footage sits in `#win` inside `#stage` (transform-origin 0 0). The window animates between FULL (0,0,1920,1080, radius 0) and WIN (left 545, top 50, 850x980, radius 40, 6px white ring via box-shadow + soft drop shadow). The content inside is offset by the window's left/top so the person never shifts in the crop.
- **Moves**: stage x +420 = presenter right (text column left, x 80-900); x -445 = presenter left (text column right, x 1010-1850). Zoom anchor = window bottom-centre (970,1030): `fr(X,s) = {x: X + 970*(1-s), y: 1030*(1-s), scale: s}`.
- **Heading group** top 190 in the free column; heading auto-fits to the column (max ~740-780px); UI card below at top ~575, width ~740.
- **Decor squares** beside the heading, outside the window (the zoomed window reaches x ~995 when on the left).
- **Close look**: window back to FULL, then a push anchored near the word (1000,110), 1.0 -> 1.05 (expo.out) -> 1.09 (sine drift). Giant word: Inter Tight 900 ~200px, top ~2px, centred, red gradient fill on EACH letter span (gradient on the parent does not show through inline-block letters) + 2.5px outline copy. A person cut-out (`scripts/cutout.py`) sits above the word inside the same content box, so the word is behind the head and moves with the footage. CTA cards on the empty sides (left x 56, right x 1450), never over face or hands.

## Grade that worked (warm footage with string lights)

The guide's full grade went too orange on already-warm footage. This milder version cooled the wall and kept skin natural:

```
colorbalance=rs=-0.04:gs=0:bs=0.06:rm=-0.02:bm=0.02:rh=-0.05:gh=-0.01:bh=0.05,
curves=master='0/0.015 0.25/0.23 0.5/0.5 0.78/0.80 1/0.98',
eq=contrast=1.03:saturation=0.97:gamma=1.02,vignette=angle=PI/6:mode=forward
```

Full chain to frames: `delogo=x=..:y=..:w=64:h=64,nlmeans=s=1.6:p=5:r=9,scale=1920:1080:flags=lanczos,cas=0.5,<grade>,noise=alls=3:allf=t` -> `work/fr/%04d.jpg` (q 2). Always compare before/after side by side.

Watermarks: crop and zoom the corner to find the exact box, then `delogo` (Flow/Gemini sparkle in a 1280x720 clip was x 1128, y 568, 64x64).

## Renderer contract (`scripts/render.py`)

The page loads footage frames as images (`frames/NNNN.jpg`, symlink to `work/fr`) and mattes (`matte/NNNN.png`), and exposes:

- `window.__ready` - resolves after fonts load and the timeline is built.
- `window.__render(t)` - loads frame `floor(t*source_fps)`, waits for decode, calls `tl.time(t)`, waits two animation frames.

Render at 30 fps (footage frames repeat; graphics stay smooth). ~400 frames take ~1.5 min. Encode: `libx264 -crf 16 -pix_fmt yuv420p` with bt709 tags, then mux the final mix with `-c:v copy -c:a aac -b:a 192k -shortest`.

## Bugs found on this edit

- A popIn longer than the gap to its exit (0.85 s pop, exit 0.4 s later) ends AFTER the exit and leaves the element visible into the next scene. Give late pops a short duration (0.45 s) or exit after the pop ends; check the frame after every exit.
- Single-pass loudnorm on a 13 s mix landed at -11.7 LUFS, 0 dBTP. Always do the two-pass linear loudnorm to -14 / -1.7.
- Telugu audio: Whisper `language="te"` returned nothing; `language="en"` gave a usable English translation with word times.
