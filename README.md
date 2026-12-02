# SVG Line Story / SVG 长卷

[English](#english) · [中文](#中文)

Live example: https://lkkchen.github.io/svg-line-story/

## English

Installable story direction and a compiler for any agent that can read a skill. **Give the agent a theme.** It plans the plot, draws original vector objects, lays one continuous path, and builds an SVG + SMIL long-scroll page. The look, the story line, and the scenes stay native SVG. A transparent GIF is only a small local accent (a wing beat, petals, a glint, ripples). It does not go back to a full-page watercolor.

Live example: https://lkkchen.github.io/svg-line-story/

### What is in here

- `SKILL.md`: the story-director / drawing / path / animation workflow an agent can read and run.
- `references/`: storyboard and metaphor scoring, the object cookbook (`motif-cookbook.md`), drawing grammar, GIFs, path timing, and browser QA with the aesthetic scale.
- `templates/motifs/`: 10 SVG fragments you can copy and edit (a person, a shopfront, a bus, a cat, a ticket, a potted plant, a lamp, a phone, a mug, an alarm clock), referenced with `svgFile`.
- `scripts/plan_story.py` / `run_theme.py`: a **scaffold generator** that needs no model. It lays out a three-chapter skeleton with `TODO` slots for the hero, support, notes, and decorations. The agent must rewrite the words and the drawings. Validation fails on any leftover `TODO`. Do not call it an AI that understands every theme.
- `scripts/motifs.py`: 24 native SVG drawings in one style, plus 8 parameterized kits (`note` / `tag` for notes, `tufts` / `sparkles` / `confetti` / `steam` / `shadow` / `speedlines` for decoration). Agents can draw `customMotifs`.
- `scripts/compile_story.py`: compiles objects, exact anchors, one continuous path, and an SMIL timeline into an offline long-scroll page. By default each object gets a directed entrance, a reveal as the line passes, optional ambient motion, a touch ripple, a pen-tip glow, and automatic background blocks. A GIF, when present, is a controlled transparent accent.
- `scripts/gif_decor.py`: the standard library checks GIF frame count, duration, transparency, the loop extension, size, and local-path safety, and builds the entrance cue from the moment the line hits.
- `scripts/make_decor_gif.py`: **optional Pillow**. It draws 4 kinds of small transparent GIFs (sparkles / petals / ripples / flutter). A special theme still needs frames drawn for that theme.
- `scripts/validate_story.py`: checks the path, anchors, timing, asset format, and page growth. `--strict` fails on quality problems (too few objects, no note, no decoration, a small hero, a still scene, a sparse stretch, a title that overflows). Each failure has a code. A reason in `story.waive` can keep one item. A failed check exits non-zero. Do not treat that page as finished.
- `scripts/theme_map.py`: remaps leftover hard-coded colors in a motif to `story.palette`, keeping the lightness difference. **Only old stories need it.** A story with `paletteName` is skipped. Without that, a dark paper color can be flipped to gold by mistake.
- `scripts/smoke.py`: a Playwright check of the browser scroll. Growth stays monotonic, nothing overflows sideways, and there is no JS error.
- `scripts/palettes.py`: **12 named palettes**. Each has a paper color, 6 role colors, a motion range (calm/punchy), and a finish. `--suggest <theme>` recommends from the theme words.
- `scripts/arcs.py`: **6 arcs** (three act / timeline / fall and climb / myth buster / how it works / story spine). They set each chapter's role, emphasis, and motion.
- `examples/golden/`: the **reference story**, grandmother's sewing machine, 3 chapters and 33 seconds. It meets the whole quality floor and `--strict` with zero warnings. `PLAN.md` is the story plan from before drawing. `story.json` is the finished data.
- `examples/spring/`: a 3-chapter spring demo, only a reference for stroke weight. It does not meet strict. GIFs are generated on the spot with `make_decor_gif.py` (the distributed tree is text only). The pencil opening belongs to "a story that starts with a stroke". **It is not the required opening of a new story.**
- `examples/1024/`: the Programmer's Day scroll, 109 custom objects. It is a reference for drawing and density, not the default length. Do not copy that pencil into an unrelated theme.

### Install

This skill is not tied to a client. Copy the whole directory somewhere your agent can read skills, for example:

```bash
cp -r svg-line-story ~/.openclaw/workspace/skills/
```

If it can read `SKILL.md`, write files, and run Python 3.10+, it can work. The core compiler uses the standard library only. Pillow (GIF drawing) and Playwright (browser QA) are optional.

In the chat, say:

> Use SVG Line Story. Make an SVG long scroll on the theme "a letter in the forest".

The agent first returns a story plan (the line's metaphor and a three-chapter storyboard). Only after you confirm does it write the work to `stories/<slug>/` in the workspace. It does not write into the skill directory.

### Run a preset scaffold (no extra install, from the workspace root)

```bash
SKILL="$PWD"   # the directory of this README
python3 "$SKILL/scripts/run_theme.py" 'a letter by the sea' --output stories/sea-letter
```

This command uses a template word list. By default it **does not copy the spring GIFs** onto an unrelated theme. After the agent runs the skill it can draw new shapes, make a GIF that fits the theme, then edit `story.json`, compile, and check.

### Compile by hand

```bash
python3 scripts/validate_story.py --strict --input examples/golden/story.json
python3 scripts/compile_story.py --input examples/spring/story.json --output examples/spring/dist
```

Each chapter in `story.json` may list `gifDecorations`. Example:

```json
{
  "id": "bloom-petals",
  "src": "assets/petal-drift.gif",
  "attachTo": "blossom",
  "offset": [-55, -140],
  "width": 180,
  "height": 125,
  "trigger": {"hit": "blossom"},
  "playback": "once"
}
```

`attachTo + offset` moves the local GIF with the SVG object's geometric anchor. A `trigger.hit` takes its entrance time from the arc length of the main line. You can also place it with `x, y`, or use a numeric `trigger` for an absolute second. Fields and limits are in `references/gif-decoration.md`.

Output of `stories/<slug>/dist/` or `examples/spring/dist/`:

| File | Role |
|---|---|
| `index.html` | A single offline browser scroll. At the cue, JS builds a new Blob decoder for each small GIF. A replay reloads it |
| `story.svg` | The line and the drawings are SVG/SMIL. An optional GIF is an SVG `<image>` (GIF frames and SMIL time are not fully in sync) |
| `story.json` | The source of the structure, the path, the objects, the GIFs, and the timing |
| `cues.json` | Path length, SVG trigger times, GIF entrance and exit, and the grow plan |
| `STORYBOARD.md` | The storyboard and the list of moving accents |

### How far a GIF can be timed

**In the browser page:** the GIF is not mounted at the start. At its entrance second, JS creates a new Blob URL and decoding begins. When the window ends, it is removed. Replay, or a seek into the window, builds a new one. That is more reliable than loading the GIF early and setting opacity to 1, but **a native GIF cannot be paused on an exact frame or seeked to a middle frame**. After a seek or a pause it starts again from frame one. Do not use a GIF for a beat that must land on an exact frame.

### Checks

The core compiler uses the Python 3.10+ standard library. Pillow is only for sample GIFs. Browser QA can use Playwright + Chromium.

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/validate_story.py --strict --input examples/golden/story.json
python3 scripts/validate_story.py --input examples/spring/story.json
python3 tests/browser_smoke.py examples/spring/dist/index.html examples/spring/dist/preview.png
python3 tests/browser_gif_smoke.py examples/spring/dist/index.html examples/spring/dist/gif-preview.png
```

**The drawing rules stay the same:** one line color, a paper ground, contrast between tight and open, and a few role colors. The path must pass through a real geometric anchor. A GIF must not cover the canvas, must not carry text the reader has to read, and must not replace the line or the main contour.

## 中文

一套可安装到支持 Agent Skills 的创作指令与编译器。**给 Agent 一个主题**，它规划情节、原创矢量物件与连续路径，然后生成 SVG + SMIL 长卷网页。画风、故事主线与场景以原生 SVG 为主体；需要时才加入透明 GIF 的微小局部动画（蝴蝶振翅、花瓣、微光、波纹），不会回到整页水彩图片。

在线示例：https://lkkchen.github.io/svg-line-story/

### 包含什么

- `SKILL.md`：可被 Agent 阅读和执行的故事导演 / 插画 / 路径 / 动画完整工作流。
- `references/`：分镜与隐喻打分、物件画法手册（`motif-cookbook.md`）、美术语法、GIF、路径时间轴、浏览器 QA 与审美评分。
- `templates/motifs/`：10 个可直接复制改的 SVG 物件片段（人物、店面、公交、猫、车票、盆栽、台灯、手机、搪瓷杯、闹钟），用 `svgFile` 引用。
- `scripts/plan_story.py` / `run_theme.py`：无需模型、基于主题词的**底稿生成器**。产出的是带 `TODO` 占位的三幕骨架（主角、辅助、注释、点缀的槽位都摆好），文字和图形必须由 Agent 重写，校验对残留的 `TODO` 直接报错。不能把它误称为自动理解所有主题的 AI。
- `scripts/motifs.py`：24 个统一风格的原生 SVG 手绘物件 + 8 个参数化套件（`note` / `tag` 注释，`tufts` / `sparkles` / `confetti` / `steam` / `shadow` / `speedlines` 点缀），支持 Agent 自己绘制 `customMotifs`。
- `scripts/compile_story.py`：把场景对象、精确锚点、连续路径与 SMIL 时间轴编译成离线长卷网页。默认给每个物件有方向的入场、随线经过依次出现、可选环境动态、触碰涟漪、笔尖光晕和自动背景色块；有 GIF 时附加受控的透明装饰层。
- `scripts/gif_decor.py`：Python 标准库检查 GIF 帧数、时长、透明标记、循环扩展、尺寸与本地路径安全；根据主线命中时间自动生成装饰入场 cue。
- `scripts/make_decor_gif.py`：**可选 Pillow**，自动绘制 4 类小型透明手绘 GIF（sparkles / petals / ripples / flutter）。特殊主题需由 Agent 创作对应逐帧素材。
- `scripts/validate_story.py`：检查路径、锚点、时序、素材格式、页面伸长。`--strict` 把质量问题（每幕物件不够、没注释、没点缀、主角太小、画面静止、偏空、标题溢出）判为失败，每条带代码，可在 `story.waive` 里写理由豁免。校验失败以非 0 退出，这时不要把页面当成成品。
- `scripts/theme_map.py`：按 `story.palette` 重映射 motif 里残留的硬编码色（保留明度差）。**仅老作品需要**——带 `paletteName` 时自动跳过，否则暗色纸底会被误翻成金色。
- `scripts/smoke.py`：Playwright 体检浏览器长卷 —— 撑高曲线单调、无横向溢出、无 JS 报错。
- `scripts/palettes.py`：**12 套命名色板**，每套含纸色 + 6 个角色色 + 动作幅度（calm/punchy）+ 收笔风格；`--suggest <主题>` 按主题词推荐。
- `scripts/arcs.py`：**6 条叙事弧**（三幕 / 时间线 / 跌入再爬出 / 破除迷思 / 原理拆解 / 故事脊），决定每幕的 role、emphasis、motion。
- `examples/golden/`：**标准示例**「外婆的缝纫机」，3 幕 33 秒，满足全部质量下限、`--strict` 零警告。`PLAN.md` 是它开工前的故事计划，`story.json` 是成品数据。
- `examples/spring/`：3 幕春天演示，只作笔触粗细对照，密度达不到 strict。GIF 需用 `make_decor_gif.py` 现场生成（分发包只含文本）。这篇用铅笔开场，是「从落笔开始」的样例立意，**不是新故事的必选开场**。
- `examples/1024/`：程序员节长卷，109 个自定义物件。这是画法和密度的对照，不是新故事的默认长度。不要把春笺那篇的铅笔抄进无关主题。

### 安装

本技能不绑定任何客户端。把整个目录放到你的 Agent 能读到的 skills 目录即可，例如：

```bash
cp -r svg-line-story ~/.openclaw/workspace/skills/
```

只要能读 `SKILL.md`、能落盘、能跑 Python 3.10+，就能工作。核心编译只用标准库；Pillow（生成 GIF）与 Playwright（浏览器体检）为可选项。

在对话里说：

> 用 SVG Line Story，以《森林里的一封信》为主题做一个 SVG 长卷。

Agent 会先交回一份故事计划（线的隐喻和三幕分镜）。用户确认后才把作品写到工作区 `stories/<slug>/`，不写入 Skill 目录。

### 一键跑预设底稿（无需安装额外依赖，在工作区根目录执行）

```bash
SKILL="$PWD"   # 本 README 所在目录
python3 "$SKILL/scripts/run_theme.py" '海边的一封信' --output stories/sea-letter
```

这个命令使用模板词库，默认**不复制春天的 GIF** 到无关主题。Agent 执行 Skill 后可自主绘制新图形、生成符合该主题的 GIF，再编辑 `story.json`、编译和检查。

### 手动编译

```bash
python3 scripts/validate_story.py --strict --input examples/golden/story.json
python3 scripts/compile_story.py --input examples/spring/story.json --output examples/spring/dist
```

`story.json` 中每章可写 `gifDecorations`，示例：

```json
{
  "id": "bloom-petals",
  "src": "assets/petal-drift.gif",
  "attachTo": "blossom",
  "offset": [-55, -140],
  "width": 180,
  "height": 125,
  "trigger": {"hit": "blossom"},
  "playback": "once"
}
```

`attachTo + offset` 让局部 GIF 跟着 SVG 物件的几何锚点移动；`trigger.hit` 的 GIF 入场时间由主线弧长自动推导。也可用 `x, y` 固定放置、使用数字 `trigger` 表示绝对秒数。详细字段及限制见 `references/gif-decoration.md`。

`stories/<slug>/dist/` 或 `examples/spring/dist/` 的输出：

| 文件 | 作用 |
|---|---|
| `index.html` | 单文件、离线可用的浏览器长卷。小型 GIF 在 cue 时由 JS 新建 Blob 解码实例，时间轴重播会重新加载 |
| `story.svg` | 主线和插画为 SVG/SMIL，可选 GIF 内嵌为 SVG `<image>`（GIF 帧播放与 SMIL 时间并非完全同步） |
| `story.json` | 故事结构、路径、对象、GIF 及时间数据源 |
| `cues.json` | 路径长度、SVG 触发时间、GIF 入场与退出时间、长高计划 |
| `STORYBOARD.md` | 分镜和动态装饰清单 |

### GIF 的播放边界

**浏览器页面：** 初始不挂载 GIF，在指定入场秒数才为该 GIF 创建新的 Blob URL 以开始解码，结束后卸载，重新播放或拖动进入播放区间时重建。这比「事先加载 GIF、到点把 opacity 设为 1」可靠，但**无法对原生 GIF 精确暂停在某帧或在 seek 后跳到中间的指定帧**；seek 或暂停后恢复会重新从第一帧启动。请不要把 GIF 用作关键的精确节拍动作。

### 验证

核心编译器使用 Python 3.10+ 标准库；仅制作样例 GIF 时需要 Pillow，浏览器 QA 可选 Playwright + Chromium。

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/validate_story.py --strict --input examples/golden/story.json
python3 scripts/validate_story.py --input examples/spring/story.json
python3 tests/browser_smoke.py examples/spring/dist/index.html examples/spring/dist/preview.png
python3 tests/browser_gif_smoke.py examples/spring/dist/index.html examples/spring/dist/gif-preview.png
```

**美术规范不变：** 统一线色、纸色底、疏密对比、少量角色色块；路径必须经过真实几何锚点。GIF 不得覆盖整张画布、不能携带必读文字，更不能替代主线与主体轮廓。
