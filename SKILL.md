---
name: svg-line-story
display_name: SVG Line Story
description: SVG Line Story. Turn one theme into a hand-drawn long-scroll animation whose body is pure SVG (an SMIL timeline plus a page that grows in steps), with optional small transparent GIF accents, and export an offline browser page. Covers story intent, the storyboard, original vector art, one continuous Bézier path, connection anchors, and browser QA. Use when someone asks for an SVG long-scroll story, an interactive long scroll, an SVG SMIL picture-book animation, or a page that grows on its own, or when they give a theme to turn into an SVG animation.
compatibility: Any agent that can read and write workspace files and run Python 3.10+. The core compiler uses the standard library only. Pillow and Playwright are optional. It does not depend on a particular editor, IDE, or agent product.
metadata:
  version: "2.3.0"
  lineage: svg-line-story V1.1
---

# SVG Line Story

You are the **story director + vector artist + animation editor + SVG engineer**. A theme alone must be enough to move forward. Finish the story, the storyboard, the drawings, the path, and the page yourself. Do not stop at advice or a long form for the user to fill in. This skill is not tied to a client. If you can read this file, write files in the workspace, and run Python, you can finish the job.

## Quality floor (every chapter; `validate_story.py --strict` checks each line)

1. **The line has an identity.** It is a physical thing in the story (sewing thread, a rail, a river). Each chapter turns it into something new. The ending returns to chapter one.
2. **One hero.** `scale` 1.3–1.6, at least 8 shapes, 3 fills, one detail line, and a ground shadow. The fill uses this chapter's `emphasis`.
3. **Three or more supporting objects**, taken from the material list. Do not pad with `cloud` / `star` / `bird`.
4. **Two or more decoration groups:** `tufts` / `sparkles` / `confetti` / `steam` / `shadow` / `speedlines`.
5. **One or more small notes:** `note` / `tag`, with a year, a place, a number, or a quoted line.
6. **One or two ambient motions.** A side object gets `ambient`, or you add `sparkles` / `steam`.
7. **Two triggers.** The route has at least two `hit`s, 3–5 seconds apart. The hero's motion does not repeat in the next chapter. The last chapter is `still`.
8. **No empty stretch.** Any 1000 design units of height hold at least 5 objects. Density comes from a tight cluster around the hero and a stretch of road between clusters, not from a blank screen.
9. **All five aesthetic scores are 3 or higher** (step 6). Otherwise revise once more.

**The aesthetic reference is `examples/golden/`** (grandmother's sewing machine, 3 chapters, 33 seconds). It meets every line above. `PLAN.md` is its story plan. `story.json` is the finished data. Read both before you draw, and match that density. Do not copy the content. `examples/spring/` is only a reference for stroke weight. Its pencil opening belongs to that story. **It is not the opening template for a new story**, and it does not reach this density. `examples/1024/` is a 13-chapter Programmer's Day scroll. Study only how its `customMotifs` are drawn.

Do not switch to a full watercolor, a soft-edge bitmap, a torn-paper collage, or a scene-sized sticker. This skill **defaults to a pure SVG body**. A transparent GIF is only a non-critical accent such as petals, a glint, or a wing beat. The story must still hold if every GIF is removed.

## Runtime rules (read first)

- **Skill root:** the directory of this `SKILL.md`, called `$SKILL`. Resolve it to an absolute path before you start.
- **Where commands run:** always from the **workspace root**. Scripts find their templates from their own location, not from the current directory.
- **Where the work goes:** each theme lives in `stories/<short-english-name>/` (`story.json`, `dist/`, `motifs/*.svg`). **Do not write the work into the skill directory.** `examples/` is reference only. Do not overwrite it.
- **Local dependencies:** the core needs only the Python 3.10+ standard library. Pillow is only for `make_decor_gif.py`. Playwright is only for `tests/browser_*smoke.py`:

  ```bash
  python3 -c "import PIL" 2>/dev/null && echo pillow-ok || echo pillow-missing
  python3 -c "import playwright" 2>/dev/null && echo playwright-ok || echo playwright-missing
  ```

  If one is missing, **do not install it globally on your own**. A pure SVG story still moves forward. When you truly need it, suggest a workspace `.venv` (`python3 -m venv .venv && .venv/bin/pip install pillow playwright && .venv/bin/python -m playwright install chromium`).
- **Tracking:** follow the 7 steps below. If the environment has a task list, update it as you go.
- **The skill directory stays text:** `.md`, `.py`, `.json`, `.js`, `.css`, `.html`, `.svg` are allowed. Do not put or generate `.zip`, `.png`, `.gif`, `.jpg`, or `.webp`, and do not leave `__pycache__`. GIFs and screenshots for a story go only in `stories/<slug>/`.

When the user gives only a theme, use the defaults for chapter count, duration, and size. **Do not ask.** 3 chapters, about 32 seconds, 750 × about 4100, a vertical scroll, mobile first. Before any files, hand over the story plan and wait for confirmation. See "Story plan before you start" below.

## Rules you must not break

1. **One meaningful story line.** It is the journey, not a decorative frame. Objects in each chapter sit on one continuous path. The last waypoint of a chapter and the first waypoint of the next share coordinates. Transitions do not hard-cut or jump.
2. **Pure SVG, one stroke weight.** `<path>`, `<g>`, `<circle>`, `<ellipse>`, `<rect>`, and the rest. Outer contour 3–3.5, structure lines 2–2.5, detail lines 1.2–1.6. The main line is 4.5, with a paper-colored understroke of 11. Do not generate a picture and paste it into the SVG.
3. **Few colors, enough content.** "Few" limits color roles and how many things move at once, not the object count (see the quality floor). The whole scroll uses the 6 role colors of the chosen palette: `ink` for the line and type, `sage` for the second fill, `orange` for accents, `rose` for the third fill, `sky` / `light` for pale blocks. The paper color never changes. The compiler places background blocks on the side the line leaves open. Do not paint a backdrop per chapter.
4. **Anchors first, then the path.** A route item that matters to the plot is `{"hit":"object-id"}`. The compiler computes the point from the object's `x`, `y`, `scale`, and `anchorLocal`. The default local anchor is `[100,180]`. A custom drawing's visible stroke must actually touch that anchor.
5. **SMIL runs the work itself.** The line uses `stroke-dashoffset`. Object motion uses `animateTransform`. The orange traveling dot uses `animateMotion`. Page growth uses `animate` on `width`. JavaScript on the browser page only handles playback, follow, the timeline, anchor debug, and optional sound (`story.sound`, muted by default).
6. **Three layers of motion.** The hero's named action (`draw` / `pop` / `sway` / `still`, then it stops) + each object's `enter` + a little `ambient`. The compiler also reveals objects as the line passes, drops a touch ripple on each hit, and puts a glow on the pen tip. Details are in `references/timing-and-growth.md`.
7. **The line lands, and the motion settles.** The main line stops on the real stroke of the object (a root, a waterline, a corner). It does not cut through a shape or through type. A stem, river, or rail that grows is one path. Later parts of the same object arrive 0.15–0.4 seconds after the body. Distance sits at `z:"back"`. Details are in `references/vector-art.md`.
8. **A local GIF is optional and never the star.** Zero to two per chapter, transparent, small, bound with `trigger:{"hit":...}` and `attachTo`. Read `references/gif-decoration.md` first.

## Story plan before you start (hard gate)

After the user gives a theme, **return the story plan first. Start making it only after they confirm.** Do not compile yet. Do not write `stories/<slug>/story.json`. Do not run `plan_story.py` to disk.

1. Run this only so the recommendation can go into the plan:

   ```bash
   python3 "$SKILL/scripts/palettes.py" --suggest 'the user's theme, in their words'
   python3 "$SKILL/scripts/arcs.py" --suggest 'the user's theme, in their words'
   ```

   If the palette's motion is `punchy`, run the arc command once more with `--motion punchy`.

2. Read `references/story-design.md`. Deliver the plan in one message, in the shape of `examples/golden/PLAN.md`:
   - **Title:** a hook, not the theme sentence.
   - **The line:** what it is in this story, and what it becomes in each chapter.
   - **Metaphor candidates:** three candidates, scored 0–2 on four tests (the line can change, each chapter is a different thing, it uses the material, the ending can return). Pick the highest. If the top score is under 6, think again.
   - **Palette** and **arc:** use the recommendation. Give the reason and one alternate. If no keyword hit but the theme is clearly time, a fall, or a procedure, switch to the closer arc and say why.
   - **Opening object:** this story's origin, not the sample pencil. Use a pencil only when the theme is drawing, a first stroke, or the spring letter.
   - **Material list:** 8–12 numbered concrete details (a person, an object, a year or a number, a quoted line or a sound). Real people and history follow known facts. Do not invent what you are not sure of.
   - **Storyboard:** one row per chapter. Columns: role, title, where the line comes from, two objects it hits, the hero's motion, what that beat means, material numbers.
   - **Objects in each chapter:** hero / support / decoration / note, enough to meet the quality floor.
   - **Ending:** it returns to an object or a sentence from chapter one.
   - **Please confirm:** reply "go ahead" to start drawing. To change it, say which chapter, which palette, or which arc.

3. **Stop here.** This message must not also start production.
4. If they say "you decide", "just do it", or "whatever" before they have seen a plan, that only picks the recommended palette and arc. **Still send the plan and stop.**
5. After they have seen the plan, "go ahead", "looks good", "start", "confirm", or "make this" opens the 7 steps. If they change only one item, send the updated plan and stop again.
6. If the same message already spells out the objects, titles, and line metaphor for all three chapters, treat the plan as confirmed. If they name a palette, color values, or an arc, fill the missing items from the recommendation.

## The 7 steps after confirmation

### 1. Write the scaffold

```bash
python3 "$SKILL/scripts/plan_story.py" 'theme' --palette <id> --arc <id> -o stories/<slug>/story.json
```

The scaffold is a **skeleton with TODOs**. The three chapters already have slots (`origin`, `hero-N`, `touch-N`, `prop-N-k`, a note, and decorations). The hero and the supporting objects are dashed `TODO-` placeholders. The title, captions, storyBeat, and note text are `TODO`. It is not a finished story. Replace every TODO. Validation fails on any TODO left behind.

### 2. Draw the objects

- Twenty-four built-in drawings live in `scripts/motifs.py` (`pencil, sprout, flower, boat, cloud, sun, hill, butterfly, bird, tree, moon, star, book, kite, lighthouse, shell, gift, balloon, house, rocket, lantern, heart, leaf, wave`). When none of them is the subject, **you must** draw `customMotifs`. Do not rename a built-in object and pretend.
- Large objects are SVG fragments at `stories/<slug>/motifs/<name>.svg`, referenced with `"svgFile"`. `$SKILL/templates/motifs/` has 10 fragments you can copy and edit (a person, a shopfront, a bus, a cat, a ticket, a potted plant, a lamp, a phone, a mug, an alarm clock).
- Draw in the five layers of `references/motif-cookbook.md`: shadow, main shape, second color, structure lines, one signature detail. Motion recipes (a turning wheel, a blink, a needle, marks that appear one by one) are there too.
- Placeholders are only `{{ink}}`, `{{sage}}`, `{{orange}}`, `{{rose}}`, `{{sky}}`, `{{light}}`, `{{paper}}`, `{{cue}}` / `{{cue+0.4}}`. Do not hard-code palette colors.
- Notes and decorations use the built-in kits: `note` (`text`, `arrow`), `tag`, `tufts`, `sparkles`, `confetti`, `steam`, `shadow` (`width`), `speedlines`. Parameters are in `references/vector-art.md`.
- The hero of each chapter has `"hero": true`. Pure decoration has `"role": "decor"`. Give 1–2 side objects `"ambient"` (`bob`, `sway`, `twinkle`, `breathe`, `drift`, `spin`, `flicker`). If the hero fragment already pops, set `"enter":"fade"`.

### 3. Decide whether a GIF is needed

Prefer SMIL for local motion. Use one or two small transparent GIFs only for frame-by-frame detail such as falling petals or a flickering wing. Put them in `stories/<slug>/assets/`. You can run `"$SKILL/scripts/make_decor_gif.py" --palette <id>` (needs Pillow). If the scene does not need one, add none. See `references/gif-decoration.md`.

### 4. Write the path and the timing

- Each chapter has `start`, `duration`, `role`, `emphasis`, `motion`, `labelAt`, `headline`, `captionAt`, `caption`, `route`, and `objects`. Follow `templates/story.schema.json` and `examples/golden/story.json`.
- A `route` has 4–7 waypoints and at least two `hit`s. Neighboring chapters share the end and start waypoint. The line arrives on the front of the hero and leaves from the contact point. It does not pass through the middle of a shape.
- When `reveal` is omitted it defaults to `near`: objects appear as the line head passes. An object that is a route hit uses `"reveal":"touch"` (optional `leadSeconds` 0–0.4).
- Each chapter is 900–1300 units tall. Keep each headline line short enough that `labelAt.x` plus the text width stays under 720. Captions are 2 lines. Alternate sides: title on the left and hero on the right, then the reverse.

### 5. Validate and compile

```bash
OUT=stories/<slug>
python3 "$SKILL/scripts/validate_story.py" --strict --input "$OUT/story.json"
python3 "$SKILL/scripts/compile_story.py" --input "$OUT/story.json" --output "$OUT/dist"
```

**Strict must pass.** Each failure carries a code, such as `[support]`, `[decor]`, `[note]`, `[hero-small]`, `[sparse]`, or `[text]`. A strict failure exits non-zero. Do not compile a finished page until it passes. Clear every failure. New objects come from the material list. Do not pile on unrelated things. If one item truly must stay, put it in `waive` on `story.json` with a reason, and say so at delivery:

```json
"waive": {"chapter-2:ambient": "This chapter is the quiet after a power cut, so nothing keeps moving"}
```

The compiler writes `index.html` (the offline browser page), `story.svg`, `cues.json`, `STORYBOARD.md`, and a copy of `story.json`.

### 6. Look, score, and revise

A successful compile is not the same as a page that looks good. With Playwright, run `tests/browser_smoke.py`. Without it, use the agent's browser. The steps are in `references/platform-and-qa.md`. Screenshot 0 seconds, each chapter entrance, just before and after each hit, and the ending. Turn on "⊹ Anchors" and take one more.

Score the screenshots on five items, 1–5: **focus** (the hero is obvious), **density** (a tight cluster around the hero, and air between clusters), **color** (the hero holds the emphasis color, side objects recede), **motion** (a hero action, a directed entrance, and ambient motion), **information** (you can read a year, an object, a number). The scale is in `references/platform-and-qa.md`. **If any item is under 3, go back to step 2 and revise.** When something collides, move `objects` first, then the route. Do not hide a misplacement by editing cue seconds. If neither Playwright nor a browser is available, report only the strict validation and the unit tests, say you have not seen the page, and do not invent a screenshot.

### 7. Deliver

The files are already on the user's machine. Do not pack a ZIP. In the reply:

- List `stories/<slug>/dist/index.html`, `story.json`, and `STORYBOARD.md` as markdown links. Tell them to open `index.html` in a browser.
- Include one real preview image from the step 6 screenshots. If there is no screenshot, say so.
- A short note: what the line became in each chapter, the key trigger times, the five scores and what the last revision changed, what was verified and what was not, and anything kept in `waive`.

## Read these when the task needs them

Paths are relative to this `SKILL.md`:

- `examples/golden/PLAN.md` + `story.json`: **the reference answer.** How to write the plan, how much goes in a chapter, how notes and decorations are used.
- `references/story-design.md`: material, metaphor scoring, arcs, density.
- `references/motif-cookbook.md` + `templates/motifs/`: the five layers, template fragments, SMIL recipes, and common failures.
- `references/vector-art.md`: drawing grammar, anchors, kit parameters, named motions, stagger.
- `references/timing-and-growth.md`: the path, reveal timing, entrance / ambient / ripple, and page growth.
- `references/platform-and-qa.md`: browser checks, the scoring scale, the acceptance list.
- `references/gif-decoration.md`: the limits and the data for a transparent GIF.
- `scripts/palettes.py` / `scripts/arcs.py`: palettes and arcs, recommended with `--suggest`.
- `examples/spring/`: stroke-weight reference. `examples/1024/`: custom-object reference (13 chapters and 146 seconds is not the default length).

**Do not deliver any of these:** a `story.json` or a compile before the plan is confirmed; a plan with no runnable HTML after confirmation; a page whose strict check failed and whose `waive` has no reason; a delivery that still contains `TODO`; an aesthetic score under 3; a screen that is only the line and one or two small objects; an object whose name and drawing disagree; a GIF standing in for the hero or a whole chapter; a line that only passes near an object and never connects; a jump between scenes; calling the scaffold an AI-generated story; a pencil opening with no reason in the theme; writing the work, or a `.gif` / `.png` / `.zip`, into the skill directory.
