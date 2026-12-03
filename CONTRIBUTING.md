# Contributing to LurosPets / 贡献指南

Thank you for contributing pets or animation updates to **Luros**!

## What You Can Contribute

1. **Brand-new community pets**: Create a folder `pets/<author>.<pet>/` (for example `pets/alice.shiba/`).
2. **Hot-updates to built-in pets**: Update sprite sheets inside `pets/builtin.cat/`, `pets/builtin.girl/`, `pets/builtin.pony/`, or `pets/builtin.whale/`.
   - Built-in updates **must** keep all 12 states (`idle`, `thinking`, `typing`, `happy`, `sad`, `sleeping`, `tool_use`, `waiting_tool`, `needs_input`, `retrying`, `peek_left`, `peek_right`).
   - Built-in updates **must** increment `version` in `manifest.json` using semver (`MAJOR.MINOR.PATCH`), otherwise Luros clients will not see `"Update available"`.

## Naming & Asset Rules

- Folder & `manifest.json` `id` must match `^[a-z0-9][a-z0-9._-]{1,62}[a-z0-9]$` (no `..`).
- `builtin.*` IDs are strictly reserved for `builtin.cat`, `builtin.girl`, `builtin.pony`, and `builtin.whale`.
- All assets for one pet must live flat inside `pets/<id>/` (no nested subdirectories or symlinks):
  - `manifest.json`
  - `preview.png` (square `32..512`, `128x128` recommended)
  - `<state>.png` horizontal strips (`width = frameWidth * frameCount`, `height = frameHeight`, RGBA PNG)
- Keep each PNG `<= 2 MB` and total pack size `<= 10 MB`.
- Make sure your artwork is original or appropriately open-licensed (MIT / CC0 / CC-BY compatible) and does not infringe third-party copyrights. Include a `LICENSE` file inside `pets/<id>/` if you want to specify a pack-specific compatible license.

## Fast Creation with the Bundled Skill

Read [`skills/create-luros-pet/SKILL.md`](skills/create-luros-pet/SKILL.md) (or point your coding agent to it). It includes:
- `skills/create-luros-pet/scripts/init_pet.py` to scaffold a valid pack
- `skills/create-luros-pet/scripts/preview_sheet.py` to generate an inspection contact sheet and animated idle GIF
- Full documentation of all 12 Luros agent mood triggers and fallback rules

## Local Verification Before Opening a PR

Install `pillow` (`pip install pillow`) and run:

```bash
python3 scripts/validate_pets.py --pet <your-pet-id>
```

Please **do not manually commit edits to `index.json` or the `README.md` gallery table** in your PR — `Update Catalog` GitHub Action updates both automatically on merge to `main`, avoiding merge conflicts across concurrent PRs.
