#!/usr/bin/env python3
"""Generate index.json and refresh the README.md pet gallery from pets/*/manifest.json."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

BUILTIN_ORDER = [
    "builtin.cat",
    "builtin.girl",
    "builtin.pony",
    "builtin.whale",
]

GALLERY_START = "<!-- PET_GALLERY_START -->"
GALLERY_END = "<!-- PET_GALLERY_END -->"


def sort_key(pet_id: str) -> tuple[int, int, str]:
    if pet_id in BUILTIN_ORDER:
        return (0, BUILTIN_ORDER.index(pet_id), pet_id)
    return (1, 0, pet_id)


def collect_pets(repo_root: Path) -> list[dict]:
    pets_dir = repo_root / "pets"
    if not pets_dir.is_dir():
        return []

    entries: list[dict] = []
    for pet_dir in sorted(pets_dir.iterdir(), key=lambda p: sort_key(p.name)):
        if not pet_dir.is_dir() or pet_dir.name.startswith("."):
            continue
        manifest_path = pet_dir / "manifest.json"
        if not manifest_path.is_file():
            continue
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        pet_id = manifest["id"]
        preview_file = pet_dir / "preview.png"
        localized_names = manifest.get("localizedNames")
        localized_descs = manifest.get("localizedDescriptions")
        entry: dict[str, object] = {
            "id": pet_id,
            "name": manifest["name"],
            "localizedNames": (
                {k: localized_names[k] for k in sorted(localized_names)}
                if isinstance(localized_names, dict) and localized_names
                else None
            ),
            "version": manifest["version"],
            "author": manifest.get("author"),
            "description": manifest.get("description"),
            "localizedDescriptions": (
                {k: localized_descs[k] for k in sorted(localized_descs)}
                if isinstance(localized_descs, dict) and localized_descs
                else None
            ),
            "manifestPath": f"pets/{pet_id}/manifest.json",
            "previewPath": f"pets/{pet_id}/preview.png" if preview_file.is_file() else None,
        }
        # Omit null optional keys for clean JSON matching RemotePetCatalogEntry.
        entries.append({k: v for k, v in entry.items() if v is not None})

    entries.sort(key=lambda e: sort_key(str(e["id"])))
    return entries


def render_index_json(entries: list[dict]) -> str:
    return json.dumps({"pets": entries}, ensure_ascii=False, indent=2) + "\n"


def render_gallery_markdown(entries: list[dict]) -> str:
    if not entries:
        return "_No pets published yet._"
    lines = [
        "| Preview | Name | ID | Kind | Version | Author | Description |",
        "| :---: | --- | --- | :---: | :---: | --- | --- |",
    ]
    for e in entries:
        pet_id = str(e["id"])
        name = str(e["name"]).replace("|", "\\|")
        kind = "Built-in Hot Update" if pet_id.startswith("builtin.") else "Community"
        version = f"`v{e['version']}`"
        author = str(e.get("author") or "—").replace("|", "\\|")
        desc = str(e.get("description") or "—").replace("|", "\\|")
        preview_path = e.get("previewPath")
        if preview_path:
            preview_cell = f'<img src="{preview_path}" width="48" height="48" alt="{name}" />'
        else:
            preview_cell = "—"
        lines.append(
            f"| {preview_cell} | {name} | `{pet_id}` | {kind} | {version} | {author} | {desc} |"
        )
    return "\n".join(lines)


def update_readme_text(readme_text: str, gallery_md: str) -> str:
    if GALLERY_START not in readme_text or GALLERY_END not in readme_text:
        return readme_text
    before, rest = readme_text.split(GALLERY_START, 1)
    _, after = rest.split(GALLERY_END, 1)
    return f"{before}{GALLERY_START}\n{gallery_md}\n{GALLERY_END}{after}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Build LurosPets index.json and README gallery.")
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory",
    )
    parser.add_argument("--check", action="store_true", help="Exit non-zero if generated output differs")
    parser.add_argument("--dry-run", action="store_true", help="Print summary without writing files")
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    entries = collect_pets(repo_root)
    new_index = render_index_json(entries)

    index_path = repo_root / "index.json"
    readme_path = repo_root / "README.md"

    changed = []
    old_index = index_path.read_text(encoding="utf-8") if index_path.is_file() else ""
    if old_index != new_index:
        changed.append("index.json")

    new_readme = None
    if readme_path.is_file():
        old_readme = readme_path.read_text(encoding="utf-8")
        candidate_readme = update_readme_text(old_readme, render_gallery_markdown(entries))
        if candidate_readme != old_readme:
            new_readme = candidate_readme
            changed.append("README.md")

    if args.check:
        if changed:
            print(f"error: catalog files out of date: {', '.join(changed)}", file=sys.stderr)
            print("Run `python3 scripts/build_catalog.py` to update them.", file=sys.stderr)
            return 1
        print(f"ok: index.json matches {len(entries)} pet(s)")
        return 0

    if args.dry_run:
        print(f"dry-run: {len(entries)} pet(s) indexed; would update: {changed or ['none']}")
        return 0

    if "index.json" in changed or not index_path.is_file():
        index_path.write_text(new_index, encoding="utf-8")
    if new_readme is not None:
        readme_path.write_text(new_readme, encoding="utf-8")

    print(f"ok: wrote index.json with {len(entries)} pet(s); updated={changed or ['none']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
