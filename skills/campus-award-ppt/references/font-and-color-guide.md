# Font Discovery, Open-Source Pairing & Native OpenXML Gradient Guide

## 1. Projection-Clear Chinese Typographic System (拒绝细瘦字！)

Never hardcode flat `微软雅黑`, and **never use thin/hairline Songti (`方正清刻本悦宋简体`, `仿宋`, `细黑`, `Light`)** on auditorium defense slides. `scripts/pptx_primitives.py` provides `resolve_font_palette()`, which scans system fonts and picks thick, crisp, projector-legible fonts for each role:

| Role | Preferred Bold Local Fonts (if installed) | Free Open-Source Fallbacks (GitHub-safe) | Usage & Min Size |
| :--- | :--- | :--- | :--- |
| `calli` | `庞门正道粗书体6.0`, `字魂55号-龙吟手书`, `方正盛世楷书简体`, `华文行楷` | `江西拙楷`, `霞鹜臻楷`, `华文楷体` | Cover/closing hero title (`≥ 64pt`) or 1 focal phrase (`≥ 42pt`) |
| `serif_title` | `方正粗金陵简体`, `思源宋体 CN Bold`, `汉仪金陵美宋 W` | `思源宋体 CN Bold`, `阿里巴巴普惠体 2.0 85 Bold`, `思源黑体 CN Bold` | Slide titles (`34–38pt`), emphasized award names |
| `card_display` | `方正粗金陵简体`, `汉仪金陵美宋 W`, `思源黑体 CN Bold` | `阿里巴巴普惠体 2.0 85 Bold`, `思源宋体 CN Bold` | Tilted pastel tag labels (`18–34pt`), award tiers |
| `num_display` | `优设标题黑`, `标小智无界黑`, `阿里巴巴普惠体 2.0 105 Heavy` | `思源黑体 CN Heavy`, `得意黑 Smiley Sans`, `微软雅黑 Bold` | Oversized metrics (`80%+`, `60%`, `200+`, `≥ 32pt`) |
| `body` / `body_bold` | `阿里巴巴普惠体 2.0 65 Medium / 85 Bold`, `思源黑体 CN Medium / Bold`, `汉仪旗黑-65S / 75W` | `思源黑体 CN Medium / Bold`, `阿里巴巴普惠体 2.0`, `微软雅黑` | Short facts (`≥ 15pt`), crisp captions (`≥ 11–12pt`) |

## 2. Campus Color Themes (Strict 2 + 1 Discipline)

Always keep each slide anchored to **one dominant campus hue + luminous watercolor white + one restrained warm accent**:

1. **Mountain-Sea Blue (山海蓝 — Engineering / Ocean / Maritime / SJTU fresh)**:
   - Deep Ink `#17354A` · Primary Blue `#2168AE` · Soft Mist Wash `#D8EAF9` · Warm Apricot Accent `#D67018` / `#FFF2E4` · Soft Sage Echo `#5C8A42` / `#ECF5E4`
2. **Campus Crimson (交大红 / 复旦红 — Party / Youth League / Centennial)**:
   - Deep Ink `#3A1C1C` · Primary Crimson `#A62626` · Soft Rose-Ivory Wash `#FBF0EE` · Warm Gold Accent `#C68B2C` / `#FDF6E4`
3. **Academic Indigo (学术靛蓝 — Sci-Tech / Research / PhD Defense)**:
   - Deep Ink `#14233C` · Primary Indigo `#2C4F8C` · Cool Slate Wash `#E8EEF7` · Warm Ochre Accent `#D4952A` / `#FEF6E2`

## 3. Native OpenXML Gradient Recipes (Fully Editable in PowerPoint!)

Implemented directly in `scripts/pptx_primitives.py`:

- **Pastel Gradient Card (`add_gradient_card`)**: 2-stop diagonal linear `<a:gradFill>` from tinted pastel (95% opacity) to luminous near-white (80% opacity), paired with a matching soft hairline border. Recreates hand-crafted PowerPoint gradient cards with zero harsh flat-color feel.
- **Feathered Watercolor Wash (`add_gradient_wash`)**: Linear `<a:gradFill>` with per-stop `<a:alpha>` fading smoothly from `72%` → `42%` → `0%`, letting bottom bands or side panels dissolve seamlessly into the watercolor canvas.
- **Native Gradient Text (`add_gradient_text_run`)**: Writes `<a:gradFill>` directly inside `<a:rPr>` so titles and hero metrics render with true multi-stop color gradients (`#17354A` → `#2B74BF` or `#C95F14` → `#EEA036`) while staying 100% editable text in PowerPoint!
