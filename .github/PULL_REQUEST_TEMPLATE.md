## Pet Submission / Update

- **Action type**:
  - [ ] New community pet (`pets/<author>.<pet>/`)
  - [ ] Update to an existing community pet (version bumped)
  - [ ] Hot-update to a built-in pet (`builtin.cat` / `builtin.girl` / `builtin.pony` / `builtin.whale`, version bumped & all 12 states present)
- **Pet ID**: `<id>`
- **Display Name**: `<name>`
- **New Version**: `x.y.z`

## Checklist

- [ ] `manifest.json` passes `python3 scripts/validate_pets.py --pet <id>` locally
- [ ] `preview.png` and all state `.png` strips live directly inside `pets/<id>/` (no subdirectories)
- [ ] Artwork is original or compatible open-licensed (no copyrighted IP without permission)
- [ ] I did **not** manually modify `index.json` or the `README.md` gallery table (CI updates them on merge)

## Preview / Notes

<!-- Optionally drag & drop a GIF or contact sheet screenshot here -->
