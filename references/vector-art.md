# Vector art: a pure SVG body, a transparent GIF only for detail

## Style

The paper feeling comes from the ground color and from tight against open, not from a noise texture. Contours share one line color. Flat color uses only a few role colors. Local curves are slightly irregular, and line caps are round. Drawings occupy a small part of the canvas. Type has room to breathe.

The palette is not locked to the spring paper. Each set in `scripts/palettes.py` gives a paper color and 6 role colors. The spring originals are `ink #375763`, `sage #98B99F`, `orange #D68E5C`, `rose #F0C5B6`, `sky #E5EDEA`, `light #E5ECE2`, `paper #FCFAF4`, and they are used only when the user picks `spring`. Wood, petals, sails, and other material colors on built-in objects follow the current palette. The role names stay. `sage` is still the second fill. `orange` is still the accent.

## Making an object

Start from the 24 drawings in `scripts/motifs.py`. Each is drawn in a 200 × 200 local box. The default anchor is `[100,180]`. The visible body must actually touch that point. An invisible empty anchor does not count.

For a new object (a fox, a violin, a train, a coffee machine), add this to `story.json`:

```json
{
  "customMotifs": {
    "paper-letter": {
      "anchorLocal": [100, 180],
      "svg": "<path d=\"M35 85L100 180 165 85 165 155Q100 190 35 155Z\" fill=\"{{light}}\" stroke=\"{{ink}}\" stroke-width=\"3\"/>"
    }
  }
}
```

The chapter object:

```json
{"id":"letter","motif":"paper-letter","x":310,"y":990,"scale":1,"reveal":"touch","leadSeconds":0.15}
```

The waypoint:

```json
{"hit":"letter"}
```

The contact point on the canvas becomes `(410,1170)` on its own. Do not measure an approximate point by hand.

A large object is hard to edit inside a JSON string. Put it in an `.svg` fragment in the story directory and reference `"svgFile": "motifs/sewing-machine.svg"` (the path is relative to `story.json` and must not escape the story directory). `templates/motifs/` has 10 fragments you can copy and edit (a person, a shopfront, a bus, a cat, a ticket, a potted plant, a lamp, a phone, a mug, an alarm clock). Drawing and motion recipes are in `references/motif-cookbook.md`.

Custom SVG may use `<g>`, `<path>`, `<circle>`, `<ellipse>`, `<rect>`, `<line>`, `<polyline>`, `<polygon>`, `<text>`, `<tspan>`, and a few SMIL elements. The outer `<g>` strokes with `palette.ink` by default. `<text>` must set `stroke="none"` and an explicit `font-family`, or the glyphs get a thick stroke. Text must not contain `&`. `<image>`, `<script>`, `<foreignObject>`, external links, and CSS `url(...)` are forbidden. The compiler replaces `{{ink}}`, `{{sage}}`, `{{orange}}`, `{{rose}}`, `{{sky}}`, `{{light}}`, `{{paper}}` with the chosen palette, and `{{cue}}` with the moment the path touches that drawing (`{{cue+0.25}}` and `{{cue-0.3}}` are offsets, for staggered motion). Stagger is under "Parts of one object arrive apart" below.

## Notes and small decorations: use the built-in kits

Do not draw these yourself. Set `motif` and a few parameters. Color follows the palette. They are not on the `route`. By default they appear as the line passes (`reveal` omitted means `near`).

| motif | Use | Parameters |
|---|---|---|
| `note` | A small note: one short line, a dashed leader, an arrow | `text` (required), `arrow`: `left` / `right` / `up` / `down` / `none`, `size` (default 18), `mono` (default true), `color` (default `sage`) |
| `tag` | A hang tag, a price tag, a name tape | `text` (required), `tilt` (degrees), `color` |
| `tufts` | Three clumps of grass / small shoots | `count`, `color` |
| `sparkles` | A string of stars that twinkle on their own | `count`, `color` |
| `confetti` | Scraps of paper, cloth, or petals | `count` |
| `steam` | Steam off a cup or a pot, rising on its own | `count` |
| `shadow` | A ground shadow | `width` |
| `speedlines` | Sound lines, speed lines | `count`, `color` |

```json
{"id":"note-1983","motif":"note","text":"1983 · Butterfly brand · dowry","arrow":"right","x":74,"y":800},
{"id":"fabric-scraps","motif":"confetti","count":6,"x":170,"y":1110,"scale":0.6,"z":"back"},
{"id":"mug-steam","motif":"steam","x":595,"y":1300,"scale":0.5,"z":"back"}
```

A note carries a fact: a year, a place, a number, a quoted line, a sound. Do not write "warmth" or "memory". Decorations use `scale` 0.4–0.8 and sit 40–120 design units off either side of the line. The full writing is in `examples/golden/story.json`.

When a kit is not enough (a handwritten slip, a stamp), write `customMotifs` anyway. `<text>` still needs `stroke="none"` and `font-family`. A ground shadow can also sit in the bottom layer of the hero: `<ellipse cx="100" cy="182" rx="46" ry="7" fill="{{light}}" stroke="none"/>`.

## Entrance and ambient motion

Every object may set `enter` (the direction it appears) and `ambient` (a small loop after it has appeared). Values and durations are in `references/timing-and-growth.md`, under "Four layers the compiler adds". The rule:

- The hero's named action lives in its own fragment. `enter` only says how it comes in. If the fragment already pops, the hero uses `"enter":"fade"`.
- Give 1–2 side objects or decorations `ambient` in each chapter: a clock `sway`, a phone `bob`, a lamp `flicker`, a pinwheel `spin`. Do not put `ambient` on the hero. Its action has to stop.
- `sparkles` and `steam` loop on their own and count toward the chapter's ambient total.

## Four named actions

The whole scroll uses only these four. Neighboring heroes each take a different one. The last chapter is `still`. When the palette motion is `punchy`, a pop is 0.7 seconds. When it is `calm`, a pop is 1.2 seconds. The overshoot stops at 1.08, then returns to 1.

- `draw`: one path animates `stroke-dashoffset` from its full length to 0. The root is there first. The tip arrives later. The main line stays constant speed. Do not put a spline on the main line.
- `pop`: `animateTransform`, `type="scale"`, `values="0.2;1.08;1"`, `keyTimes="0;0.72;1"`, `calcMode="spline"`, `keySplines="0.45 0 0.2 1; 0.25 0 0.35 1"`, `fill="freeze"`. The first span eases up to 1.08. The second settles back to 1.
- `sway`: `rotate` around the anchor, `values="-4;3;-1;0"`, `keyTimes="0;0.34;0.67;1"`, `calcMode="spline"`, `keySplines="0.4 0 0.2 1; 0.3 0 0.3 1; 0.2 0 0.25 1"`. It plays once and stops. Do not loop it forever.
- `still`: opacity fades in. No move, no scale, no rotate. The arrival of the line is the motion of this beat.

`pop` and `sway` both need `restart="never"`. A jump from 0 to 1 in one frame is not a pop. The ease-in lives in the first span, on the order of 80 milliseconds of startup, not as an extra held still.

Built-in objects already carry their own action. See `MOTIF_MOTION`. To change it, write `customMotifs` and set `"motion"` on the object. The sprout's second leaf is 0.4 seconds after the stem. The flower and the boat use the splines above for scale and sway.

## The line has to land

These rules cover how a custom object meets the line, how it grows, and how it stacks. Do not turn it into an even instrument, and do not add shading on four sides.

- **The line stops on the real stroke.** The anchor sits on a visible contour, a root, or a corner. A seam, a tick, a vein, or a hand stops on another stroke, a dot, or the outer contour. A decorative line does not die in the middle of a color block.
- **Contact is a touch or a tangent.** A vine stops on the boat's waterline. The line grows out of the corner of an envelope. The next stretch leaves from the same anchor. The path does not cut through a hull, a roof, or type. The compiler keeps the coordinate error at 0. Anchor debug is how you check that the stroke meets it too.
- **Growth is one path.** A stem, a river, a rail, or a line of ties is one path. `stroke-dasharray` and the initial `stroke-dashoffset` both equal that path's length, then animate to 0. Do not fake growth with several overlapping strokes. The seam shows up while it moves.
- **One chapter has one "happening now".** The orange traveling dot is the pen tip of the timeline. It is the only thing in the scroll that says where the line head is. The hero's fill uses that chapter's `emphasis`. Side objects recede into `light` / `sky`. Do not add a moving highlight on a side object. An object may keep one still orange dot. Do not add a second dot running along a path.
- **Far is underneath, near is on top.** Compile order is `z:"back"`, then the main line, then the default `front`. Hills, clouds, and the river surface use `"z":"back"`, so the line walks in front of them. A boat, a person, and a letter stay at the default `front` and cover the end of the line. Inside one layer, later items in `objects` cover earlier ones. The stacking order is fixed for the whole play. Do not plan a layer change in the middle.

## Parts of one object arrive apart

A root, a hull, or a lamp base uses `begin="{{cue}}"`. A leaf, a sail, or a beam is 0.15–0.4 seconds later (`{{cue+0.25}}` and the like). Every span is `fill="freeze"` and stops on its end state. Do not gap them by more than 0.6 seconds, or the beat falls apart. The load-bearing part comes first. The part that grows out of it comes later.

```xml
<animateTransform attributeName="transform" type="scale"
  values="0.2;1.08;1" keyTimes="0;0.72;1"
  calcMode="spline" keySplines="0.45 0 0.2 1; 0.25 0 0.35 1"
  begin="{{cue+0.25}}" dur="1.2s" fill="freeze" restart="never"/>
```

`calcMode` and `keySplines` sit on `<animate>` / `<animateTransform>`. They do not depend on a `<style>` block. The browser page uses them directly.

## Local motion before swapping the whole picture

A flower: the petals are a `<g>` around the center and scale once. The root stays still. A seed: the stem stroke uses `stroke-dashoffset`, and the leaves unfold as a group. A paper boat: the hull rotates a few degrees, and the ripples are a `path`. The important motion is SMIL. If petals, a glint, or a wing truly need frames, add a **small transparent GIF accent**. It must not replace the vector geometry of the flower, the boat, or the person. See `gif-decoration.md`.

A custom drawing needs layers. It does not get "fine" by piling messy lines. The floor:

- **Hero:** at least 8 shapes and 3 fills (the main color, a lighter second color, a small accent), plus one detail line (a fold, wood grain, a key, a tick) and a ground shadow or a base. A person needs a face (eyes, a mouth, or a blush) and something in the hand.
- **Supporting object:** at least 4 shapes and 2 fills.
- **Decoration:** 1–3 shapes is enough, but they appear as a group (three tufts, a string of stars, two or three scraps).

Three stroke weights, the same across the scroll: outer contour 3–3.5, structure lines 2–2.5, detail lines 1.2–1.6. Do not make every line the same weight, and do not use a stroke of 5 or more (the main line is the exception). Match the stroke weight of `examples/spring/dist/story.svg`.
