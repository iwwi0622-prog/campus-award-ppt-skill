# Campus Award PPT Skill (`campus-award-ppt`)

An open-source AI Agent Skill + Python visual toolkit built specifically for **Chinese university award & defense presentations**（高校评比答辩 PPT：十佳班主任、先进班集体、国家奖学金、十佳大学生、活力团支部、团日活动等）.

## Why This Skill Exists

General-purpose PPT generators turn university defense decks into cold **SaaS/McKinsey dashboards**—walls of identical white rounded cards, generic monoline UI icons, robotic pill badges, deleted WeChat screenshots, and flat `Microsoft YaHei` text.

`campus-award-ppt` encodes real-world winning university defense craft into an executable Skill:

- **Zero AI-Slop Editorial Grammar**: Replaces rigid card grids with open watercolor washes, gently tilted pastel gradient tags, large staggered real WeChat screenshots, and expressive typography.
- **Native OpenXML Gradients (Editable in PowerPoint)**: Supports multi-stop translucent shape gradients (`<a:gradFill>`), feathered watercolor fade bands, and native gradient display text—all editable after export.
- **Projection-Clear Bold Chinese Font Discovery**: Automatically scans installed local **bold, high-contrast** calligraphy/serif/sans fonts (`方正粗金陵简体`, `阿里巴巴普惠体 65 Medium / 85 Bold`, `思源黑体 Medium/Bold`, `优设标题黑`, `庞门正道粗书体`, with open-source fallbacks)—avoiding both flat `微软雅黑` and thin hairline Songti that wash out on auditorium projectors.
- **Zero Filler Small Text**: Built for 3–5 minute live defenses where judges scan slides in 3 seconds—keeps metrics, awards, and authentic photos large and crisp while forbidding invented filler sentences.
- **Bundled Python Visual Processing CLI (`visual_kit.py`)**:
  - **Selective HSV Background Recolor**: Shifts green/mint templates to Mountain-Sea Blue / Campus Crimson while protecting red-brick campus gates, golden ginkgo, and skin tones.
  - **Feathered Landmark Extractor**: Extracts campus gates/emblems into soft blurred-edge transparent PNGs.
  - **Smooth Clipping-Mask Heart Collage**: Clips a seamless brickwork photo mosaic through a 4× anti-aliased parametric heart curve (no boxy square tiles!).
  - **Competition-Photo Mist Backdrop**: Turns 9 team/award group photos into a dreamy full-bleed background for the penultimate KPI summary slide.
- **Closed-Loop PowerPoint Visual QA & Safe Delivery**: Renders slides via PowerPoint COM for visual inspection, embeds TrueType fonts with automatic audit, and exports a 2K (2560×1440) image-only `.pptx` so venue computers never break layout or fonts.

## Repository Structure

```text
campus-award-ppt-skill/
├── README.md
├── requirements.txt
└── skills/
    └── campus-award-ppt/
        ├── SKILL.md                        # Agent Skill entrypoint
        ├── references/
        │   ├── anti-ai-slop.md             # Anti-AI-slop rules & campus policy safety
        │   ├── layout-archetypes.md        # 7 proven editorial slide archetypes
        │   └── font-and-color-guide.md     # Font discovery & OpenXML gradient guide
        └── scripts/
            ├── ppt_audit.py                # Inspect PPTX, extract media & contact sheet
            ├── visual_kit.py               # HSV recolor, feather crop, heart mask, backdrop
            ├── pptx_primitives.py          # Native OpenXML gradients, shadows & font palette
            └── ppt_deliver.ps1             # Render QA, font embedding & 2K image deck export
```

## Installation

### 1. Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Install as an Agent Skill (Antigravity / Compatible Agents)
Copy `skills/campus-award-ppt` into your workspace `.agents/skills/` or global `~/.gemini/config/skills/` directory.

## Quick CLI Examples

```bash
# 1. Audit an existing draft PPTX & generate a photo contact sheet
python skills/campus-award-ppt/scripts/ppt_audit.py inspect --input draft.pptx --out work/

# 2. Selectively recolor a mint-green campus watercolor background to Mountain-Sea Blue
python skills/campus-award-ppt/scripts/visual_kit.py recolor-bg --input bg_green.png --output bg_blue.png --hue 210

# 3. Generate a smooth clipping-mask heart photo collage (transparent PNG)
python skills/campus-award-ppt/scripts/visual_kit.py heart-collage --media-dir work/media --images "img1.jpg,img2.jpg,..." --output heart.png

# 4. Render slides for visual QA & export font-embedded + 2K image-only decks (Windows PowerPoint)
powershell -ExecutionPolicy Bypass -File skills/campus-award-ppt/scripts/ppt_deliver.ps1 -Action deliver -InputPptx final.pptx -OutDir dist/
```

## License

MIT
