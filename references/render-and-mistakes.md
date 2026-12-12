# Render, verify, deliver, archive

No HyperFrames? Use `scripts/render.py` (Playwright seek-render) - see real-footage-16x9.md for the page contract.

```powershell
npx hyperframes snapshot -o renders/snap --at t1,t2,... --no-end   # look at every heading, card, move, transition
$env:HF_SEGMENTED_CAPTURE="true"; npx hyperframes render -o renders/v.mp4 --browser-timeout 300 --player-ready-timeout 180000
ffmpeg -i renders/v.mp4 -i renders/mix_nomusic.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest renders/final.mp4
ffmpeg -i renders/final.mp4 -af loudnorm=print_format=summary -f null -   # about -14 LUFS
```

- Use short output names (Windows path-length error). The "video nested in timed element" lint error is expected.
- Finish all changes before the final render; check frames from the FINAL file (not only snapshots).
- Deliver with a clear name first; ask before replacing an archived final.
- Archive pattern (one folder per video): `final.mp4`, `image wide.jpg`, `image close.jpg`, `my avtar\my avtar 1..N.mp4`, `flow clips\` (original Flow names). Extra versions (e.g. `final new sfx.mp4`) go next to final.mp4, never over it.
- Delete files only when the user says so, and only to the Recycle Bin.

# Mistakes already made - never repeat

- A leftover JS line for a removed element (`null.appendChild`) froze the whole timeline - after removing an element, search for its id.
- A loop variable named `t_` overwrote the `t_()` helper in the SFX script, so the SFX file silently did not update for several rounds - never shadow helper names; check the cue count.
- Shoulder tags: CSS `display:flex` overrode the `hidden` attribute - hide with `display:none !important`.
- Double head at the close look: the wide clip showed behind the close clip - clip the wide clip to the legs and hard-cut.
- Fireworks / pin rings visible from frame 0: `fromTo` with immediateRender true sets the "from" state at load - use `immediateRender:false` for later effects and set opacity 0 first.
- Scene exits / camera moves inside the 0.2 s hold made headings vanish too early - exit after the hold.
- Long small-words lines overflowed the frame; headings collided with the decor squares - shorten text / reduce heading size and snapshot.
- A solid watermark covered the face - keep it semi-transparent.
- A too-yellow first grade - keep the wall neutral/cool, warm only the skin.
- Flow "Something went wrong" - just Try again; the approval prompt only comes when it works.
- Don't install new packages in a hurry - check what is already installed first.
- A pop-in that outlasts its exit leaves the element on screen into the next scene - shorten late pops or exit after they finish.
- Single-pass loudnorm on a short mix overshoots (-11.7 LUFS, 0 dBTP) - use two-pass linear loudnorm.
- A text gradient on the parent does not show through split letter spans - put the gradient on each letter.
- The full guide grade on already-warm footage went orange - use the milder grade in real-footage-16x9.md and compare side by side.
