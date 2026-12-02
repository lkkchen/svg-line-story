# Platform fit and the quality bar

## In the browser

Current Chrome, Edge, or Safari. Prefer the latest Chromium. `index.html` is one HTML file with inline SVG, SMIL, style, and script (GIF bytes are inlined when there are any). It opens offline with a double click. Browser JS pauses, replays, seeks, debugs anchors, and follows the scroll. The path, the objects, and the growth are all SVG + SMIL. The bottom bar collapses to a thin strip about 2.4 seconds after the pointer leaves, and opens again on hover, so it does not cover the picture. If `story.json` has `sound`, the browser page plays it on the timeline. It starts muted. Sound comes on after a click on the bar. Before a screenshot, still hide `.dock-slot`, `.dock`, `.dock-peek`, and `.topbar`.

Minimum QA:

```bash
# $SKILL = the absolute path of the directory that holds this skill's SKILL.md
OUT=stories/<slug>
python3 "$SKILL/scripts/validate_story.py" --strict --input "$OUT/story.json"
python3 "$SKILL/scripts/compile_story.py" --input "$OUT/story.json" --output "$OUT/dist"
python3 -m unittest discover -s "$SKILL/tests" -p 'test_*.py'
# optional, needs playwright + Chromium; without them use the agent's browser (see "Without Playwright")
python3 "$SKILL/tests/browser_smoke.py" "$OUT/dist/index.html" "$OUT/dist/preview.png"
# if you added a transparent GIF:
python3 "$SKILL/tests/browser_gif_smoke.py" "$OUT/dist/index.html" "$OUT/dist/gif-preview.png"
```

`browser_smoke.py` checks page height and sideways scroll at 0s / 6s / 12s / 18s / 26s / the end, on a 440px phone and on a desktop viewport. `browser_gif_smoke.py` checks that a GIF is not loaded before its cue, shows after the cue, unloads at the end, and that a seek or a replay creates a new decoder.

Compare a 440px phone width with a 1280px desktop width. At 0s, at each chapter entrance, at each hit, and at the end, check the visible height, the stroke, where the interactive shapes sit, and whether type is covered. A unit test does not replace an aesthetic flaw.

## Without Playwright: use the agent's browser

Some built-in browsers refuse `file://`. Then start a static server at the workspace root:

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

Open `http://127.0.0.1:8765/stories/<slug>/dist/index.html`. If the browser can open a local file directly, that is fine too.

1. Keep the viewport near 440px wide, about 1400px tall, zoom 1. Do not turn on a device mode that scales the picture again, or the screenshots shift. The screenshot must include the picture itself. If a tool can only capture a very narrow panel, switch to one that can write the full viewport bitmap. A long page is captured in scrolls. Do not screenshot the whole scroll in one very tall viewport.
2. The page is playing by default, and follow is on. The exception is "reduce motion": time sits at the end, and `#btn-play` reads "▶ Play from start". Do not click it just to pause. In every other case, hide the controls, pause, and turn follow off before the screenshot. When `#btn-play` reads "Ⅱ Pause", a click pauses. When `#btn-follow` reads "◉ Follow", a click turns follow off ("◎ Free scroll"). Both are toggles. Do not click one that is already in the state you want.

   ```js
   document.querySelectorAll('.dock-slot,.dock,.dock-peek,.topbar').forEach(el => { el.style.display = 'none'; });
   ```

3. Take a shot at 0 seconds, at each chapter entrance, at each hit (see `cues.json`), and at the end. Drag the timeline:

   ```js
   (t => { const s = document.getElementById('seek');
     s.value = t; s.dispatchEvent(new Event('input')); })(12)
   ```

4. Read `document.documentElement.scrollWidth <= window.innerWidth` and confirm there is no sideways scroll. Read `document.getElementById('stage').getBoundingClientRect().height` and confirm the height grows with time.
5. Click "⊹ Anchors" (`#btn-debug`) and take one more shot. The red cross must sit on the real contact point of the drawing. A mathematical error of 0 does not mean the contour is aligned.
6. Stop the static server when the check is done.

Read the pictures one by one: (a) the stroke is consistent, (b) the line's route is natural and lands on a visible stroke, and it does not cut through a shape or through type, (c) the contact point is visible and accurate, (d) type is not crushed by the line, (e) objects stay inside the frame, (f) the ending is fully on screen at the end, (g) there is no sideways scroll, (h) a growing stem, river, or rail is one line, (i) each chapter shows a hero, 3 or more supporting objects, 2 or more decoration groups, and at least 1 small note, (j) no screen is only the line and one or two small objects, (k) two shots one second before and after a hit show the object entering, not popping out of nothing.

When (i) or (j) fails, add content before you deliver: put an unused detail from the material list into the empty stretch, or add a ground shadow, a fitting, and a small note to the hero. Do not fill space by scaling what is already there or by stretching the line. If something collides, move the `objects` layout first, then the `route` waypoints. Do not hide a spatial miss by editing cue seconds. If neither Playwright nor a browser is available, at least run `validate_story.py --strict` and the unit tests, report which parts you have not seen, and do not invent a screenshot.

## Aesthetic score (required after you look at the screenshots)

Against the ending shot and two hit shots, score five items 1–5 and put them in the delivery reply. **If any item is under 3, go back to step 2 and revise.** Do not deliver it as it is.

| Item | 5 | 2 |
|---|---|---|
| **Focus** | Each screen names the hero at a glance: largest, heaviest color, the line lands on it | Several objects are the same size and color. You cannot tell who this chapter is about |
| **Density** | A tight cluster of detail around the hero, and a stretch between clusters that is only the line and a decoration | Objects are scattered evenly, or the screen is only the line |
| **Color** | The hero holds this chapter's `emphasis`. Side objects recede. Orange is only the pen tip and one or two points | Every object is full color, or everything is line with no flat fill |
| **Motion** | The hero has a named action, side objects enter with a direction, and 1–2 ambient motions breathe | Everything only fades in, then the chapter is still |
| **Information** | Notes and supporting objects carry a year, a place, a number, or a specific object | Only a title and abstract objects (a cloud, a star, a heart) |

The score has to be honest. Something you cannot see in the screenshot does not count. Write the scores and what changed, for example: "focus 4 / density 3 / color 4 / motion 4 / information 5; the lower right of chapter two was empty, so a button jar and a note were added".

## Acceptance list

- The path and the object's visual anchor meet on one real stroke. The hand-drawn line stops on that stroke and leaves from it. It does not cut through an object or through type.
- A growing stem, river, or rail is one `stroke-dashoffset` path. `pop` / `sway` ease in and then stop. Later parts of the same object are 0.15–0.4 seconds apart.
- Distance is `z:"back"`. The main line is above it. An object that should cover the line stays on the default `front`.
- Timeline cues match the route's arc length. Motion plays only for its designed duration. Pause and replay work.
- There is no path break between scenes. A transition is not a full-screen still dropped in.
- `validate_story.py --strict` passes. Anything kept is in `story.waive` with a reason.
- Each chapter has at least 1 hero, 3 supporting objects, 2 decoration groups, 1 small note, and 1–2 ambient motions. Any 1000 design units of height hold at least 5 objects. The hero meets the shape and fill floor in `references/vector-art.md`.
- All five aesthetic scores are 3 or higher.
- An object's `id` matches what is drawn. `cloud` / `star` / `bird` are not standing in for something on the material list.
- Every hero and every key composition is a real SVG primitive, in one style. An optional GIF is small, transparent, and short. With GIFs off, the story is still complete. No full-page image and no network dependency.
- When a GIF is used, check the local file format, the loop flag, the start and end cues, and that the browser builds a new Blob decoder. The story must still read with the GIF removed.
- The animation grows to the final canvas height. Phone and desktop have no sideways scroll.
- The opening and ending margins and the copy are right. If a special face is used, it falls back to a system font.
- When the user asks for only a theme, the agent finishes the story structure and the style. It does not stop because a parameter is missing.
