---
name: campus-award-ppt
description: >-
  Craft authentic, high-taste Chinese university award & defense presentations
  (十佳班主任、先进班集体、国奖/十佳大学生答辩、活力团支部、团日活动评选) from raw draft
  PPTX and Word materials. Eliminates generic SaaS/AI-dashboard boxiness using
  open editorial layouts, native OpenXML gradients, local/open-source Chinese
  calligraphy & serif font discovery, selective HSV background recoloring,
  smooth clipping-mask photo collages, full preservation of real photos/WeChat
  screenshots, and mandatory PowerPoint visual QA with font embedding and 2K
  image-deck export.
---

# Campus Award & Defense PPT Skill (`campus-award-ppt`)

Transforms messy draft slides and Word reference documents into warm, editorial,
judge-ready Chinese university defense decks—without generic "AI dashboard"
slop.

## When to Use

- Polishing or rebuilding university defense decks: **十佳班主任 / 先进班集体 / 国家奖学金 / 十佳大学生 / 活力团支部 / 优秀团日 / 社会实践评优**.
- Converting raw Word deeds + heavy uncompressed PPTX drafts into cohesive,
  audience-ready decks with real photographic proof (group shots, WeChat logs,
  award certificates, competition photos).

## Hard Anti-AI-Slop Rules (Non-Negotiable)

Before designing any slide, read [Anti-AI-Slop & Policy Rules](./references/anti-ai-slop.md).
Core red lines:

1. **Zero SaaS Box Grids**: Never lock every block into identical thin-bordered
   white rounded cards, generic circular monoline icons, or robotic pill badges.
2. **Preserve Authentic Proof**: Keep real group photos, award scenes, and
   WeChat/chat screenshots intact (never crop off chat text; display screenshots
   large and naturally staggered with soft paper shadows).
3. **Never Fabricate Quotes**: Only quote dialogue that actually exists in user
   materials.
4. **Student / Authentic Voice & Policy Safety**: Replace bureaucratic report
   jargon (`价值引领`, `节点把控`, `学习困难生`) with warm, literary student
   phrasing; avoid sensitive terms like `课外辅导 / 保研培训` (use `班内模拟演练 / 公益交流复盘`).
5. **Projection-Clear Bold Typography & Native Gradients**: Use
   `scripts/pptx_primitives.py` to auto-discover **thick, high-contrast**
   installed Chinese fonts (`方正粗金陵简体` / `思源宋体 Bold` / `阿里巴巴普惠体 Medium/Bold` /
   `思源黑体 Medium/Bold` / `优设标题黑`) and apply **native editable OpenXML gradients**
   (`<a:gradFill>`). **NEVER** use hairline/thin Songti (`方正清刻本悦宋简体`, `仿宋`, `细黑`,
   `Light`) for headers or body—auditorium projectors wash out thin strokes.
6. **Zero Filler Small Text ("大屏少废话，3秒看懂")**: Defense slides are visual
   anchors for a live 3–5 minute speech, NOT a Word essay. **Never invent**
   explanatory subtitles, rhetorical filler questions, or lyrical bottom quote
   banners that were not in the user's source deck. Keep text large, bold, and
   punchy (headers `34–38pt`, key phrases/awards `18–26pt`, facts `15–17pt`,
   captions `11–13pt`, hero numbers `38–52pt`). Whitespace beats filler copy.

## Standard 6-Phase Workflow

### Phase 1 — Audit Source Materials
Run [ppt_audit.py](./scripts/ppt_audit.py) to unpack the source `.pptx`, inspect
text/images/fonts, and generate a labeled contact sheet of every photo asset:

```bash
python scripts/ppt_audit.py inspect --input "<source.pptx>" --out "<work_dir>"
```

Read the contact sheet and all attached Word/PDF reference materials before
planning any edits. Never drop meaningful photos or screenshots silently.

### Phase 2 — Plan Story Arc & Archetypes
Consult [Layout Archetypes](./references/layout-archetypes.md) and
[Font & Color Guide](./references/font-and-color-guide.md) to map each slide to
a distinct open editorial archetype (never repeat the same grid on consecutive
slides):

- **Cover & Closing**: Full-bleed atmospheric landscape or recolored campus
  backdrop + irregular dry-brush frame + calligraphic/gradient hero title +
  anchored group cutout.
- **Role / Portrait Slide**: Asymmetric editorial bio + central portrait cutout
  + 3 slightly tilted soft-gradient pastel tags (`01/02/03`).
- **Activity / Cohesion Slide**: Hero focal activity + open unboxed horizontal
  photo strips + full-width bottom translucent watercolor wash for metrics.
- **Academic / Growth Slide**: Pastel side tags + captioned photo pairs + large
  naturally staggered WeChat screenshots + bottom achievement wash + cutouts.
- **Warmth / Family Slide**: Smooth parametric **clipping-mask collage** (heart
  or custom silhouette—never boxy square tiles!) + minimal big calligraphy +
  real dialogue memory.
- **Penultimate Metrics Summary**: Full-bleed low-saturation competition-photo
  mist backdrop + 3 open editorial typography columns + dashed closing quote
  ribbon.

### Phase 3 — Prepare Visual Assets (`visual_kit.py`)
Use [visual_kit.py](./scripts/visual_kit.py) for photographic & watercolor
processing:

- **Selective HSV background recoloring** (preserves red brick campus gates,
  golden ginkgo, and skin tones while shifting green/mint templates to
  Mountain-Sea Blue, SJTU Crimson, or Academic Indigo):
  ```bash
  python scripts/visual_kit.py recolor-bg --input "<bg.png>" --output "<bg_blue.png>" --hue 210
  ```
- **Feathered campus landmark extraction** (soft blurred transparent edges):
  ```bash
  python scripts/visual_kit.py feather-crop --input "<bg.png>" --output "<gate.png>" --box 1160,0,2000,270
  ```
- **Smooth clipping-mask heart collage** (seamless brickwork photo wall clipped
  through a 4× anti-aliased heart curve):
  ```bash
  python scripts/visual_kit.py heart-collage --media-dir "<media_dir>" --images "img1,img2,..." --output "<heart.png>"
  ```
- **Full-bleed misty competition-photo backdrop** (for the penultimate metrics
  summary slide):
  ```bash
  python scripts/visual_kit.py comp-backdrop --bg "<bg_blue.png>" --media-dir "<media_dir>" --images "c1,c2,...,c9" --output "<s8_bg.jpg>"
  ```

### Phase 4 — Build Native Editable PPTX (`pptx_primitives.py`)
Write a slide-builder script importing `scripts/pptx_primitives.py`:

- Call `resolve_font_palette()` to automatically pair local artistic fonts
  (calligraphy, editorial serif, bold numeric, clean body) without hardcoding
  `微软雅黑`.
- Use `add_gradient_card()`, `add_gradient_wash()`, `add_gradient_text_run()`,
  `add_photo_with_caption()`, and `add_dashed_quote_ribbon()` so every shape and
  text run remains **100% native & editable** in PowerPoint.
- **Human-in-the-Loop Rule**: If the user has already customized Slides 1–2 (or
  cover/closing), open their `.pptx` directly, preserve their customized slides
  untouched, and rebuild only the remaining slides matching their exact fonts
  and palette.

### Phase 5 — Mandatory Visual QA Loop
Never deliver an uninspected `.pptx`. Render every slide via real Microsoft
PowerPoint (Windows) using [ppt_deliver.ps1](./scripts/ppt_deliver.ps1):

```powershell
powershell -ExecutionPolicy Bypass -File scripts/ppt_deliver.ps1 -Action render -InputPptx "<out.pptx>" -OutDir "<preview_dir>"
```

Inspect **every rendered PNG visually** for:
- Chinese line-start punctuation orphans (`，` `。` `、` at start of a line);
- Single-character orphan wraps (`全校仅20 / 人`, `多元·友爱·互 / 助`);
- Wide display font collisions or text touching cutouts/campus gate roofs;
- Clipped faces or cropped WeChat chat bubbles.

Fix all visual defects and re-render before finalizing.

### Phase 6 — Dual Safe Delivery (Editable Font-Embedded + 2K Image Deck)
Before final delivery for venue projection, run `ppt_deliver.ps1`:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/ppt_deliver.ps1 -Action deliver -InputPptx "<out.pptx>" -OutDir "<delivery_dir>"
```

This produces:
1. `<name>_嵌入字体.pptx` — editable deck with TrueType fonts embedded (`EmbedTrueTypeFonts = True`) + automatic report of embedded vs non-embeddable fonts.
2. `<name>_图片版.pptx` — 2560×1440 (2K QHD) full-bleed image-slide deck guaranteed 100% layout-locked on any defense venue PC.
