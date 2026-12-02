# Local GIF accents · v1.1

## What they are for

**The body is still a hand-drawn SVG story. A GIF is only an optional, small, short decoration.** A good GIF makes the drawing breathe. With the GIF turned off, the story still reads.

- **Must be SVG + SMIL:** the story line and its curve, the hero's contour, transitions, canvas growth, an important plot trigger, and the words.
- **A GIF may add:** a butterfly beating its wings, a few petals falling, a dew glint, ripples by a paper boat, a small lamp flickering, a leaf shifting.
- **Do not use a GIF for:** a whole illustration or a chapter background, a sticker with a large white or watercolor ground, any transition that must sync to an exact frame, or a frame that holds essential text or a call to action.
- Prefer 0–2 per chapter, and not more than 3. About 160 × 110 pixels, a transparent ground, 2–4 seconds, a light file (typically 20–100 KB). One loop is allowed when it has a clear end time.
- The line color comes from this story's `palette.ink`. Decoration uses the matching `sage`, `rose`, `orange`, and so on. Stay away from large gradients, watercolor, photos, and hard rectangular frames.

## Making a new GIF

Finish the storyboard, the main SVG objects, and the continuous path before you decide which local detail deserves a GIF. The frames should be the same hand-drawn shapes as the scene. Draw keyframes by hand, paint frames with Pillow, or generate frames and then correct them one by one. **Do not generate a GIF just to fill a count.**

The repo has an optional Pillow tool for small transparent line-drawn animations:

```bash
# $SKILL = the absolute path of the directory that holds this skill's SKILL.md
# If Pillow is missing: with the user's consent, python3 -m venv .venv && .venv/bin/pip install pillow, then run with .venv/bin/python
OUT=stories/<slug>
python3 "$SKILL/scripts/make_decor_gif.py" --kind sparkles --palette sea --output "$OUT/assets/sparkles.gif"
python3 "$SKILL/scripts/make_decor_gif.py" --kind petals   --palette sea --output "$OUT/assets/petals.gif"
python3 "$SKILL/scripts/make_decor_gif.py" --kind ripples  --palette sea --output "$OUT/assets/ripples.gif"
python3 "$SKILL/scripts/make_decor_gif.py" --kind flutter  --palette sea --output "$OUT/assets/butterfly.gif"
```

It also takes `--frames`, `--frame-ms`, `--width`, `--height`, `--playback once|loop`, and `--palette` (a palette id or its English name, matching `paletteName` in `story.json`; omitted means the spring palette). This is a basic shape generator. It does not understand the theme. A unique character or object needs frames designed by the agent. The GIF uses the chosen palette and a transparent channel. Do not slice a screenshot of the whole scene into a GIF.

## A story.json example

Declare it in that chapter's `gifDecorations` list:

```json
{
  "id": "flower-petals",
  "src": "assets/petals.gif",
  "attachTo": "blossom",
  "offset": [-55, -140],
  "width": 180,
  "height": 125,
  "trigger": {"hit": "blossom"},
  "offsetSeconds": 0,
  "playback": "once",
  "z": "front",
  "fadeInSeconds": 0.12,
  "fadeOutSeconds": 0.24
}
```

- `attachTo`: bind an SVG object's anchor that is already drawn. The position is `anchor` + `offset`. When the object moves, the accent moves with it.
- `x, y`: an absolute design coordinate is also allowed. It cannot be combined with `attachTo`. The generator does not infer an anchor from the GIF pixels.
- `trigger`: an absolute second (such as `12.6`), or `{ "hit": "blossom" }`. The hit form uses the time the main line **actually reaches that object's anchor**, not the earlier fade of `leadSeconds`.
- `offsetSeconds`: a nudge against the path-hit time. It may be negative. The compiler rejects an accent that falls outside the story's duration.
- `playback:once`: the GIF must **not** have a loop extension. The compiler reads the frame durations and, by default, plays one natural cycle and then leaves. `activeSeconds` can set the visible window.
- `playback:loop`: the GIF must have an **infinite loop extension**, and you must set `activeSeconds`, so it does not sit on screen forever.
- `z:front|back`: whether the accent is in front of the line or behind it.
- `fadeInSeconds`, `fadeOutSeconds`: an SMIL opacity fade on the SVG `<g>`. That timeline is separate from the GIF's own frames.
- `src`: a local relative `.gif` under the directory of `story.json`. Not a remote URL, not an absolute path, and not a `../` escape. A full export copies the GIF as an editable asset. The HTML and SVG also inline it.

## How the generator stays in sync

The compiler computes `lineArrival` from the path's arc length, then each GIF's `begin`. **It does not fake a GIF trigger with CSS opacity.**

### The browser `index.html`

- The HTML inlines the GIF bytes. There is no remote request. A double click runs it offline.
- The GIF `<image>` starts without `href`. When the animation reaches the cue, browser JS builds a new Blob URL from those bytes and attaches it to the SVG `<image>`, so a new decoder starts. It does not reveal a GIF that has already finished playing.
- When the window ends, `href` is removed and the Blob URL is released.
- Replay, a timeline jump, and resume after pause create a new instance and **play from frame one**. A native GIF cannot be seeked to an exact frame with SVG `setCurrentTime`. Do not promise that a pause holds the GIF's internal frame, and do not promise millisecond sync across browsers.
- The line, the canvas growth, and the scene's SMIL timeline are not affected by reloading the GIF. The GIF is a decoration. A few frames early or late do not break the story.

### `story.svg`

- `story.svg` uses `<image href="data:image/gif;base64,...">` and loads the GIF up front. SMIL only controls when it is shown and when it disappears. **It does not guarantee that decoding starts on frame one at the visible instant.**
- The vector line and the important beats stay in the SVG. Hide the GIF and the story should still be complete.

## Visual and technical QA

1. Hide the GIF for a moment and check that the story is still complete. If it is not readable, essential content was handed to the GIF by mistake.
2. Check the transparent ground, the palette, and the edges. There should be no obvious rectangular patch.
3. Run `validate_story.py --input stories/<slug>/story.json`. It checks the real GIF format, frame count, the transparency flag, the loop, the size, path safety, the anchor, and whether the trigger is in range.
4. After `compile_story.py`, read `gifDecorations` in `cues.json` and confirm the hit time matches the path point.
5. Optional browser check: `python3 "$SKILL/tests/browser_gif_smoke.py" stories/<slug>/dist/index.html stories/<slug>/dist/gif-preview.png` (needs Playwright; otherwise follow step 6 of `SKILL.md` and drag the timeline in the agent's browser). Check: not mounted before the trigger, a Blob after the trigger, unloaded at the end, a new decoder on seek.
6. Confirm the story is complete with the GIF removed. Say what you verified in the browser, and do not claim a check you did not run.
