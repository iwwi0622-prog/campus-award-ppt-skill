#!/usr/bin/env python3
"""
ppt_audit.py — Inspect a source PPTX deck, extract all media, list used fonts,
and generate a labeled visual contact sheet for asset planning.
"""
import argparse, json, math, os, zipfile, xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageOps

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}

def inspect_pptx(input_path: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    extract_dir = os.path.join(out_dir, "extracted")
    os.makedirs(extract_dir, exist_ok=True)

    with zipfile.ZipFile(input_path, "r") as z:
        z.extractall(extract_dir)

    pres_xml = ET.parse(os.path.join(extract_dir, "ppt", "presentation.xml")).getroot()
    pres_rels = ET.parse(os.path.join(extract_dir, "ppt", "_rels", "presentation.xml.rels")).getroot()
    rel_map = {r.attrib["Id"]: r.attrib["Target"] for r in pres_rels.findall("rel:Relationship", NS)}

    sld_sz = pres_xml.find("p:sldSz", NS)
    width_in = round(int(sld_sz.attrib["cx"]) / 914400, 3)
    height_in = round(int(sld_sz.attrib["cy"]) / 914400, 3)

    fonts = set()
    slides_summary = []
    sld_id_lst = pres_xml.find("p:sldIdLst", NS)

    for idx, sld_id in enumerate(sld_id_lst.findall("p:sldId", NS), 1):
        rid = sld_id.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
        target = rel_map[rid]
        slide_path = os.path.join(extract_dir, "ppt", target.replace("/", os.sep))
        rels_path = os.path.join(os.path.dirname(slide_path), "_rels", os.path.basename(slide_path) + ".rels")
        s_rel_map = {}
        if os.path.exists(rels_path):
            s_rels = ET.parse(rels_path).getroot()
            s_rel_map = {r.attrib["Id"]: r.attrib["Target"] for r in s_rels.findall("rel:Relationship", NS)}

        root = ET.parse(slide_path).getroot()
        for el in root.iter():
            tf = el.attrib.get("typeface")
            if tf and not tf.startswith("+"):
                fonts.add(tf)

        texts = []
        for sp in root.findall(".//p:sp", NS):
            ps = []
            for p in sp.findall(".//a:p", NS):
                parts = [t.text for t in p.findall(".//a:t", NS) if t.text]
                if parts:
                    ps.append("".join(parts))
            if ps:
                texts.append(" / ".join(ps))

        pics = []
        for pic in root.findall(".//p:pic", NS):
            blip = pic.find(".//a:blip", NS)
            if blip is not None:
                emb = blip.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed", "")
                if emb in s_rel_map:
                    pics.append(os.path.basename(s_rel_map[emb]))

        slides_summary.append({
            "slide": idx,
            "file": target,
            "texts": texts,
            "images": pics,
        })

    # Build labeled visual contact sheet of extracted media
    media_dir = os.path.join(extract_dir, "ppt", "media")
    media_files = []
    if os.path.isdir(media_dir):
        for fn in sorted(os.listdir(media_dir), key=lambda x: (len(x), x)):
            if fn.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                media_files.append(fn)

    sheet_path = os.path.join(out_dir, "contact_sheet.jpg")
    if media_files:
        cols = 6
        tw, th = 220, 160
        rows = math.ceil(len(media_files) / cols)
        sheet = Image.new("RGB", (cols * tw, rows * (th + 24)), (242, 245, 249))
        draw = ImageDraw.Draw(sheet)
        for i, fn in enumerate(media_files):
            r, c = divmod(i, cols)
            x0, y0 = c * tw, r * (th + 24)
            try:
                im = ImageOps.exif_transpose(Image.open(os.path.join(media_dir, fn)))
                if im.mode == "RGBA":
                    bg = Image.new("RGB", im.size, (224, 234, 244))
                    bg.paste(im, mask=im.split()[3])
                    im = bg
                else:
                    im = im.convert("RGB")
                im.thumbnail((tw - 8, th - 8))
                sheet.paste(im, (x0 + (tw - im.width) // 2, y0 + (th - im.height) // 2))
            except Exception:
                draw.text((x0 + 12, y0 + 60), "ERR", fill=(200, 40, 40))
            draw.rectangle([x0, y0 + th, x0 + tw, y0 + th + 24], fill=(23, 53, 74))
            draw.text((x0 + 6, y0 + th + 4), fn, fill=(255, 255, 255))
        sheet.save(sheet_path, quality=86)

    audit = {
        "source": input_path,
        "slide_size_inches": [width_in, height_in],
        "slide_count": len(slides_summary),
        "fonts_used": sorted(fonts),
        "media_dir": media_dir,
        "media_count": len(media_files),
        "contact_sheet": sheet_path if media_files else None,
        "slides": slides_summary,
    }
    audit_json = os.path.join(out_dir, "audit.json")
    with open(audit_json, "w", encoding="utf-8") as f:
        json.dump(audit, f, ensure_ascii=False, indent=2)

    print(f"Audit complete: {len(slides_summary)} slides, {len(media_files)} media images -> {audit_json}")

def main():
    ap = argparse.ArgumentParser(description="Audit and extract assets from a source PPTX.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_in = sub.add_parser("inspect", help="Unpack PPTX, write audit.json & contact_sheet.jpg")
    p_in.add_argument("--input", required=True, help="Path to source .pptx")
    p_in.add_argument("--out", required=True, help="Output working directory")
    args = ap.parse_args()
    if args.cmd == "inspect":
        inspect_pptx(args.input, args.out)

if __name__ == "__main__":
    main()
