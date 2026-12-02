# Path, time, and a page that grows in steps

## One path, time split by chapter

Each chapter's `route` is a list of waypoints. A point is `[x,y]` or `{"hit":"object-id"}`. The second form computes the coordinate from the object's `x` / `y` / `scale` / `anchorLocal`, so the line touches the object exactly. It does not "more or less pass through".

The last waypoint of a chapter and the first waypoint of the next must be the same coordinate. The builder joins every waypoint into one global list, then uses Catmull-Rom → cubic Bézier (`M`+`C`) so the tangent stays continuous. Chapter boundaries become separate paths so each can have its own duration, and they share the joining tangent.

## Entrance time is not a guess written in advance

Each Bézier is sampled in 48 steps. The lengths add up to the chapter length `L`. The target object is one exact waypoint. Its distance along the line is `s`. The line head arrives at:

`t_arrive = chapter.start + chapter.duration × (s / L)`

When the object becomes visible depends on `reveal`:

| `reveal` | When it appears | Where to use it |
|---|---|---|
| omitted / `"near"` (default) | The moment the line head is nearest the object's center, 0.25 seconds early; `nearOffset` can add or subtract | Supporting objects, decorations, notes: they appear as the line passes |
| `"touch"` | `t_arrive - leadSeconds` (`leadSeconds` 0–0.4) | An object that is a `hit` on the route: it moves when the line touches it |
| a number | An absolute second | The few objects that must be timed by hand |

`near` samples the chapter path in 120 steps and finds where the line head is closest to the object center (`x, y` plus the scaled `[100,100]`). A side object that is not on the route still comes out one after another as the line passes. They do not all light up at the start of the chapter.

The program writes arrival time, reveal time, and the anchor coordinate into `cues.json`. Because the waypoint is replaced by the object's contact point, the geometric error is 0 in theory. If the drawn shape does not actually touch `anchorLocal`, there is still a **visual** miss. That is what anchor debug is for.

If the line needs to hold 1–2 seconds at a key point, split the chapter or add an explicit wait. Do not hide it by only editing an element's `begin`.

The main-line stroke stays constant speed: `stroke-dashoffset` runs from the path length to 0, over that chapter's `duration`. Ease-in is only for an object's `pop` and `sway`, not for this story line. Stagger, `calcMode="spline"`, and `keySplines` are written in `references/vector-art.md`.

## Four layers the compiler adds

A fade-in alone makes the picture stiff. Besides the reveal time, the compiler adds four things. Most of them do not need to be written by hand:

1. **Entrance `enter`:** a direction as the object appears. `fade`, `rise` (up 18), `drop` (falls from above, a small overshoot), `slide-left` / `slide-right`, `pop` (scales from the anchor, overshoot 1.07), `unfold` (opens vertically around the anchor), `none`. If omitted, the default follows the type: `z:"back"` fades, `note` / `tag` slide, `sparkles` / `steam` / `shadow` fade, `tufts` unfold, a built-in object that already pops fades, and the rest rise. Duration follows the palette motion: `calm` 0.85 seconds, `punchy` 0.55 seconds. If the hero fragment already pops, set `enter` to `fade` so two scales do not stack.
2. **Ambient `ambient`:** after the entrance, a small infinite loop. `twinkle`, `bob`, `breathe`, `sway` (around the bottom edge), `drift`, `spin`, `flicker`. It can be `{"kind":"bob","amp":6,"period":3.2}`. One or two per chapter is enough. The check ceiling is 4.
3. **Touch ripple:** when each route `hit` arrives, a thin orange ring spreads from the contact point and disappears. `story.touchRipple:false` turns it off.
4. **Pen-tip glow:** a soft orange halo breathes outside the traveling dot, so the eye can follow the line.

All four are `animate` / `animateTransform`, so they run in the browser page. Scale and rotate always use three `<g>` layers: translate to the pivot, animate, translate back. The initial state is on the element's own `transform` / `opacity`. Before SMIL starts, it is already hidden or offset. It does not flash the end state first.

## Reduced motion on the browser page

The controls in `index.html` read `prefers-reduced-motion: reduce`. When it matches, the story SVG and the grow SVG jump to the end and pause: the line is drawn, objects sit in their end state, the page is at full height, and follow is off. The play button reads "▶ Play from start". A click is what starts playback from 0. The stroke itself is not removed.

## Optional GIF triggers and the timeline

Each `gifDecorations` item can bind `trigger:{"hit":"object-id"}` to the `lineArrival` when the path **actually** reaches that SVG object's contact point, not to the earlier `revealAt` of the main object. A GIF's visible length defaults to the sum of its frame durations. A looping GIF must set `activeSeconds`. A GIF never changes the main-line arc length, the main-line points, or the grow plan. The browser page uses a little JS to **create** a GIF decoder at the cue. See `gif-decoration.md`.

## Why the page can "grow on its own"

The story SVG has a full `viewBox="0 0 750 4050"` and sits in a flow container of height 0. It is always drawn in fixed coordinates. The picture is revealed as the bottom of the container moves down.

The helper grow SVG is an empty `<svg width="120%" viewBox="0 0 750 180">` with SMIL:

```xml
<animate attributeName="width" values="120%;245%" begin="0.1s" dur="2.3s" fill="freeze"/>
```

If the base SVG height is `450` design units and the helper `viewBox` height is `180`, the displayed height is about:

`visibleHeight = 450 + widthPercent/100 × 180`

At `widthPercent = 2000%` that reaches exactly `4050`. The compiler does not hard-code `2000%`. It computes the `grow` segments from the design height, the empty SVG height, the line head's Y, the lead margin, and the segment times, and the last segment reveals the whole canvas.

`<animate attributeName="width">` triggers layout from the SVG's intrinsic aspect ratio, and environments can differ. Treat it as a technique already used in the browser page.

The browser `index.html` has a small control script. The stroke, the object motion, and the growth are all SMIL.

---

## Three extra techniques for a hand-built long image

The compiler (`compile_story.py`) reveals objects with the entrance and ambient motion above. That is enough when heroes appear one by one.
For a **hand-built long image** (reusing existing frames, releasing a whole block on a second), the three techniques below fit better. They come from a measured sample of a vertical image of about 4 minutes, dated 2026-10-13.

The compiler's story SVG does not allow `<foreignObject>`. The first technique is only for a page you assemble by hand.

### 1. A whole block "arrives at once", with no slide

To make a block appear at second T (not slide in): stack three `<g>` layers, park it offscreen first, then add the opposite translation with `additive="sum"` at that second.

```html
<g transform="translate(0 Y)">            <!-- 1. place the top of this stretch -->
  <g>
    <animateTransform attributeName="transform" type="translate"
      values="2000 0" additive="sum" fill="freeze" begin="T" restart="never"/>  <!-- 2. add the offset at T -->
    <g transform="translate(-2000 0)">    <!-- 3. parked 2000 to the right -->
      <!-- the block that should appear -->
    </g>
  </g>
</g>
```

- **One value in `values`, and no `dur`** means it arrives the instant `begin` hits. There is no in-between.
- `fill="freeze"` holds the last frame. `restart="never"` fires once.
- A fade-in is a second `animate` on opacity, `values="0;1"`, with `begin` on the same second.
- Do not restart a chapter from 0: the parent is `translate(0 chapter-start)`, the child writes a relative Y, and the absolute position is the sum of the translations.

### 2. A curve between scenes: a stroke, not a mask

```html
<g transform="translate(X Y)" stroke-dasharray="L" stroke-dashoffset="L">
  <animate attributeName="stroke-dashoffset" to="0"
    dur="D" begin="T" fill="freeze" restart="never"/>
  <path fill="none" stroke="#015eb7" stroke-miterlimit="10" d="..."/>
</g>
```

- `L` is the real length of the path. The dash, the gap, and the initial offset are all `L`, so nothing is visible at the start.
- Animating the offset to `0` draws the line from the start to the end.
- **One line per chapter:** `begin` lines up with the first block of that chapter, and `dur` covers the chapter's main length.
- Don't use a mask for this; a stroke animation is steadier.

### 3. When a GIF starts playing

SMIL only **moves the picture onto** the board. A GIF **starts when it enters the browser viewport, from frame 0**.

So even if the SMIL timeline has already passed that point, the GIF still plays from the start when it scrolls into view. Parking it offscreen, above, is how you line up that first moment of being visible. It is also why a pause or a seek only promises a restart. **There is no frame-level GIF seek.**

To swap two pictures on the same coordinates (the old one leaves, the new one takes over): the old one uses `opacity` `values="1;0" dur="0.001"` at second T, and the new one enters 2 seconds early. The overlap hides the seam.
