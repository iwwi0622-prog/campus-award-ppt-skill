#!/usr/bin/env python3
"""
visual_kit.py — Photographic & watercolor visual processing CLI for campus-award-ppt.
Subcommands:
  recolor-bg     Selectively shift green/mint watercolor backgrounds to target hue (protecting brick/gold/skin)
  feather-crop   Extract a campus landmark (e.g. gate) with soft blurred transparent edges
  heart-collage  Generate a seamless brickwork photo collage clipped through a smooth 4x heart curve
  comp-backdrop  Create a full-bleed 3x3 misty competition photo backdrop for penultimate summary slides
  prep-photo     Smart-crop editorial photo with clean white photographic border
  prep-chat      Preserve full uncropped WeChat/chat screenshot with clean white border
"""
import argparse, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / max(e1 - e0, 1e-6), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def rgb_to_hsv(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    cmax = np.max(rgb, axis=-1)
    cmin = np.min(rgb, axis=-1)
    delta = cmax - cmin
    h = np.zeros_like(cmax)
    mask = delta > 1e-6
    rm = mask & (cmax == r)
    gm = mask & (cmax == g)
    bm = mask & (cmax == b)
    h[rm] = 60.0 * (((g[rm] - b[rm]) / delta[rm]) % 6.0)
    h[gm] = 60.0 * (((b[gm] - r[gm]) / delta[gm]) + 2.0)
    h[bm] = 60.0 * (((r[bm] - g[bm]) / delta[bm]) + 4.0)
    s = np.where(cmax > 1e-6, delta / np.maximum(cmax, 1e-6), 0.0)
    return h, s, cmax

def hsv_to_rgb(h, s, v):
    h = np.mod(h, 360.0)
    c = v * s
    x = c * (1.0 - np.abs(np.mod(h / 60.0, 2.0) - 1.0))
    m = v - c
    rgb = np.zeros(h.shape + (3,), dtype=np.float32)
    for lo, hi, vals in [
        (0, 60, (c, x, 0)), (60, 120, (x, c, 0)), (120, 180, (0, c, x)),
        (180, 240, (0, x, c)), (240, 300, (x, 0, c)), (300, 360, (c, 0, x)),
    ]:
        mask = (h >= lo) & (h < hi)
        for ci, comp in enumerate(vals):
            rgb[..., ci] = np.where(mask, (comp + m) if isinstance(comp, np.ndarray) else m, rgb[..., ci])
    return np.clip(rgb, 0.0, 1.0)

def cmd_recolor_bg(args):
    im = Image.open(args.input).convert("RGB")
    if args.width and args.height:
        im = im.resize((args.width, args.height), Image.Resampling.LANCZOS)
    arr = np.asarray(im, dtype=np.float32) / 255.0
    h, s, v = rgb_to_hsv(arr)

    # Shift ONLY green/mint/cyan spectrum [74..205], protecting red brick & golden ginkgo!
    green_mask = smoothstep(74.0, 102.0, h) * (1.0 - smoothstep(192.0, 212.0, h))
    chroma_mask = smoothstep(0.035, 0.10, s)
    w_shift = green_mask * chroma_mask

    t_h = np.clip((h - 105.0) / 85.0, 0.0, 1.0)
    target_sky = float(args.hue)
    target_bush = float(args.hue) + 5.0
    mapped_hue = target_bush * (1.0 - t_h) + target_sky * t_h

    nh = h * (1.0 - w_shift) + mapped_hue * w_shift
    ns = s * (1.0 - w_shift) + np.clip(s * float(args.sat_scale), 0.0, 1.0) * w_shift
    nv = v * (1.0 - 0.03 * w_shift)
    out_rgb = hsv_to_rgb(nh, ns, nv)

    # Gently neutralize warm yellow paper bias into crisp cool-white paper while preserving grid texture
    paper_mask = smoothstep(0.88, 0.95, v) * (1.0 - smoothstep(0.04, 0.11, s))
    lum = (out_rgb[..., 0] * 0.299 + out_rgb[..., 1] * 0.587 + out_rgb[..., 2] * 0.114)[..., None]
    cool_paper = np.clip(lum * np.array([0.986, 0.996, 1.012], dtype=np.float32), 0.0, 1.0)
    out_rgb = out_rgb * (1.0 - paper_mask[..., None] * 0.78) + cool_paper * (paper_mask[..., None] * 0.78)

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    Image.fromarray(np.clip(out_rgb * 255.0, 0, 255).astype(np.uint8), "RGB").save(args.output, optimize=True)
    print(f"Recolored background saved -> {args.output}")

def smart_crop_fill(img_path, w, h, focus_y=0.38):
    im = ImageOps.exif_transpose(Image.open(img_path)).convert("RGB")
    sw, sh = im.size
    tr, sr = w / h, sw / sh
    if sr > tr:
        nw = int(sh * tr); x0 = (sw - nw) // 2
        im = im.crop((x0, 0, x0 + nw, sh))
    else:
        nh = int(sw / tr); y0 = int((sh - nh) * focus_y)
        im = im.crop((0, y0, sw, y0 + nh))
    return im.resize((w, h), Image.Resampling.LANCZOS)

def cmd_heart_collage(args):
    names = [s.strip() for s in args.images.split(",") if s.strip()]
    if len(names) < 12:
        raise SystemExit("heart-collage requires at least 12 image filenames.")
    CW, CH = 1800, 1620
    mosaic = Image.new("RGB", (CW, CH), (255, 255, 255))
    seam = 6
    row_counts = [4, 4, 5, 4, 3]
    row_heights = [340, 340, 340, 300, 300]

    idx = 0
    cur_y = 0
    for rh, n in zip(row_heights, row_counts):
        cell_w = (CW - seam * (n - 1)) // n
        for ci in range(n):
            fname = names[idx % len(names)]
            idx += 1
            x0 = ci * (cell_w + seam)
            wt = (CW - x0) if ci == n - 1 else cell_w
            tile = smart_crop_fill(os.path.join(args.media_dir, fname), wt, rh - seam, focus_y=0.36)
            mosaic.paste(tile, (x0, cur_y))
        cur_y += rh

    ss = 2
    MW, MH = CW * ss, CH * ss
    ts = np.linspace(0, 2 * math.pi, 1200)
    hx = 16.0 * np.sin(ts) ** 3
    hy = -(13.0 * np.cos(ts) - 5.0 * np.cos(2 * ts) - 2.0 * np.cos(3 * ts) - np.cos(4 * ts))
    margin = 65 * ss
    scale = min((MW - 2 * margin) / (hx.max() - hx.min()), (MH - 2 * margin) / (hy.max() - hy.min()))
    px = (hx - (hx.min() + hx.max()) / 2.0) * scale + MW / 2.0
    py = (hy - (hy.min() + hy.max()) / 2.0) * scale + MH / 2.0

    mask_hi = Image.new("L", (MW, MH), 0)
    ImageDraw.Draw(mask_hi).polygon(list(zip(px.tolist(), py.tolist())), fill=255)
    rim_scale = scale * 1.018
    rx = (hx - (hx.min() + hx.max()) / 2.0) * rim_scale + MW / 2.0
    ry = (hy - (hy.min() + hy.max()) / 2.0) * rim_scale + MH / 2.0
    rim_hi = Image.new("L", (MW, MH), 0)
    ImageDraw.Draw(rim_hi).polygon(list(zip(rx.tolist(), ry.tolist())), fill=255)

    mask = mask_hi.resize((CW, CH), Image.Resampling.LANCZOS)
    rim_mask = rim_hi.resize((CW, CH), Image.Resampling.LANCZOS)

    shdw_mask = rim_mask.filter(ImageFilter.GaussianBlur(radius=20))
    shdw_arr = np.zeros((CH, CW, 4), dtype=np.uint8)
    shdw_arr[:, :, :3] = (28, 74, 122)
    shdw_arr[:, :, 3] = np.clip(np.asarray(shdw_mask, dtype=np.float32) * 0.28, 0, 255).astype(np.uint8)
    canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    canvas.alpha_composite(Image.fromarray(shdw_arr, "RGBA"), dest=(0, 12))

    white_rim = Image.new("RGBA", (CW, CH), (255, 255, 255, 255))
    white_rim.putalpha(rim_mask)
    canvas = Image.alpha_composite(canvas, white_rim)

    photo_rgba = mosaic.convert("RGBA")
    photo_rgba.putalpha(mask)
    canvas = Image.alpha_composite(canvas, photo_rgba)

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    canvas.save(args.output, optimize=True)
    print(f"Smooth heart clipping-mask collage saved -> {args.output}")

def cmd_comp_backdrop(args):
    names = [s.strip() for s in args.images.split(",") if s.strip()]
    W, H = 2000, 1125
    wc_base = Image.open(args.bg).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    gy0, gy1 = 125, 1085
    GH = gy1 - gy0
    grid = Image.new("RGB", (W, GH), (235, 244, 252))
    cw, ch = W // 3, GH // 3
    for i in range(9):
        r, c = divmod(i, 3)
        x0, y0 = c * cw, r * ch
        tw = (W - x0) if c == 2 else cw
        th = (GH - y0) if r == 2 else ch
        tile = smart_crop_fill(os.path.join(args.media_dir, names[i % len(names)]), tw, th, focus_y=0.42)
        grid.paste(tile, (x0, y0))

    arr = np.asarray(grid, dtype=np.float32)
    lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2])[..., None]
    muted = arr * 0.45 + lum * 0.55
    mist = np.array([238.0, 246.0, 253.0], dtype=np.float32)
    washed = muted * 0.28 + mist * 0.72

    yy = np.linspace(0, 1, GH)[:, None]
    v_alpha = (np.clip(yy / 0.08, 0, 1) * np.clip((1 - yy) / 0.08, 0, 1) * 255.0).astype(np.uint8)
    rgba_grid = np.zeros((GH, W, 4), dtype=np.uint8)
    rgba_grid[:, :, :3] = np.clip(washed, 0, 255).astype(np.uint8)
    rgba_grid[:, :, 3] = np.broadcast_to(v_alpha, (GH, W))

    comp_bg = wc_base.copy()
    comp_bg.alpha_composite(Image.fromarray(rgba_grid, "RGBA"), dest=(0, gy0))

    # Preserve crisp top-right campus landmark & bottom wave trim
    gate = wc_base.crop((1150, 0, W, 245))
    g_arr = np.asarray(gate, dtype=np.float32)
    g_arr[:, :, 3] = np.clip((1 - np.linspace(0, 1, 245)[:, None]) / 0.25, 0, 1) * 255.0
    comp_bg.alpha_composite(Image.fromarray(g_arr.astype(np.uint8), "RGBA"), dest=(1150, 0))

    bot = wc_base.crop((0, H - 95, W, H))
    b_arr = np.asarray(bot, dtype=np.float32)
    b_arr[:, :, 3] = np.clip(np.linspace(0, 1, 95)[:, None] / 0.35, 0, 1) * 255.0
    comp_bg.alpha_composite(Image.fromarray(b_arr.astype(np.uint8), "RGBA"), dest=(0, H - 95))

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    comp_bg.convert("RGB").save(args.output, quality=92)
    print(f"Competition photo backdrop saved -> {args.output}")

def cmd_prep_photo(args):
    b = args.border
    tile = smart_crop_fill(args.input, args.width - 2 * b, args.height - 2 * b, focus_y=args.focus_y)
    out = Image.new("RGB", (args.width, args.height), (255, 255, 255))
    out.paste(tile, (b, b))
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    out.save(args.output, quality=92)
    print(f"Prepared photo -> {args.output}")

def cmd_prep_chat(args):
    im = ImageOps.exif_transpose(Image.open(args.input)).convert("RGB")
    sw, sh = im.size
    sc = min(1.0, args.max_height / sh)
    nw, nh = max(1, int(sw * sc)), max(1, int(sh * sc))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    b = args.border
    out = Image.new("RGB", (nw + 2 * b, nh + 2 * b), (255, 255, 255))
    out.paste(im, (b, b))
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    out.save(args.output, quality=92)
    print(f"Prepared chat screenshot -> {args.output}")

def main():
    ap = argparse.ArgumentParser(description="Visual processing toolkit for campus-award-ppt.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("recolor-bg")
    p1.add_argument("--input", required=True)
    p1.add_argument("--output", required=True)
    p1.add_argument("--hue", type=float, default=210.0, help="Target sky hue in degrees (210=Mountain-Sea Blue)")
    p1.add_argument("--sat-scale", type=float, default=1.05)
    p1.add_argument("--width", type=int, default=2000)
    p1.add_argument("--height", type=int, default=1125)

    p2 = sub.add_parser("heart-collage")
    p2.add_argument("--media-dir", required=True)
    p2.add_argument("--images", required=True, help="Comma-separated filenames in media-dir")
    p2.add_argument("--output", required=True)

    p3 = sub.add_parser("comp-backdrop")
    p3.add_argument("--bg", required=True, help="Base recolored watercolor background")
    p3.add_argument("--media-dir", required=True)
    p3.add_argument("--images", required=True, help="Comma-separated 9 competition photo filenames")
    p3.add_argument("--output", required=True)

    p4 = sub.add_parser("prep-photo")
    p4.add_argument("--input", required=True)
    p4.add_argument("--output", required=True)
    p4.add_argument("--width", type=int, required=True)
    p4.add_argument("--height", type=int, required=True)
    p4.add_argument("--focus-y", type=float, default=0.38)
    p4.add_argument("--border", type=int, default=4)

    p5 = sub.add_parser("prep-chat")
    p5.add_argument("--input", required=True)
    p5.add_argument("--output", required=True)
    p5.add_argument("--max-height", type=int, default=560)
    p5.add_argument("--border", type=int, default=4)

    args = ap.parse_args()
    {
        "recolor-bg": cmd_recolor_bg,
        "heart-collage": cmd_heart_collage,
        "comp-backdrop": cmd_comp_backdrop,
        "prep-photo": cmd_prep_photo,
        "prep-chat": cmd_prep_chat,
    }[args.cmd](args)

if __name__ == "__main__":
    main()
