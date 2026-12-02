# Draw the spring · Storyboard

**Theme**: A seed meets spring  **Duration**: 32 s  **Palette**: custom  **Arc**: three_act

| Chapter | Time | Scene | Objects the line must hit |
|---|---|---|---|
| 01 | 1.6–10.7s |  Waking · Some stories / start from a seed. | pencil, seedlet |
| 02 | 10.7–20.1s |  In bloom · A flower, / Opens slow. | seedlet, blossom |
| 03 | 20.1–32s |  The journey · Carry the spring / somewhere far. | paperboat |

## Path cues

| Object | Line arrives | Enters | Point |
|---|---:|---:|---|
| pencil | 1.60s | 1.42s | (190.0, 575.0) |
| seedlet | 10.70s | 10.50s | (490.0, 1260.0) |
| seedlet | 10.70s | 10.50s | (490.0, 1260.0) |
| blossom | 17.39s | 17.15s | (356.0, 2063.0) |
| paperboat | 25.12s | 24.80s | (452.0, 2990.0) |

## GIF accents (they do not replace the SVG)

| GIF | Area | Starts | Ends | Playback |
|---|---|---:|---:|---|
| sprout-sparkles | assets/sprout-sparkles.gif | 10.70s | 12.86s | once |
| bloom-petals | assets/petal-drift.gif | 17.39s | 19.55s | once |
| boat-water-ripples | assets/boat-ripples.gif | 25.12s | 27.28s | once |

## Notes

- Positions are 750px design coordinates, not CSS pixels.
- The path, the hero, and the important motion stay inline SVG. A small transparent GIF is only a local accent.
- The browser page mounts each GIF at its cue. Pause and seek only restart it. There is no frame-accurate GIF seek.
- story.svg loads the GIF immediately. SMIL only controls visibility, so the GIF may not start on frame one.
