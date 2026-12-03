#!/usr/bin/env python3
"""Scaffold a new LurosPets pack under pets/<id>/."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,62}[a-z0-9]$")

ALL_STATES = [
    ("idle", 8),
    ("thinking", 6),
    ("typing", 4),
    ("happy", 6),
    ("sad", 6),
    ("sleeping", 6),
    ("tool_use", 6),
    ("waiting_tool", 6),
    ("needs_input", 6),
    ("retrying", 6),
    ("peek_left", 6),
    ("peek_right", 6),
]


def draw_placeholder_frame(size: int, idx: int, accent: tuple[int, int, int, int]) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pad = max(3, size // 8)
    lift = -1 if idx % 2 == 1 else 0
    box = [pad, pad + lift + 2, size - pad - 1, size - pad - 1 + lift]
    d.rounded_rectangle(box, radius=max(3, size // 6), fill=accent, outline=(36, 42, 54, 255), width=max(1, size // 24))
    eye_y = pad + size // 3 + lift
    eye_r = max(1, size // 16)
    d.rectangle([size // 3 - eye_r, eye_y, size // 3 + eye_r, eye_y + eye_r * 2], fill=(36, 42, 54, 255))
    d.rectangle([2 * size // 3 - eye_r, eye_y, 2 * size // 3 + eye_r, eye_y + eye_r * 2], fill=(36, 42, 54, 255))
    return img


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize a new pet pack under pets/<id>/")
    parser.add_argument("--id", required=True, help="Unique pet ID (e.g. author.fox)")
    parser.add_argument("--name", required=True, help="Display name (e.g. 'Pixel Fox')")
    parser.add_argument("--author", required=True, help="Author handle or name")
    parser.add_argument("--description", required=True, help="One-line description")
    parser.add_argument("--size", type=int, default=32, help="Frame width & height (default: 32)")
    parser.add_argument("--filter", choices=["nearest", "linear"], default="nearest", help="Scaling filter")
    parser.add_argument("--fps", type=int, default=8, help="Default animation FPS (1..30)")
    parser.add_argument("--all-states", action="store_true", help="Create placeholder sheets for all 12 states instead of idle only")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[3])
    args = parser.parse_args()

    if args.id.startswith("builtin.") or ".." in args.id or not ID_RE.match(args.id):
        print(f"error: invalid community pet id {args.id!r}", file=sys.stderr)
        return 1
    if not (8 <= args.size <= 512):
        print("error: --size must be within 8..512", file=sys.stderr)
        return 1

    pet_dir = args.repo_root.resolve() / "pets" / args.id
    if pet_dir.exists():
        print(f"error: {pet_dir} already exists", file=sys.stderr)
        return 1

    pet_dir.mkdir(parents=True)
    target_states = ALL_STATES if args.all_states else [("idle", 4)]
    states_json: dict[str, dict] = {}

    for s_idx, (state, count) in enumerate(target_states):
        strip = Image.new("RGBA", (args.size * count, args.size), (0, 0, 0, 0))
        hue = ((s_idx * 37) % 160) + 80
        accent = (hue, 200, 185, 255)
        for f in range(count):
            frame = draw_placeholder_frame(args.size, f, accent)
            strip.paste(frame, (f * args.size, 0))
            if state == "idle" and f == 0:
                resample = Image.NEAREST if args.filter == "nearest" else Image.BICUBIC
                frame.resize((128, 128), resample).save(pet_dir / "preview.png")
        filename = f"{state}.png"
        strip.save(pet_dir / filename)
        states_json[state] = {"sheet": filename, "frames": count}

    manifest = {
        "id": args.id,
        "name": args.name,
        "localizedNames": {
            "en": args.name,
        },
        "version": "1.0.0",
        "author": args.author,
        "description": args.description,
        "localizedDescriptions": {
            "en": args.description,
        },
        "frameWidth": args.size,
        "frameHeight": args.size,
        "fps": args.fps,
        "filter": args.filter,
        "states": states_json,
    }
    (pet_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Created scaffold at {pet_dir} ({len(states_json)} state(s)). Replace placeholder PNGs and run scripts/validate_pets.py.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
