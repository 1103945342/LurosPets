#!/usr/bin/env python3
"""Validate all pet packs in LurosPets (or specific pet IDs)."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from PIL import Image

from build_catalog import BUILTIN_ORDER, collect_pets, render_index_json

VALID_STATES = [
    "idle",
    "thinking",
    "typing",
    "happy",
    "sad",
    "sleeping",
    "tool_use",
    "waiting_tool",
    "needs_input",
    "retrying",
    "peek_left",
    "peek_right",
]
BUILTIN_SET = set(BUILTIN_ORDER)
ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,62}[a-z0-9]$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
ALLOWED_FILTERS = {"nearest", "linear"}
ALLOWED_FILENAMES = {"manifest.json", "preview.png", "LICENSE", "README.md"}
SUPPORTED_LANGUAGES = {
    "ar",
    "de",
    "en",
    "es",
    "fr",
    "it",
    "ja",
    "ko",
    "pt-BR",
    "ru",
    "vi",
    "zh-Hans",
    "zh-Hant",
}

MAX_IMAGE_BYTES = 2 * 1024 * 1024
MAX_PACK_BYTES = 10 * 1024 * 1024


def is_safe_filename(name: str) -> bool:
    if not name or len(name.encode("utf-8")) > 128 or name in {".", ".."}:
        return False
    if "/" in name or "\\" in name:
        return False
    return not any(ord(ch) < 32 or ord(ch) == 127 for ch in name)


def validate_pet(pet_dir: Path) -> tuple[list[str], dict]:
    errors: list[str] = []
    info: dict[str, object] = {"id": pet_dir.name, "states": 0, "total_bytes": 0}
    pet_id = pet_dir.name

    if ".." in pet_id or not ID_RE.match(pet_id):
        errors.append(f"{pet_id}: directory name must match {ID_RE.pattern} without '..'")

    if pet_id.startswith("builtin.") and pet_id not in BUILTIN_SET:
        errors.append(
            f"{pet_id}: 'builtin.*' prefix is reserved for {', '.join(BUILTIN_ORDER)}"
        )

    manifest_path = pet_dir / "manifest.json"
    if not manifest_path.is_file():
        errors.append(f"{pet_id}: missing manifest.json")
        return errors, info

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{pet_id}: invalid manifest.json ({exc})")
        return errors, info

    if not isinstance(manifest, dict):
        errors.append(f"{pet_id}: manifest.json must be a JSON object")
        return errors, info

    if manifest.get("id") != pet_id:
        errors.append(f"{pet_id}: manifest.id ({manifest.get('id')!r}) must match folder name")

    name = manifest.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append(f"{pet_id}: manifest.name must be a non-empty string")
    else:
        info["name"] = name

    version = manifest.get("version")
    if not isinstance(version, str) or not SEMVER_RE.match(version):
        errors.append(f"{pet_id}: manifest.version ({version!r}) must use semver MAJOR.MINOR.PATCH")
    else:
        info["version"] = version

    author = manifest.get("author")
    if not isinstance(author, str) or not author.strip():
        errors.append(f"{pet_id}: manifest.author must be a non-empty string")
    else:
        info["author"] = author

    desc = manifest.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errors.append(f"{pet_id}: manifest.description must be a non-empty string")

    for loc_field, max_len in [("localizedNames", 80), ("localizedDescriptions", 320)]:
        loc_map = manifest.get(loc_field)
        if loc_map is not None:
            if not isinstance(loc_map, dict):
                errors.append(f"{pet_id}: manifest.{loc_field} must be a JSON object")
            else:
                for lang, val in loc_map.items():
                    if lang not in SUPPORTED_LANGUAGES:
                        errors.append(
                            f"{pet_id}: manifest.{loc_field} has unsupported language key {lang!r}"
                        )
                    if not isinstance(val, str) or not val.strip() or len(val.strip()) > max_len:
                        errors.append(
                            f"{pet_id}: manifest.{loc_field}[{lang!r}] must be a non-empty string <= {max_len} chars"
                        )

    filt = manifest.get("filter")
    if filt is not None and filt not in ALLOWED_FILTERS:
        errors.append(f"{pet_id}: manifest.filter ({filt!r}) must be 'nearest' or 'linear'")

    default_fps = manifest.get("fps")
    if default_fps is not None and (not isinstance(default_fps, (int, float)) or not (1 <= default_fps <= 30)):
        errors.append(f"{pet_id}: manifest.fps ({default_fps!r}) must be within 1..30")

    default_fw = manifest.get("frameWidth")
    default_fh = manifest.get("frameHeight")
    for label, val in [("frameWidth", default_fw), ("frameHeight", default_fh)]:
        if val is not None and (not isinstance(val, int) or not (8 <= val <= 512)):
            errors.append(f"{pet_id}: manifest.{label} ({val!r}) must be an integer within 8..512")

    states = manifest.get("states")
    if not isinstance(states, dict) or not states:
        errors.append(f"{pet_id}: manifest.states must be a non-empty object")
        return errors, info

    if "idle" not in states:
        errors.append(f"{pet_id}: manifest.states must include required 'idle' state")

    if pet_id in BUILTIN_SET:
        missing_builtin = [s for s in VALID_STATES if s not in states]
        if missing_builtin:
            errors.append(
                f"{pet_id}: built-in hot-update must provide all 12 states; missing: {', '.join(missing_builtin)}"
            )

    referenced_sheets: set[str] = set()
    for state_key, spec in states.items():
        if state_key not in VALID_STATES:
            errors.append(f"{pet_id}: unknown state key {state_key!r} (allowed: {', '.join(VALID_STATES)})")
            continue
        if not isinstance(spec, dict):
            errors.append(f"{pet_id}: state {state_key!r} must be an object")
            continue
        sheet = spec.get("sheet")
        if not isinstance(sheet, str) or not is_safe_filename(sheet) or not sheet.lower().endswith(".png"):
            errors.append(f"{pet_id}: state {state_key!r} has invalid sheet filename {sheet!r} (must be flat .png)")
            continue
        referenced_sheets.add(sheet)

        sheet_path = pet_dir / sheet
        if not sheet_path.is_file():
            errors.append(f"{pet_id}: missing sheet file {sheet} referenced by {state_key!r}")
            continue

        file_bytes = sheet_path.stat().st_size
        if file_bytes > MAX_IMAGE_BYTES:
            errors.append(f"{pet_id}: {sheet} exceeds {MAX_IMAGE_BYTES // 1024} KB limit ({file_bytes} bytes)")

        sfps = spec.get("fps")
        if sfps is not None and (not isinstance(sfps, (int, float)) or not (1 <= sfps <= 30)):
            errors.append(f"{pet_id}: state {state_key!r} fps ({sfps!r}) must be within 1..30")

        sfw = spec.get("frameWidth", default_fw)
        sfh = spec.get("frameHeight", default_fh)
        try:
            with Image.open(sheet_path) as img:
                img.verify()
            with Image.open(sheet_path) as img:
                img_w, img_h = img.size
        except Exception as exc:
            errors.append(f"{pet_id}: unreadable PNG {sheet} ({exc})")
            continue

        fw = sfw if isinstance(sfw, int) else img_h
        fh = sfh if isinstance(sfh, int) else img_h
        if not (8 <= fw <= 512 and 8 <= fh <= 512):
            errors.append(f"{pet_id}: {sheet} resolved frame size {fw}x{fh} must be within 8..512")
            continue
        if img_h != fh:
            errors.append(f"{pet_id}: {sheet} height {img_h} must equal frameHeight {fh}")
        if img_w < fw or img_w % fw != 0:
            errors.append(f"{pet_id}: {sheet} width {img_w} must be a positive multiple of frameWidth {fw}")
        else:
            actual_frames = img_w // fw
            declared = spec.get("frames")
            if declared is not None:
                if not isinstance(declared, int) or not (1 <= declared <= 120):
                    errors.append(f"{pet_id}: state {state_key!r} frames ({declared!r}) must be 1..120")
                elif declared > actual_frames:
                    errors.append(
                        f"{pet_id}: state {state_key!r} declares {declared} frames, but {sheet} only has {actual_frames}"
                    )
            elif not (1 <= actual_frames <= 120):
                errors.append(f"{pet_id}: {sheet} frame count {actual_frames} must be within 1..120")

    preview_path = pet_dir / "preview.png"
    if not preview_path.is_file():
        errors.append(f"{pet_id}: missing preview.png")
    else:
        if preview_path.stat().st_size > MAX_IMAGE_BYTES:
            errors.append(f"{pet_id}: preview.png exceeds {MAX_IMAGE_BYTES // 1024} KB limit")
        try:
            with Image.open(preview_path) as pimg:
                pimg.verify()
            with Image.open(preview_path) as pimg:
                pw, ph = pimg.size
                if not (32 <= pw <= 512 and 32 <= ph <= 512):
                    errors.append(f"{pet_id}: preview.png dimensions {pw}x{ph} must be within 32..512")
        except Exception as exc:
            errors.append(f"{pet_id}: unreadable preview.png ({exc})")

    total_bytes = 0
    for item in pet_dir.iterdir():
        if item.is_symlink():
            errors.append(f"{pet_id}: symlinks are not allowed ({item.name})")
            continue
        if item.is_dir():
            errors.append(f"{pet_id}: subdirectories are not allowed inside a pet pack ({item.name}/)")
            continue
        total_bytes += item.stat().st_size
        if item.name in ALLOWED_FILENAMES or item.name in referenced_sheets:
            continue
        if item.name.lower().endswith(".png"):
            errors.append(f"{pet_id}: unreferenced PNG file {item.name} (remove unused files or add to manifest)")
        else:
            errors.append(f"{pet_id}: unexpected file {item.name}")

    if total_bytes > MAX_PACK_BYTES:
        errors.append(f"{pet_id}: total pack size {total_bytes} exceeds {MAX_PACK_BYTES} bytes")

    info["states"] = len(states)
    info["total_bytes"] = total_bytes
    return errors, info


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate LurosPets packs.")
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory",
    )
    parser.add_argument("--pet", action="append", default=[], help="Validate specific pet ID(s)")
    parser.add_argument("--check-index", action="store_true", help="Also verify index.json is in sync")
    parser.add_argument("--markdown-report", type=Path, help="Optional Markdown report output path")
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    pets_dir = repo_root / "pets"
    if not pets_dir.is_dir():
        print("error: pets/ directory not found", file=sys.stderr)
        return 1

    if args.pet:
        targets = [pets_dir / p for p in dict.fromkeys(args.pet)]
    else:
        targets = sorted(
            [p for p in pets_dir.iterdir() if p.is_dir() and not p.name.startswith(".")],
            key=lambda p: p.name,
        )

    all_errors: list[str] = []
    results: list[tuple[dict, list[str]]] = []

    for pet_dir in targets:
        if not pet_dir.is_dir():
            err = f"{pet_dir.name}: directory not found under pets/"
            all_errors.append(err)
            results.append(({"id": pet_dir.name, "name": "—", "version": "—", "states": 0, "total_bytes": 0}, [err]))
            continue
        errs, info = validate_pet(pet_dir)
        all_errors.extend(errs)
        results.append((info, errs))

    if args.check_index:
        expected = render_index_json(collect_pets(repo_root))
        index_path = repo_root / "index.json"
        actual = index_path.read_text(encoding="utf-8") if index_path.is_file() else ""
        if actual != expected:
            all_errors.append("index.json is out of sync; run `python3 scripts/build_catalog.py`")

    if args.markdown_report:
        lines = [
            "### LurosPets Validation Report",
            "",
            "| Pet ID | Name | Version | States | Size | Result |",
            "| --- | --- | :---: | :---: | :---: | :---: |",
        ]
        for info, errs in results:
            kb = f"{int(info.get('total_bytes', 0)) / 1024:.1f} KB"
            status = "✅ Pass" if not errs else f"❌ {len(errs)} error(s)"
            lines.append(
                f"| `{info['id']}` | {info.get('name', '—')} | `v{info.get('version', '—')}` | {info.get('states', 0)}/12 | {kb} | {status} |"
            )
        if all_errors:
            lines.append("")
            lines.append("#### Errors")
            for err in all_errors:
                lines.append(f"- {err}")
        else:
            lines.append("")
            lines.append("All checked pet packs are valid and ready for Luros hot-updating.")
        args.markdown_report.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if all_errors:
        for err in all_errors:
            print(f"error: {err}", file=sys.stderr)
        return 1

    print(f"ok: validated {len(results)} pet pack(s) with 0 errors")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
