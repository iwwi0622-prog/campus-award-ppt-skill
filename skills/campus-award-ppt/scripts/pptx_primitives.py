"""
pptx_primitives.py — Native OpenXML Gradient, Typography & Anti-AI-Slop Slide Primitives.

Directly overcomes two common AI-PPT limitations:
1. Auto-discovers installed artistic/editorial Chinese fonts on the host OS
   (never forces Microsoft YaHei across every role).
2. Generates 100% NATIVE EDITABLE PowerPoint OpenXML multi-stop translucent
   gradients (<a:gradFill>) for cards, feathered watercolor washes, and text!
"""
import os, struct, glob
from PIL import Image
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement

A_NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

# ==============================================================================
# 1. AUTOMATIC LOCAL CHINESE FONT DISCOVERY (NO HARDCODED 微软雅黑!)
# ==============================================================================
def _read_ttf_family_names(path):
    """Lightweight pure-Python TrueType/OpenType 'name' table reader (no fontTools required)."""
    names = set()
    try:
        with open(path, "rb") as f:
            header = f.read(12)
            if len(header) < 12:
                return names
            sfnt = header[:4]
            if sfnt == b"ttcf":
                # TTC collection: inspect first font offset
                num_fonts = struct.unpack(">I", header[8:12])[0]
                if num_fonts < 1:
                    return names
                off0 = struct.unpack(">I", f.read(4))[0]
                f.seek(off0)
                header = f.read(12)
            num_tables = struct.unpack(">H", header[4:6])[0]
            name_off = None
            for _ in range(num_tables):
                rec = f.read(16)
                if len(rec) < 16:
                    break
                tag, _, offset, length = struct.unpack(">4sIII", rec)
                if tag == b"name":
                    name_off = offset
                    break
            if name_off is None:
                return names
            f.seek(name_off)
            fmt, count, str_off = struct.unpack(">HHH", f.read(6))
            for _ in range(count):
                rec = f.read(12)
                if len(rec) < 12:
                    break
                pid, eid, lid, nid, length, offset = struct.unpack(">HHHHHH", rec)
                if nid in (1, 4, 16):  # Family / Full / Typographic family
                    pos = f.tell()
                    f.seek(name_off + str_off + offset)
                    raw = f.read(length)
                    f.seek(pos)
                    try:
                        if pid in (0, 3):
                            s = raw.decode("utf-16-be", errors="ignore").strip("\x00 ")
                        else:
                            s = raw.decode("latin1", errors="ignore").strip("\x00 ")
                        if s:
                            names.add(s)
                    except Exception:
                        pass
    except Exception:
        pass
    return names

def scan_installed_fonts():
    """Return a set of installed font family names across Windows/macOS/Linux standard folders."""
    dirs = [
        r"C:\Windows\Fonts",
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"),
        "/Library/Fonts",
        os.path.expanduser("~/Library/Fonts"),
        "/usr/share/fonts",
    ]
    found = set()
    for d in dirs:
        if not d or not os.path.isdir(d):
            continue
        for ext in ("*.ttf", "*.otf", "*.ttc", "*.TTF", "*.OTF", "*.TTC"):
            for p in glob.glob(os.path.join(d, ext)):
                found.update(_read_ttf_family_names(p))
    return found

def resolve_font_palette(preferred_overrides=None):
    """
    Auto-select a curated 7-role Chinese PROJECTION-CLEAR font palette from locally installed fonts.
    Deliberately prioritizes thick, bold, high-contrast strokes that stay razor-sharp on
    university auditorium projectors (avoiding hairline Songti / Light weights).
    Returns dict: {calli, calli_sub, serif_title, card_display, num_display, body, body_bold}.
    """
    installed = scan_installed_fonts()
    candidates = {
        "calli": [
            "庞门正道粗书体6.0", "字魂55号-龙吟手书", "方正盛世楷书简体",
            "演示流云楷", "华文行楷", "STXingkai", "华文楷体", "STKaiti",
        ],
        "calli_sub": [
            "方正盛世楷书简体", "方正粗金陵简体", "汉仪金陵美宋 W",
            "方正字迹-吕建德行楷繁体", "演示流云楷", "华文行楷", "楷体",
        ],
        "serif_title": [
            "方正粗金陵简体", "思源宋体 CN Bold", "汉仪金陵美宋 W",
            "阿里巴巴普惠体 2.0 85 Bold", "思源黑体 CN Bold", "冬青黑体简体中文 W6",
            "微软雅黑 Bold", "黑体",
        ],
        "card_display": [
            "方正粗金陵简体", "汉仪金陵美宋 W", "思源黑体 CN Bold",
            "阿里巴巴普惠体 2.0 85 Bold", "思源宋体 CN Bold", "黑体",
        ],
        "num_display": [
            "优设标题黑", "标小智无界黑", "阿里巴巴普惠体 2.0 105 Heavy",
            "思源黑体 CN Heavy", "站酷高端黑", "得意黑", "微软雅黑 Bold",
        ],
        "body": [
            "阿里巴巴普惠体 2.0 65 Medium", "思源黑体 CN Medium", "汉仪旗黑-65S",
            "苹方-简 中粗体", "微软雅黑", "Noto Sans SC",
        ],
        "body_bold": [
            "阿里巴巴普惠体 2.0 85 Bold", "思源黑体 CN Bold", "汉仪旗黑-75W",
            "冬青黑体简体中文 W6", "微软雅黑 Bold", "微软雅黑",
        ],
    }
    palette = {}
    for role, opts in candidates.items():
        if preferred_overrides and role in preferred_overrides:
            palette[role] = preferred_overrides[role]
            continue
        chosen = opts[-1]
        for name in opts:
            if name in installed:
                chosen = name
                break
        palette[role] = chosen
    return palette

# ==============================================================================
# 2. NATIVE OPENXML GRADIENTS (SHAPE, WASH, AND TEXT — 100% EDITABLE!)
# ==============================================================================
def _hex_str(rgb):
    if isinstance(rgb, str):
        return rgb.lstrip("#").upper()
    return f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"

def _build_grad_fill(stops, angle_deg=135.0):
    """
    Create an OpenXML <a:gradFill> element.
    stops: list of (pos_0_to_100, rgb_or_hex, alpha_pct_0_to_100)
    """
    gradFill = OxmlElement("a:gradFill")
    gradFill.set("rotWithShape", "1")
    gsLst = OxmlElement("a:gsLst")
    for pos_pct, col, alpha_pct in stops:
        gs = OxmlElement("a:gs")
        gs.set("pos", str(int(pos_pct * 1000)))
        srgb = OxmlElement("a:srgbClr")
        srgb.set("val", _hex_str(col))
        if alpha_pct is not None and alpha_pct < 100:
            al = OxmlElement("a:alpha")
            al.set("val", str(int(alpha_pct * 1000)))
            srgb.append(al)
        gs.append(srgb)
        gsLst.append(gs)
    gradFill.append(gsLst)
    lin = OxmlElement("a:lin")
    lin.set("ang", str(int((angle_deg % 360) * 60000)))
    lin.set("scaled", "1")
    gradFill.append(lin)
    return gradFill

def _replace_fill(parent_el, new_fill_el):
    for tag in ("noFill", "solidFill", "gradFill", "blipFill", "pattFill", "grpFill"):
        for old in list(parent_el.findall(A_NS + tag)):
            parent_el.remove(old)
    # Insert right after prstGeom / xfrm (before ln / effectLst) for strict OOXML schema order
    insert_idx = 0
    for i, child in enumerate(list(parent_el)):
        local = child.tag.split("}")[-1]
        if local in ("xfrm", "custGeom", "prstGeom"):
            insert_idx = i + 1
    parent_el.insert(insert_idx, new_fill_el)

def strip_effects(shape):
    spPr = shape._element.spPr
    for ef in list(spPr.findall(A_NS + "effectLst")):
        spPr.remove(ef)
    spPr.append(OxmlElement("a:effectLst"))
    shape.shadow.inherit = False

def add_photo_shadow(shape, blur_pt=7.0, dist_pt=2.4, alpha_pct=20, color_hex="17354A"):
    spPr = shape._element.spPr
    for ef in list(spPr.findall(A_NS + "effectLst")):
        spPr.remove(ef)
    efLst = OxmlElement("a:effectLst")
    shdw = OxmlElement("a:outerShdw")
    shdw.set("blurRad", str(int(blur_pt * 12700)))
    shdw.set("dist", str(int(dist_pt * 12700)))
    shdw.set("dir", "5400000")
    shdw.set("algn", "ctr")
    srgb = OxmlElement("a:srgbClr")
    srgb.set("val", color_hex)
    al = OxmlElement("a:alpha")
    al.set("val", str(int(alpha_pct * 1000)))
    srgb.append(al)
    shdw.append(srgb)
    efLst.append(shdw)
    spPr.append(efLst)
    shape.shadow.inherit = False

def add_gradient_card(slide, x, y, w, h, stops, angle_deg=135.0, border_rgb=None,
                      border_pt=1.0, radius=0.14, rot=0.0, shadow=False):
    """
    Create a native PowerPoint rounded card with multi-stop translucent OpenXML gradient fill!
    Example stops: [(0, "FFE8CE", 96), (100, "FFFFFF", 82)]
    """
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.adjustments[0] = radius
    _replace_fill(shp._element.spPr, _build_grad_fill(stops, angle_deg=angle_deg))
    if border_rgb is not None:
        shp.line.color.rgb = border_rgb if isinstance(border_rgb, RGBColor) else RGBColor.from_string(_hex_str(border_rgb))
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    if rot:
        shp.rotation = rot
    if shadow:
        add_photo_shadow(shp, blur_pt=6, dist_pt=2.0, alpha_pct=14)
    else:
        strip_effects(shp)
    return shp

def add_gradient_wash(slide, x, y, w, h, stops, angle_deg=90.0):
    """
    Create a borderless translucent watercolor gradient wash band (e.g. fading cleanly to 0% alpha!).
    Example: [(0, "D8EAF9", 72), (100, "F2F8FD", 45)] or [(0, "D8EAF9", 75), (100, "FFFFFF", 0)]
    """
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    _replace_fill(shp._element.spPr, _build_grad_fill(stops, angle_deg=angle_deg))
    shp.line.fill.background()
    strip_effects(shp)
    return shp

def add_gradient_text_run(paragraph, text, size_pt, font_name, stops, angle_deg=0.0, bold=False, text_shadow=False):
    """
    Insert a text run with NATIVE EDITABLE PowerPoint OpenXML gradient text fill (<a:rPr><a:gradFill>)!
    Optional text_shadow adds a clean dark-navy outerShdw for photo/cover legibility.
    """
    r = paragraph.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(size_pt)
    r.font.bold = bold
    rPr = r._r.get_or_add_rPr()
    for tag in ("noFill", "solidFill", "gradFill", "effectLst"):
        for old in list(rPr.findall(A_NS + tag)):
            rPr.remove(old)
    # Place gradFill (and optional effectLst) before latin/ea/cs font nodes per OOXML CT_TextCharacterProperties schema!
    grad = _build_grad_fill(stops, angle_deg=angle_deg)
    rPr.insert(0, grad)
    if text_shadow:
        efLst = OxmlElement("a:effectLst")
        shdw = OxmlElement("a:outerShdw")
        shdw.set("blurRad", str(int(5.5 * 12700)))
        shdw.set("dist", str(int(2.2 * 12700)))
        shdw.set("dir", "5400000")
        shdw.set("algn", "ctr")
        srgb = OxmlElement("a:srgbClr")
        srgb.set("val", "0B1F38")
        al = OxmlElement("a:alpha")
        al.set("val", "52000")
        srgb.append(al)
        shdw.append(srgb)
        efLst.append(shdw)
        rPr.insert(1, efLst)
    return r

def add_solid_alpha_rect(slide, x, y, w, h, rgb, alpha_pct=80):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = rgb if isinstance(rgb, RGBColor) else RGBColor.from_string(_hex_str(rgb))
    if alpha_pct < 100:
        srgb = shp._element.spPr.find(".//" + A_NS + "srgbClr")
        if srgb is not None:
            al = OxmlElement("a:alpha")
            al.set("val", str(int(alpha_pct * 1000)))
            srgb.append(al)
    shp.line.fill.background()
    strip_effects(shp)
    return shp

def add_dashed_quote_ribbon(slide, x, y, w, h, text, font_name, text_rgb, line_rgb, size=15.0):
    add_gradient_wash(slide, x, y, w, h, [(0, "FFFFFF", 65), (50, "E2F0FC", 72), (100, "FFFFFF", 65)], angle_deg=0.0)
    ln_shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y + h - 0.015), Inches(w), Inches(0.015))
    ln_shp.fill.background()
    ln_shp.line.color.rgb = line_rgb
    ln_shp.line.width = Pt(1.0)
    ln = ln_shp._element.spPr.find(A_NS + "ln")
    if ln is not None:
        prst = OxmlElement("a:prstDash")
        prst.set("val", "dash")
        ln.append(prst)
    strip_effects(ln_shp)
    return add_tb(slide, x + 0.10, y + 0.04, w - 0.20, h - 0.08, text, size=size,
                  color=text_rgb, font_name=font_name, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

def add_tb(slide, x, y, w, h, text="", size=14, bold=False, color=RGBColor(23, 53, 74),
           font_name="微软雅黑", align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.20):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.02); tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01); tf.margin_bottom = Inches(0.01)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = text
        r.font.name = font_name
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb

def add_runs(tf, segs, align=PP_ALIGN.LEFT, line_spacing=1.22, space_after=3, first=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.line_spacing = line_spacing
    p.space_after = Pt(space_after)
    for seg in segs:
        txt, sz, bld, col, fname = seg[0], seg[1], seg[2], seg[3], seg[4]
        if isinstance(col, list):
            # Gradient text stops!
            add_gradient_text_run(p, txt, sz, fname, stops=col, bold=bld)
        else:
            r = p.add_run()
            r.text = txt
            r.font.name = fname
            r.font.size = Pt(sz)
            r.font.bold = bld
            r.font.color.rgb = col
    return p

def add_pic_fit(slide, img_path, x, y, max_w, max_h, align_x="center", align_y="center", shadow=True, rot=0.0):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    if max_w / max_h > ratio:
        h = max_h; w = h * ratio
    else:
        w = max_w; h = w / ratio
    px = x + (max_w - w) / 2 if align_x == "center" else (x + max_w - w if align_x == "right" else x)
    py = y + (max_h - h) / 2 if align_y == "center" else (y + max_h - h if align_y == "bottom" else y)
    pic = slide.shapes.add_picture(img_path, Inches(px), Inches(py), width=Inches(w), height=Inches(h))
    if rot:
        pic.rotation = rot
    if shadow:
        add_photo_shadow(pic)
    return pic, px, py, w, h

def add_photo_with_caption(slide, img_path, x, y, w, h, caption, font_body="微软雅黑", cap_h=0.23, cap_size=9.5):
    pic = slide.shapes.add_picture(img_path, Inches(x), Inches(y), width=Inches(w), height=Inches(h))
    add_photo_shadow(pic)
    if caption:
        add_gradient_wash(slide, x + 0.02, y + h - cap_h - 0.02, w - 0.04, cap_h,
                          [(0, "143454", 78), (100, "204E7A", 72)], angle_deg=0.0)
        add_tb(slide, x + 0.03, y + h - cap_h - 0.02, w - 0.06, cap_h, caption,
               size=cap_size, color=RGBColor(255, 255, 255), font_name=font_body,
               align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    return pic
