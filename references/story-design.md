# Story design: from a theme to a spatial scroll

The full sample plan is `examples/golden/PLAN.md`. The finished data is `examples/golden/story.json`. Read the sample once, then write your own.

## The input stays small

The theme is required. If length, tone, or audience are not given, use the baseline: 3 chapters / about 32 seconds / 750 × about 4100 / hand-drawn line / vertical first. After the user gives a theme, hand over the story plan: palette, arc, the line's metaphor, the opening object, the material list, and a three-chapter storyboard. Do not write `story.json` and do not compile before they confirm. "You decide", "just do it", and "whatever" only pick the recommended palette and arc. They do not skip showing the plan. Production starts when they have seen the plan and say "go ahead" or a clear yes. Do not send a questionnaire beyond that.

## Step 1: gather material first

A thin story usually means there is nothing concrete to draw or write. Before drawing, list 8–12 numbered pieces of material. The storyboard pulls from those numbers.

| Good material | Not material |
|---|---|
| "the seventh year of Jianxing", Changban, the child in his arms, a silver spear | courage, loyalty, a legendary life |
| ENIAC in 1946, a room of vacuum tubes, punched cards | progress, changing the world |
| a breakfast stall at four in the morning, steam from the baskets, a fried dough stick for two yuan | atmosphere, warmth, ordinary beauty |
| a Butterfly-brand sewing machine, one hundred forty-six yuan, the third patch on a cuff | family, company, the years |

Cover at least three of these four: **a specific person** (who, how old, a name or a role), **an object you can draw**, **a number or a year**, **a quoted line or a sound**. Each chapter uses at least two: one in the title or the caption, one as a supporting object or a small note. Use more than six across the scroll. Keep the rest. When step 6 finds an empty stretch, fill it from what is left.

## Step 2: pick one metaphor out of three

"What is the line?" decides whether the piece looks like anything. Do not keep the first idea. Write 3 candidates. Score each 0–2 on the four tests below. Take the highest. If the top score is under 6, think again.

| Test | 2 points | 0 points |
|---|---|---|
| **The line can change** | The line is a physical thing in the story: sewing thread, a kite string, a rail, a phone line, a river, a vein, a fiber | The line only "stands for time" or "stands for fate" |
| **Each chapter is a different thing** | Each chapter turns the line into something new: thread on a spool → a stitch → the eye of a needle | All three chapters are "a line going down" |
| **It uses the material** | The objects the line hits are on the material list | The line hits a cloud, a star, a heart |
| **The ending can return** | The last beat returns to an object or an action from chapter one | The ending only repeats the theme name |

A contrast:

| Theme | Weak metaphor | Strong metaphor |
|---|---|---|
| Grandmother's sewing machine | A timeline: 1983 → 2008 → 2026 | Sewing thread: spool → the stitch on a uniform → the needle's eye in my hand |
| A first ride on a green train | A line toward the distance | The rail → the punched line on a ticket → a scarf waving on the platform |
| Programmer's Day | The journey of a line of code | A network cable → traces on a board → the cursor in a chat |
| A letter by the sea | A blue line | The fold of an envelope → ripples → the lighthouse beam |

One column of the storyboard is **what the line becomes in this chapter**. It passes only when the three chapters name three different things.

## Step 3: choose an arc

`scripts/arcs.py` only has skeletons that fit a long scroll. Advertising pain and a call to action are not in it.

| id | When | What the three chapters mean on the line |
|---|---|---|
| `three_act` | No more specific skeleton | Cause → turn → echo. The line changes once. The ending returns to the opening mood |
| `timeline` | History, change, growing up, a life | Start → along the way → now. The line only moves forward. No flashback |
| `man_in_hole` | Standing up again after failure, getting lost, or a loss | Steady → the fall → climbing out. The line sinks, then rises higher than the start |
| `myth_buster` | Correcting a mistake | People think → actually not → therefore. The line first passes an object that looks true, then turns toward the real cause |
| `how_it_works` | How one thing happens | First you see it → the middle step → so that is why. The line follows the real order |
| `story_spine` | An ordinary day rewritten by one event | Every day → until one day → from then on |

Write the chosen id into `arc` on `story.json`. Each chapter gets `role`, `emphasis`, and `motion`. `plan_story.py --arc` fills those three. The words still have to be rewritten.

Each chapter's storyBeat says, in one sentence: where the line comes from → what it hits → what that triggers → where it goes next.

## The first screen is the hook

Do not title chapter one "a line sets off". The first screen states the promise or the turn. "The heaviest thing in the dowry is a sewing machine" is a hook. "Grandmother had a sewing machine" is not. The line grows out of **the first object that matters in this story**: a spool, an envelope, a seed, a lamp, a ticket stub. The pencil in `examples/spring/` belongs only to that "it starts with a stroke" sample. A new story does not get a default `pencil`, and it does not say "the brush falls". The ending returns to an object or a sentence from chapter one. It does not repeat the theme name.

## Each chapter hides one small surprise

Three chapters of "the line hits an object → the object appears" stay flat. Hide one detail the reader did not expect, drawn into the object or written on a note: the gold-stamped word Butterfly on the machine head, "Class 3 (2)" on a name tape, the reading glasses on the video call. It usually comes from the most specific line on the material list.

## A new event every 3–5 seconds

A chapter is about 10 seconds. Each chapter has at least two triggers: the line hits one object, then 3–5 seconds later it hits another, or the hero finishes the second half of its action. Between triggers, side objects appear as the line passes (that is the default when `reveal` is omitted). Do not let one entrance sit still for the whole chapter. The transition is still the continuous tangent of the same line. Do not hard-cut.

## Motion has three layers

| Layer | Who | How it moves | How to write it |
|---|---|---|---|
| Hero action | The hero of the chapter | A named action, once, then it stops | The chapter `motion`: `draw` / `pop` / `sway` / `still`, drawn into the hero fragment |
| Entrance | Every object | A direction as it appears: rise, drop, slide, pop, unfold | The object's `enter`. If omitted, the compiler picks a default from the object type |
| Ambient | 1–2 side objects or decorations per chapter | A small loop: twinkle, bob, sway, spin, flicker | The object's `ambient`, or `sparkles` / `steam`. The ceiling is 4 per chapter |

There are only four hero actions. Neighbors do not share one. The last chapter of the piece is `still`, so the stop belongs to the return. Built-in motions are `MOTIF_MOTION` in `scripts/motifs.py`. If the chapter `motion` disagrees with the built-in object, draw that beat as `customMotifs`. A scale overshoot stops at `1.06–1.08`, then settles to `1`. Later parts of the same object arrive 0.15–0.4 seconds after the body. The writing is in `references/vector-art.md` and `references/motif-cookbook.md`.

## One palette, a different lead color each chapter

The paper color never changes. Do not paint a backdrop per chapter. `emphasis` decides who holds the color: the hero's fill uses that role, and the other objects recede into `light` / `sky` / `rose`. Neighbors do not emphasize the same role. The orange traveling dot is the only mark in the whole scroll that means "this is happening now".

## Layout: density and left/right

- Each chapter is 900–1300 design units tall. The main line's vertical span stays under 1500.
- Make density inside the chapter: a tight cluster around the hero (hero + the things it holds + a shadow + a small note), and a stretch between clusters that is only the line and a decoration. Any 1000 design units of height hold at least 5 objects (type does not count).
- The floor is 1 hero + 3 supporting objects + 2 decoration groups + 1 small note. Decorations use `tufts` / `sparkles` / `confetti` / `steam` / `shadow` / `speedlines`. Notes use `note` / `tag`.
- **Alternate sides.** Title on the left, hero and line on the right, then the reverse. Do not stick every object to one side of the line.
- **Three sizes.** Hero `scale` 1.3–1.6, support 0.5–0.9, decoration 0.4–0.6.
- Keep type at least 70 design units off the path. Each headline line must stay on the page: `labelAt.x` plus the text width stays under 720. Captions are 2 lines. The main title stays inside the title column (about 9 full-width characters, or the same width in Latin).

## Storyboard checklist

A scene must have: `role`, `storyBeat`, `headline`, `caption`, `emphasis`, `motion`, the hero drawing, a specific local anchor, at least two route hits, a concrete animation after the hit, what the line becomes in this chapter, at least 2 material numbers, 3 or more supporting objects, 2 or more decoration groups, at least 1 small note, and 1–2 ambient motions.

Before you hand the idea to the program, check: if every drawing is hidden and only the line remains, does it still look like it is going somewhere in the next chapter? If the line is hidden, are the drawings just a random pile? If either answer is no, change the story.
