# Style spec - font, look, hook, movement, timing, animation

## 2. FONT + PLACEMENT (most important - never change)

Font family: **Inter Tight** (Google Fonts, weights 500-900):

```html
<link rel="stylesheet"
 href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700;800;900&display=block" />
```

| Element | Style | Placement (1080x1920) |
|---|---|---|
| Main heading (.hd) | Inter Tight 900, 175px (long words smaller: Relationships 136, Communicate 150, Clear Message 118, Won't Work 140, Worry 190), letter-spacing -0.055em, line-height 0.94, deep red #b8000a, text-shadow 0 14px 34px rgba(184,0,10,0.22) | Centred; heading group starts at top 196px: small words 196-250, heading ~260-420, subline ~435-480. Always above the head (head top ~640). |
| Small words above (.tw) | Inter Tight 700, 50px, #2b2b2f, letter-spacing -0.025em. Either a LEFT and RIGHT part ("different" ... "parts of") sliding apart from the centre with blur, or one centred line. | Directly above the heading, same width as the heading. |
| Subline (.sb) | Inter Tight 600, 42px, grey #55555b, words blur in one by one. | Directly under the heading. |
| Decor squares (.dq) | 46x46px, 3px #2b2b2f border, radius 13px, rotate slowly (+180 / -180 deg over the video). | x 58 and x 976, y 316 (beside the heading). |
| Grey full-screen scenes | Same layout; heading WHITE, small words #e9e9ee. | Same positions. |
| Close-look ending | Small line Inter Tight 700 50px; giant word Inter Tight 900 ~176-206px, red gradient fill (#ec1c26 -> #8e0008), an outline copy first (2.5px stroke rgba(184,0,10,0.38)). | Small line y~66, giant word y~138, head top ~300 overlaps the bottom of the word. |
| Real footage (person fills frame) | Heading 150px, same colours. | Group top 52px (wall above the head); cards on the table below the hands (y >= 1600). |

CSS (copy exactly):

```css
.hg { position:absolute; left:0; width:1080px; text-align:center; top:196px; }
.hw { display:inline-block; text-align:left; }
.tw { display:flex; justify-content:space-between; gap:70px; padding:0 0.1em; font:700 50px/1.05 "Inter Tight";
 letter-spacing:-0.025em; color:#2b2b2f; white-space:nowrap; }
.tw.c { justify-content:center; }
.hd { font:900 175px/0.94 "Inter Tight"; letter-spacing:-0.055em; color:#b8000a; white-space:nowrap;
 text-align:center; text-shadow:0 14px 34px rgba(184,0,10,0.22); }
.sb { text-align:center; font:600 42px/1.1 "Inter Tight"; letter-spacing:-0.02em; color:#55555b;
 margin-top:10px; white-space:nowrap; }
.gk .hd { color:#fff; text-shadow:0 12px 34px rgba(0,0,0,0.35); } .gk .tw, .gk .sb { color:#e9e9ee; }
.dq { position:absolute; width:46px; height:46px; border:3px solid #2b2b2f; border-radius:13px; }
```

HTML pattern:

```html
<div class="hg"><div class="hw">
 <div class="tw"><span class="l">different</span><span class="r">parts of</span></div>
 <div class="hd" data-split="ch">India</div>
 <div class="sb" data-split="w">...</div>
</div></div>
<!-- data-split="ch" splits into letters (heading), "w" into words -->
```

A too-wide small-words line overflows the frame: keep it short (move the rest into the subline). Check every heading in a snapshot.

## 3. Look and components

- **Light scene background**: radial gradient #f6f6f7 -> #e6e6e8 -> #cbcbce + soft vignette. Accent red #e0141e / #b8000a. No green, no lime, anywhere.
- **Charcoal-grey full-screen scenes** (presenter hidden): radial #9b9ba1 -> #5d5d63 -> #2e2e33 -> #1c1c20. 1-2 per video (phone with notifications, timeline, 3-step flow). If the presenter should stay visible, make it a light scene (presenter left, graphic right).
- **Comment-bubble hook card**: white rounded card at top (x120, y250, w840), avatar circle + a question ("Why is nobody buying from me?") + "Reply - ..." line; pops at 0.3-0.36 s, leaves before the first heading.
- **White cards** (.wc / .pc): radius 28-32px, white, shadow 0 24px 54px rgba(30,30,40,0.16), titles Inter Tight 800.
- **Counters**: every number counts from 0 (or a start value) with power2.out, en-IN commas: prices (Rs 999 / 2,500 / 4,800), 0 -> 100/100, views 1,284 -> 0, ad budget Rs 5,00,000 -> 0, screen time 0h -> 3h 12m, Day 1 -> 365, likes 0 -> 10,400, enquiries +128.
- **India map**: dotted map (no card) from a polygon, red dots, round client photos on states with white border + red ring + state label pill.
- **Orbit**: 6 round photos or social badges (IG / YT / FB / heart / chat / chart) orbit around and slightly below the head (ellipse centre y 800, rx 410, ry 168, tilt -6 deg); front items big and bright (above the presenter), back items small, faint, blurred, behind the presenter.
- **Phone mock-up**: 480x960 black phone, red glow outline; lock screen 9:41 + notifications, or a scrolling feed of the user's work videos; app icons around it.
- **Creative graphics**: tear-off calendar counting days + battery draining to 3%, before/after slider with a work video, 3-step vertical flow (Find -> Trust -> Choose), checklist with ticks, price cards with a cursor click and a "Cheapest" strike, stamp "ACCEPTED".
- **Close-look background**: dot grid (26px, masked to the top) + moving red wave line behind the presenter (no rays / rings / particles), giant word behind the head, no tags on the body.

**Scene recipe (one heading per sentence)**: sentence start -> small words appear. Keyword spoken -> heading letters fly in. The line's graphic pops in 0.05-0.3 s before the word it illustrates. Sentence end -> 0.2 s hold, then everything blurs out and the next scene starts. Two headings in one sentence: swap with a short blur-out (0.22 s).

## 4. Hook: glitch reveal + very fast zoom-out

Six baked frames of the presenter (from the cut-out still or the first video frame): g0-g2 blown-out white frames with horizontal smear, pixel-stretch bands, mosaic blocks, cyan/yellow corruption blocks and a grey slab over the head; g3-g5 the presenter in horizontal slices displaced sideways with RGB split (amplitude 60/30/10 px, split 12/6/3 px). Shown at 0, 0.067, 0.133, 0.2, 0.25, 0.3 s; the real presenter appears at 0.34 s. Simultaneously the stage zooms from 1.85x on the face to normal framing in 0.62 s (expo.out).

```js
const GF = [0.0, 0.067, 0.133, 0.2, 0.25, 0.3];
GF.forEach((t,i)=>{ tl.set("#gf"+i,{opacity:1},t); tl.set("#gf"+i,{opacity:0}, i<5 ? GF[i+1] : 0.34); });
tl.fromTo("#stage", {x:540-1.85*540, y:860-1.85*715, scale:1.85},
 {x:0, y:0, scale:1, duration:0.62, ease:"expo.out"}, 0);
```

Hook SFX: digital glitch (0.04), soft whoosh (0.0), static burst (0.0), sub drop (0.05), camera shutter (0.34), notification pop on the bubble (0.36).

## 5. Person movement: move, zoom in, zoom out, close look

The presenter sits in a `#stage` div (transform-origin 0 0). Base box of the 900x1600 photo: left 206, top 523, 648x1152 (scale 0.72) -> person ~1000 px tall, centred, feet at y 1640. Framings are computed around the feet anchor (540,1640):

```js
const fr = (X, s=1, Y=0) => ({ x: X + 540*(1-s), y: Y + 1640*(1-s), scale: s });
const C = fr(0), R = fr(240), L = fr(-250); // centre / right (cards left) / left (cards right)
const RZ = fr(240,1.1), LZ = fr(-250,1.14), CZ = fr(0,1.06), LZ2 = fr(-250,1.1); // zoomed variants
// move: slow start -> fast -> soft stop
const cam = (t,f,d=0.8) => tl.to("#stage", {...f, duration:d*1.35, ease:"power2.inOut",
 immediateRender:false}, t-0.15);
// zoom in / out: slow -> fast (punchier)
const zoom = (t,f,d=1.0) => tl.to("#stage", {...f, duration:d, ease:"expo.inOut", immediateRender:false}, t);
// close look (to the knees, head top at ~300 px)
const CF = { x:540-2.35*540, y:300-2.35*642, scale:2.35 }; // then a slow drift to 2.4 until the end
```

| When | Move |
|---|---|
| Cards on the left | `cam(..., R)` - presenter moves right |
| Cards on the right | `cam(..., L)` - presenter moves left |
| Big statement / push | `zoom(..., RZ or LZ2)` - zoom in (expo.inOut) |
| Coming back from a grey scene | set LZ while hidden, then `zoom(..., L)` = zoom out |
| Orbit / centre scene | `cam(..., C)` then a slow sine push to CZ |
| Last line | `cam(L7-0.28, CF, 0.72)`: close look, slow drift to 2.4x |

Every move gets a soft whoosh (slow whoosh / whip) at low volume. Never put cards where the moved presenter will be; check the frame mid-move.

## 6. Holds and timing

- 0.2 s hold after every heading / sentence end (0.5, 0.4, 0.3 were tested - 0.2 feels best). Also at comma clauses that get their own heading ("on time," "issue,").
- AI avatar: the hold is the clip's own idle frames (mouth closed) kept after the last word (HOLD_AFTER = 0.2 in talk4.py); comma pauses kept at 0.2 s (KEEP_K). Image / clone version: GAP 0.2 between lines + an insert-hold step for comma holds.
- Scene exits and camera moves start AFTER the hold (exit at next-line-start minus ~0.18 s), never inside it.
- Every graphic appears on the word where it is spoken (faster-whisper small, word_timestamps=True). Whisper puts the first word after a hold too early -> push cues that fall inside a hold to the hold end.
- The video ends right after the last word + 0.2 s hold.

## 7. Animation helpers (GSAP, paused timeline, seek-safe)

```js
const E3 = "power3.out", IR = { immediateRender:false };
const hdIn = (s,t,st=0.035) => tl.fromTo(chars(s), {opacity:0, yPercent:60, scale:0.9, filter:"blur(14px)"},
 {opacity:1, yPercent:0, scale:1, filter:"blur(0px)", duration:0.8, stagger:st, ease:E3}, t);
const sfIn = (s,t,st=0.06) => tl.fromTo(words(s), {opacity:0, y:18, filter:"blur(10px)"},
 {opacity:1, y:0, filter:"blur(0px)", duration:0.65, stagger:st, ease:E3}, t);
const topIn = (h,t) => { // left part slides from the centre to the left, right part to the right
 tl.fromTo(h+" .tw .l", {opacity:0, x:80, filter:"blur(14px)"}, {opacity:1, x:0, filter:"blur(0px)",
 duration:0.85, ease:E3}, t);
 tl.fromTo(h+" .tw .r", {opacity:0, x:-80, filter:"blur(14px)"}, {opacity:1, x:0, filter:"blur(0px)",
 duration:0.85, ease:E3}, t+0.08); };
const popIn = (s,t,extra={},rot=0) => tl.fromTo(s, {opacity:0, scale:0.7, y:50, rotation:rot-8,
 filter:"blur(10px)", ...extra},
 {opacity:1, scale:1, x:0, y:0, rotation:rot, filter:"blur(0px)", duration:0.85, ease:"back.out(1.15)"}, t);
const out = (s,t,d=0.28) => tl.to(s, {opacity:0, y:-24, filter:"blur(12px)", duration:d+0.12,
 ease:"power2.inOut", ...IR}, t-0.06);
const counter = (sel,from,to,t,d) => { const c={v:from};
 tl.fromTo(c,{v:from},{v:to,duration:d,ease:"power2.out",
 onUpdate:()=>{ document.querySelector(sel).textContent = Math.round(c.v).toLocaleString("en-IN"); }}, t); };
```

Rules: any later tween on an element already animated needs `immediateRender:false`. Random stagger must be deterministic (a hash per element, not Math.random) because the render is segmented. Smooth, not rushed: durations 0.6-0.9 s, soft back.out.
