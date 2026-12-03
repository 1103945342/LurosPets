#!/usr/bin/env python3
"""Render a visual contact-sheet PNG (and optional idle GIF) for a LurosPets pack."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw


def make_checker(w: int, h: int, cell: int = 8) -> Image.Image:
    bg = Image.new("RGBA", (w, h))
    px = bg.load()
    c1 = (232, 236, 242, 255)
    c2 = (210, 216, 226, 255)
    for y in range(h):
        for x in range(w):
            px[x, y] = c1 if ((x // cell) + (y // cell)) % 2 == 0 else c2
    return bg


def main() -> int:
    parser = argparse.ArgumentParser(description="Render contact sheet preview for a pet pack.")
    parser.add_argument("pet_dir", type=Path, help="Path to pets/<id> directory")
    parser.add_argument("output_png", type=Path, help="Output contact-sheet PNG path")
    parser.add_argument("--gif", type=Path, help="Optional animated idle GIF output path")
    parser.add_argument("--scale", type=int, default=2, help="Scale factor for frames (default: 2)")
    args = parser.parse_args()

    manifest_path = args.pet_dir / "manifest.json"
    if not manifest_path.is_file():
        print(f"error: missing {manifest_path}", file=sys.stderr)
        return 1
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    states = manifest.get("states", {})
    default_fw = manifest.get("frameWidth")
    default_fh = manifest.get("frameHeight")
    filt = manifest.get("filter", "nearest")
    resample = Image.NEAREST if filt == "nearest" else Image.BICUBIC

    rows = []
    max_row_w = 0
    for key, spec in states.items():
        sheet = Image.open(args.pet_dir / spec["sheet"]).convert("RGBA")
        fw = spec.get("frameWidth") or default_fw or sheet.height
        fh = spec.get("frameHeight") or default_fh or sheet.height
        count = spec.get("frames") or (sheet.width // fw)
        scaled_w = fw * args.scale
        scaled_h = fh * args.scale
        strip = sheet.crop((0, 0, count * fw, fh)).resize((count * scaled_w, scaled_h), resample)
        rows.append((key, strip, count, fw, fh, scaled_w, scaled_h))
        max_row_w = max(max_row_w, count * scaled_w)

    label_w = 136
    pad = 12
    row_gap = 8
    header_h = 40
    total_w = max(420, label_w + max_row_w + pad * 2)
    total_h = header_h + sum(r[6] + row_gap for r in rows) + pad

    canvas = Image.new("RGBA", (total_w, total_h), (24, 28, 36, 255))
    draw = ImageDraw.Draw(canvas)
    title = f"{manifest.get('name')} ({manifest.get('id')})  v{manifest.get('version')}  [{filt}]"
    draw.text((pad, 12), title, fill=(240, 244, 252, 255))

    y = header_h
    for key, strip, count, fw, fh, sw, sh in rows:
        draw.text((pad, y + max(0, sh // 2 - 6)), f"{key} ({count}f)", fill=(195, 206, 224, 255))
        checker = make_checker(strip.width, strip.height)
        checker.alpha_composite(strip)
        canvas.paste(checker, (label_w, y))
        for i in range(1, count):
            gx = label_w + i * sw
            draw.line([(gx, y), (gx, y + sh - 1)], fill=(120, 130, 150, 180), width=1)
        y += sh + row_gap

    args.output_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(args.output_png)

    if args.gif and "idle" in states:
        spec = states["idle"]
        sheet = Image.open(args.pet_dir / spec["sheet"]).convert("RGBA")
        fw = spec.get("frameWidth") or default_fw or sheet.height
        fh = spec.get("frameHeight") or default_fh or sheet.height
        count = spec.get("frames") or (sheet.width // fw)
        fps = spec.get("fps") or manifest.get("fps") or 8
        gif_frames = []
        for i in range(count):
            cell = sheet.crop((i * fw, 0, (i + 1) * fw, fh)).resize((fw * 3, fh * 3), resample)
            gif_frames.append(cell)
        if gif_frames:
            args.gif.parent.mkdir(parents=True, exist_ok=True)
            gif_frames[0].save(
                args.gif,
                save_all=True,
                append_images=gif_frames[1:],
                duration=int(1000 / max(1, fps)),
                loop=0,
                disposal=2,
            )

    print(f"Rendered contact sheet: {args.output_png}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
