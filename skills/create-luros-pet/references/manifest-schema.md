# `manifest.json` Schema Reference

File location: `pets/<id>/manifest.json`

Decoded in Luros by `PetPackManifest` (`Luros/PetHUD/PetPackStore.swift`) and `LPLoadExternalFrames` (`Luros/PetHUD/LPCharacter.m`).

```json
{
  "id": "community.slime",
  "name": "Mint Slime",
  "version": "1.0.0",
  "author": "Luros Community",
  "description": "Bouncy mint sprout slime sample pack.",
  "frameWidth": 32,
  "frameHeight": 32,
  "fps": 8,
  "filter": "nearest",
  "states": {
    "idle": { "sheet": "idle.png", "frames": 8 },
    "thinking": { "sheet": "thinking.png", "frames": 6 },
    "typing": { "sheet": "typing.png", "frames": 4, "fps": 10 },
    "happy": { "sheet": "happy.png", "frames": 6 },
    "sad": { "sheet": "sad.png", "frames": 6 },
    "sleeping": { "sheet": "sleeping.png", "frames": 6 },
    "tool_use": { "sheet": "tool_use.png", "frames": 6 },
    "waiting_tool": { "sheet": "waiting_tool.png", "frames": 6 },
    "needs_input": { "sheet": "needs_input.png", "frames": 6 },
    "retrying": { "sheet": "retrying.png", "frames": 6 },
    "peek_left": { "sheet": "peek_left.png", "frames": 6 },
    "peek_right": { "sheet": "peek_right.png", "frames": 6 }
  }
}
```

## Top-Level Fields

| Field | Type | Required | Notes |
| --- | --- | :---: | --- |
| `id` | string | Yes | Must exactly equal folder name under `pets/`. `builtin.*` only for the 4 official built-ins. |
| `name` | string | Yes | Default English display name shown in Settings ▸ Desktop Pet (fallback when `localizedNames` has no match). |
| `localizedNames` | object | No | Optional BCP-47 map of display names (`en`, `ar`, `de`, `es`, `fr`, `it`, `ja`, `ko`, `pt-BR`, `ru`, `vi`, `zh-Hans`, `zh-Hant`). |
| `version` | string | Yes | Semver `MAJOR.MINOR.PATCH`. Luros shows `Update available` whenever catalog `version != installed version`. |
| `author` | string | Yes | Creator name or handle. |
| `description` | string | Yes | Default English summary surfaced in `index.json` and the README gallery. |
| `localizedDescriptions` | object | No | Optional BCP-47 map of localized summaries using the same 13 language keys. |
| `frameWidth` | int | No | Default cell width (`8..512`, defaults to `imgHeight` in client if omitted). |
| `frameHeight` | int | No | Default cell height (`8..512`, defaults to `imgHeight` if omitted). |
| `fps` | number | No | Base playback FPS (`1..30`, defaults to user slider FPS in Luros). |
| `filter` | string | No | `"nearest"` (pixel art, default) or `"linear"` (smooth/HD art). |
| `states` | object | Yes | Map of state key -> `StateSpec`. Must contain `"idle"`. |

## `StateSpec` Fields

| Field | Type | Required | Notes |
| --- | --- | :---: | --- |
| `sheet` | string | Yes | Flat `.png` filename in the same folder (`idle.png`, etc.). No `/` or `..`. |
| `frames` | int | No | Explicit frame count (`1..120`). Defaults to `imageWidth / frameWidth`. |
| `fps` | number | No | State-specific override FPS (`1..30`). |
| `frameWidth` | int | No | State-specific frame width override. |
| `frameHeight` | int | No | State-specific frame height override. |

## Client Resolution & Fallback Behaviour

1. `Luros` checks `<DataRoot>/Pets/<avatarID>/manifest.json` **first**, even when `<avatarID>` starts with `builtin.`.
2. When docked on the right edge (`peek_right`), if `peek_right` is absent from `states`, `Luros` loads `peek_left` and mirrors every frame horizontally.
3. If any mood key is absent from `states`, `Luros` falls back to `idle`.
4. If an updated built-in pack is missing or deleted via swipe-left reset in Settings, `Luros` falls back to its built-in compiled artwork with zero restart required.
