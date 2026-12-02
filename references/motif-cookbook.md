# Object cookbook: edit a template, do not start from a blank page

A weak object is usually one contour and one color. This note gives a fixed stack of layers, 10 templates you can edit, and a set of small SMIL parts. Edit a template first. Draw from the layer stack only when the template does not have the thing you need.

## 1. How to write it: one `.svg` fragment per object

Do not escape a custom object inside a JSON string. Each object is its own fragment, in `stories/<slug>/motifs/`:

```json
"customMotifs": {
  "sewing-machine": {"svgFile": "motifs/sewing-machine.svg", "anchorLocal": [50, 138]}
}
```

- The fragment contains `<path>`, `<g>`, `<circle>`, and similar elements. It does not wrap them in `<svg>`, and it does not use `<!-- comments -->` (the compiler rejects those).
- Color is always `{{ink}}`, `{{sage}}`, `{{orange}}`, `{{rose}}`, `{{sky}}`, `{{light}}`, `{{paper}}`. Time is `{{cue}}`, `{{cue+0.4}}`.
- The compiler reads the file. `dist/story.json` holds the inlined result.
- Templates live in `$SKILL/templates/motifs/`. Copy one, then change it for this story: `cp "$SKILL/templates/motifs/cat.svg" stories/<slug>/motifs/cat.svg`.

## 2. Five layers, bottom to top

Every hero and every supporting object is written in this order. Skip a layer and the picture goes flat.

| Layer | What | Stroke | Example |
|---|---|---|---|
| 1 Shadow | A flat ellipse at the bottom, `fill="{{light}}" stroke="none"` | none | `<ellipse cx="100" cy="186" rx="60" ry="7" .../>` |
| 2 Main shape | The body contour, filled with this chapter's lead color or a role color | 3–3.5 | a machine body, a coat, a bus, a cat |
| 3 Second color | A part in a different color: a lid, a collar, a window, a belly | 2.4–3 | at least 2 blocks, from 2 other role colors |
| 4 Structure lines | Unfilled lines: a seam, wood grain, a divider, a fold, a tick | 1.2–2 | `fill="none"`, optional `opacity=".5"` or `stroke-dasharray` |
| 5 Signature | One detail that says which object this is: type, a mark, a small orange dot, a highlight | 1–1.6 | the word Butterfly, "No. 11", a class name tape |

Three more rules:

- **A hero should feel like a person or like a year.** People and animals get a face (eyes, a blush, a mouth). An object carries at least one word or number (a brand, a price, a class, a route, a year), in `<text>` with `stroke="none"` and `font-family`.
- **Color uses palette role names only.** The hero fills with that chapter's `emphasis`. Side objects use `rose` / `sky` / `light` / `paper`, with at most a small piece of `orange`.
- **The hero is at least a third of the screen width.** Hero `scale` 1.3–1.6, support 0.5–0.9, decoration 0.4–0.6. Three sizes are what makes a lead.

## 3. The templates

| File | What it draws | Motion it already has | What to change to make it something else |
|---|---|---|---|
| `person.svg` | A half-figure holding an envelope | Blinks every 4 seconds | Change the hair path for an older person or a child; change what the hand holds |
| `cat.svg` | A sitting cat | A blink, a slow tail | Change the ears and the marks for a dog or a rabbit |
| `shopfront.svg` | A small shop with an awning and a sign ("Soy milk") | none | Change the sign and the door color for a bookshop, a photo studio, a post office |
| `bus.svg` | A bus, route sign "No. 11" | The wheels turn one and a half times, then stop | Lengthen it into a train car; change the sign |
| `ticket.svg` | A ticket: train, seat "K21 · 08-12", fare, an "IN" stamp, "BJ → SH" | none | Change the words for a cinema ticket, an admission ticket, a registration slip |
| `potted-plant.svg` | A pot. The stem grows along a line. Two leaves pop apart | `draw` + a staggered `pop` | Change the leaf for a succulent, a garlic shoot, a bean sprout |
| `lamp.svg` | A desk lamp. The light breathes | The light `flicker`s | Change the shade for an oil lamp or a street lamp |
| `phone.svg` | A video call, an older face on the screen | none | Change the screen: a chat bubble, a map, a photo |
| `mug.svg` | An enamel mug reading "Serve" | none (pair it with a `steam` decoration) | Change the word and the stripe color |
| `alarm-clock.svg` | A twin-bell clock at 6:30 | none (you can add `ambient: sway`) | Change the time and the bell color |

`examples/golden/story.json` also has a sewing machine, a pedal, a school uniform, a button jar, a cookie tin, scissors, a soft ruler, a spool, and a hand threading a needle. Those can be edited too.

## 4. Small SMIL parts

Motion inside an object lives in the fragment. `begin` uses a placeholder such as `{{cue}}`. **The initial state is on the element's `transform` or `opacity`.** The animation only walks from that state to the end state. Otherwise the object shows its end state before the animation starts.

**Scale or rotate around a point:** the outer group moves to the pivot, the middle group animates, the inner group moves back.

```xml
<g transform="translate(100 120)"><g transform="scale(0)">
  <animateTransform attributeName="transform" type="scale" values="0;1.08;1" keyTimes="0;0.72;1"
    calcMode="spline" keySplines="0.45 0 0.2 1; 0.25 0 0.35 1"
    begin="{{cue+0.4}}" dur="0.9s" fill="freeze" restart="never"/>
  <g transform="translate(-100 -120)"> …a leaf or a part… </g>
</g></g>
```

**A blink** (it continues, and it counts as one ambient motion):

```xml
<g transform="translate(100 88)"><g>
  <animateTransform attributeName="transform" type="scale" values="1 1;1 1;1 0.1;1 1"
    keyTimes="0;0.92;0.96;1" dur="4s" begin="{{cue+1}}" repeatCount="indefinite"/>
  <g transform="translate(-100 -88)"> …two eyes… </g>
</g></g>
```

**A wheel that turns a few times and stops** (the rotate values include the center):

```xml
<animateTransform attributeName="transform" type="rotate" values="0 50 160;540 50 160" keyTimes="0;1"
  calcMode="spline" keySplines="0.2 0.6 0.35 1" dur="2s" begin="{{cue}}" fill="freeze" restart="never"/>
```

**A needle, a pedal, or a clock hammer that flicks a few times:** `values="0 0;0 5;0 0" dur="0.24s" repeatCount="5"`. Do not write `indefinite`.

**Marks that appear one by one** (stitches, footprints, typing): each mark is a `<g>` with initial `opacity="0"`, containing `<set attributeName="opacity" to="1" begin="{{cue+0.2}}"/>`. Later marks add 0.2–0.3 seconds each.

**Growing along a line** (a stem, a wire, a river): one path. `stroke-dasharray` and the initial `stroke-dashoffset` both equal the path length, then animate to 0.

**A lamp or a candle that breathes:** `<animate attributeName="opacity" values="1;.55;.9;.65;1" keyTimes="0;0.2;0.45;0.7;1" dur="1.8s" repeatCount="indefinite"/>`.

**Something hanging that settles, then swings once:** `type="rotate" values="-5 100 10;4 100 10;-1.5 100 10;0 100 10"`. The pivot is the hook. It plays once and stops.

## 5. What you do not draw: built-in decorations

Do not hand-draw a small note or a decoration. Write one object. The compiler draws it:

| motif | Use | Usual parameters |
|---|---|---|
| `note` | A short note for a year, a place, a number, or a quoted line | `text` (required), `arrow`: `left` / `right` / `up` / `down` / `none`, `size`, `mono`, `color` |
| `tag` | A paper tag hung on an object | `text`, `tilt`, `color` |
| `tufts` | A row of grass | `count`, `color` |
| `sparkles` | A cluster of stars that twinkle on their own | `count`, `color` |
| `confetti` | Scraps of paper, cloth, or petals | `count` |
| `steam` | Steam off a cup, a pot, or a chimney (it rises on its own) | `count`, `color`; the bottom lines up with the rim |
| `shadow` | A ground shadow on its own | `width` |
| `speedlines` | Speed lines, sound lines | `count`, `color` |

```json
{"id":"note-1983","motif":"note","text":"1983 · Butterfly brand · dowry","arrow":"right","x":74,"y":800}
{"id":"mug-steam","motif":"steam","x":595,"y":1300,"scale":0.5,"z":"back"}
```

## 6. Common failures and the fix

| What you see | Why | Fix |
|---|---|---|
| The object looks like an icon and has no weight | Only a contour and one fill | Add the five layers: shadow, second color, structure lines, a signature word |
| Everything is the same size | Every `scale` is 0.8–1 | Hero 1.3–1.6, side objects 0.5–0.9, decoration 0.4–0.6 |
| One side is packed, the other is empty | Every object sticks to one side of the line | Alternate left and right. Put type on the other side of the line |
| The color is noisy | Every object uses `orange` | `orange` only on a small part of the hero and on note dots. Side objects recede into `light` / `rose` |
| After the animation it is a dead picture | Nothing keeps moving | 1–2 `ambient` motions or `sparkles` / `steam` per chapter, ceiling 4 |
| Objects all pop in at once | They share one `reveal` second | Do not set `reveal` on side objects. The default `near` brings them out as the line passes |
| The line cuts through the hero | The waypoint sits in the middle of the object | Keep the line on the outer edge, in and out through the anchor. To cover the line, leave the object on `front` |
| The title and the object fight for the same place | The object sits in the half that holds the type | Type on the left, object and line on the right, then the reverse next chapter |
