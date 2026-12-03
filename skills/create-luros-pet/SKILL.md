---
name: create-luros-pet
description: Create a new custom desktop pet pack or hot-update a built-in pet (`builtin.cat`, `builtin.girl`, `builtin.pony`, `builtin.whale`) for Luros in the 1103945342/LurosPets repository. Use when designing pixel/illustrated sprite sheets, scaffolding `manifest.json`, validating packs, or preparing a PR for LurosPets.
---

# Creating & Updating Luros Desktop Pets

Use this skill whenever the user wants to:
1. **Add a brand-new community pet** to `LurosPets` (e.g. `pets/<author>.<pet>/`).
2. **Hot-update a built-in pet** (`builtin.cat`, `builtin.girl`, `builtin.pony`, `builtin.whale`) with refreshed animations or alternate art without waiting for an app release.

Luros fetches `index.json` directly from `https://raw.githubusercontent.com/1103945342/LurosPets/main/index.json` and hot-swaps `<DataRoot>/Pets/<id>/` live while keeping built-in C rendering as an offline fallback.

---

## 1. Directory & Naming Rules

Each pet lives in a **flat** folder under `pets/<id>/`:

```text
pets/
  <id>/
    manifest.json
    preview.png         # Square preview icon (recommended 128x128 PNG, nearest-scaled for pixel art)
    idle.png            # Horizontal sprite strip (required)
    thinking.png
    typing.png
    happy.png
    sad.png
    sleeping.png
    tool_use.png
    waiting_tool.png
    needs_input.png
    retrying.png
    peek_left.png
    peek_right.png
```

- **Custom pet IDs**: lowercase `a-z`, `0-9`, `.`, `_`, `-` (3–64 chars, no `..`, `/`, or whitespace). Recommended format: `<github_handle>.<pet_name>` or `community.<pet_name>`.
- **Built-in hot-update IDs**: `builtin.cat`, `builtin.girl`, `builtin.pony`, `builtin.whale`.
  - Any other `builtin.*` ID is rejected by validation.
  - When updating a built-in pet, you **must preserve all 12 states** and bump its semver `version` in `manifest.json` (e.g. `1.0.0` -> `1.0.1` or `1.1.0`).
- **No nested subdirectories**: `Luros`'s downloader verifies flat relative filenames (`manifest.json` and all `.png` sheets in the same folder).

---

## 2. The 12 Luros Pet States & Semantics

Luros drives the pet mood automatically from live `lurosd-session` and foreground events:

| State Key | Trigger in Luros | Visual Cue Guideline |
| --- | --- | --- |
| `idle` | No active conversation, or idle between turns | Breathing / blinking / tail wag (**required** fallback state) |
| `thinking` | Agent is reasoning before replying | Head tilt, animated `...` or thought bubbles |
| `typing` | **File-editing tools only** (`file_edit`, `file_write`, `file_create`) | Tiny keyboard + rapid paw/hand typing motion |
| `happy` | Streaming assistant text reply, or celebratory flash on task completion | Smiling eyes, sparkle / heart / joyful hop |
| `sad` | Turn failed with an error | Droopy pose + small animated tear / sweat drop |
| `sleeping` | Screen dim / prolonged idle / low-power resting | Closed eyes + rising `Zzz` |
| `tool_use` | Executing a single non-edit tool (bash, search, build, read) | Holding wrench / hammer / gear working motion |
| `waiting_tool` | Running multiple tools or waiting on long execution | Looking expectantly / spinning hourglass / tapping foot |
| `needs_input` | Agent paused waiting for user approval (`Approval Required`) | Alert bounce + `!` badge (triggers bright HUD badge) |
| `retrying` | Network drop or model retry (`Reconnecting…` / `Waiting for Network…`) | Dizzy / spinning / searching signal cues |
| `peek_left` | Docked against the **left** screen edge | Character tucked half off left edge peeking right (use `idle` edge pose) |
| `peek_right` | Docked against the **right** screen edge | Character tucked half off right edge peeking left (optional for community packs — Luros auto-mirrors `peek_left` if omitted) |

---

## 3. Sprite Sheet Specifications

- **Horizontal strips only**: `width = frameWidth * frameCount`, `height = frameHeight`.
- **Pixel art** (recommended): `frameWidth: 32`, `frameHeight: 32`, `"filter": "nearest"`, transparent RGBA PNG, lossless crisp pixels (no anti-aliasing). When `32x32` with `"filter": "nearest"`, Luros runs an exact integer/nearest crisp upscaler (`LPCopyPixelFrame`) for retina clarity at any HUD size (`32..144 pt`).
- **HD / Illustrated art**: Supported up to `512x512` per frame with `"filter": "linear"`, keeping `preview.png` at `128x128`–`256x256`.
- **Frame counts**: Recommended 4–8 frames per state (hard limits: `1..120` frames, single PNG `<= 2 MB`, whole pack `<= 10 MB`).
- **Frame rate**: Default `"fps": 8` (valid `1..30`). Luros dynamically scales mood tempo (e.g. `1.5x` for `typing`, `0.55x` for `sleeping`, `0.5x` for `waiting_tool` / `needs_input`).
- **Fallback chain**: Missing optional states in community packs fall back to `idle`; missing `peek_right` mirrors `peek_left`. Providing all 12 states yields the best experience.

See [references/manifest-schema.md](references/manifest-schema.md) for full field definitions.

---

## 4. Workflow

### Step 1: Scaffold or Locate the Pet Folder

For a **new pet**:
```bash
python3 skills/create-luros-pet/scripts/init_pet.py \
  --id <author>.<pet> \
  --name "<Display Name>" \
  --author "<Your Name>" \
  --description "<Short one-line description>" \
  --size 32 \
  --filter nearest
```

For a **built-in hot-update**:
Edit the PNG strips inside `pets/builtin.cat/`, `pets/builtin.girl/`, `pets/builtin.pony/`, or `pets/builtin.whale/` and increment `version` in its `manifest.json`.

### Step 2: Create or Edit the Sprite Strips

Ensure consistent baseline alignment across frames (feet/shadow aligned on the same `y` coordinate inside each `frameWidth x frameHeight` cell) so transitions between states never jitter.

Update `preview.png` (e.g. `128x128` nearest-scaled frame `0` of `idle.png`) so LurosPets's README gallery and Luros's store UI show the latest artwork.

For best localization in Luros (which supports 13 UI languages: `en`, `ar`, `de`, `es`, `fr`, `it`, `ja`, `ko`, `pt-BR`, `ru`, `vi`, `zh-Hans`, `zh-Hant`), populate `localizedNames` and `localizedDescriptions` in `manifest.json` alongside the English `name` and `description` fallbacks.

### Step 3: Inspect the Contact Sheet

```bash
python3 skills/create-luros-pet/scripts/preview_sheet.py pets/<id> /tmp/<id>-sheet.png --gif /tmp/<id>-idle.gif
```

Review the generated contact sheet over light & dark checkerboards to catch stray pixels, clipping, or misaligned frames.

### Step 4: Validate Strictly Before Opening a PR

```bash
python3 scripts/validate_pets.py --pet <id>
```

**Important for PR authors**: Do **not** manually edit root `index.json` or the `README.md` pet gallery table in your PR unless asked — GitHub Actions automatically validates your PR with animated contact-sheet previews and rebuilds `index.json` + `README.md` on merge into `main`. (You can preview what CI would generate via `python3 scripts/build_catalog.py --dry-run`.)
