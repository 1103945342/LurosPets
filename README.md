# LurosPets

**Official hot-updatable desktop pet catalog for [Luros](https://github.com/1103945342/Luros).**
**Luros 官方桌面宠物热更新仓库（支持内置宠物热更新与社区新增宠物）。**

- **Hot-update built-in pets** (`builtin.cat`, `builtin.girl`, `builtin.pony`, `builtin.whale`) with refreshed animations or new details — no Luros IPA/DEB rebuild needed.
- **Install brand-new community pets** with one tap from **Settings (设置) ▸ Desktop Pet** inside Luros.
- **AI-ready pet creation skill** bundled at [`skills/create-luros-pet`](skills/create-luros-pet/SKILL.md) + automated GitHub Actions PR checks & catalog builds.

---

## Pet Catalog / 宠物图鉴

<!-- PET_GALLERY_START -->
| Preview | Name | ID | Kind | Version | Author | Description |
| :---: | --- | --- | :---: | :---: | --- | --- |
| <img src="pets/builtin.cat/preview.png" width="48" height="48" alt="Tabby Cat" /> | Tabby Cat | `builtin.cat` | Built-in Hot Update | `v1.0.0` | Luros | Luros official Tabby Cat desktop pet (32x32 pixel art, 12 states). |
| <img src="pets/builtin.girl/preview.png" width="48" height="48" alt="Starlight Girl" /> | Starlight Girl | `builtin.girl` | Built-in Hot Update | `v1.0.0` | Luros | Luros official Starlight Girl desktop pet (32x32 pixel art, 12 states). |
| <img src="pets/builtin.pony/preview.png" width="48" height="48" alt="Rainbow Pony" /> | Rainbow Pony | `builtin.pony` | Built-in Hot Update | `v1.0.0` | Luros | Luros official Rainbow Pony desktop pet (32x32 pixel art, 12 states). |
| <img src="pets/builtin.whale/preview.png" width="48" height="48" alt="Blue Whale" /> | Blue Whale | `builtin.whale` | Built-in Hot Update | `v1.0.0` | Luros | Luros official Blue Whale desktop pet (32x32 pixel art, 12 states). |
| <img src="pets/community.astral_neko/preview.png" width="48" height="48" alt="Astral Neko" /> | Astral Neko | `community.astral_neko` | Community | `v1.0.0` | Luros Community | Chibi anime starry cat-girl with pastel blue-to-pink wavy hair, heterochromia eyes, and 12 animated states. |
| <img src="pets/community.claude/preview.png" width="48" height="48" alt="Claude-chan" /> | Claude-chan | `community.claude` | Community | `v1.0.0` | Luros Community | Warm terracotta-haired Victorian anime chibi girl with amber eyes, curved ahoge, and 12 animated states. |
| <img src="pets/community.deepseek/preview.png" width="48" height="48" alt="DeepSeek-chan" /> | DeepSeek-chan | `community.deepseek` | Community | `v1.0.0` | Luros Community | Deep-sea blue whale maid chibi anime girl with whale-fin ears, whale tail, and 12 animated states. |
| <img src="pets/community.deepseek_gown/preview.png" width="48" height="48" alt="DeepSeek Black Gown" /> | DeepSeek Black Gown | `community.deepseek_gown` | Community | `v1.0.0` | Luros Community | Painterly full-proportion deep-sea whale lady in black lace evening gown with true frame-by-frame 12-state animations. |
| <img src="pets/community.dino/preview.png" width="48" height="48" alt="Baby Dino" /> | Baby Dino | `community.dino` | Community | `v1.0.0` | Luros Community | Adorable chubby pixel baby dinosaur with pastel scales and 12 expressive states. |
| <img src="pets/community.slime/preview.png" width="48" height="48" alt="Mint Slime" /> | Mint Slime | `community.slime` | Community | `v1.0.0` | Luros Community | Bouncy mint sprout slime sample pack demonstrating custom 12-state Luros pets. |
<!-- PET_GALLERY_END -->

---

## Using in Luros / 在 Luros 中使用

1. Open **Luros ▸ Settings (设置) ▸ Desktop Pet**.
2. Tap **Check Official Pet Repository** under **Official Store · LurosPets**.
3. Tap any pet (either a built-in update or a new community pet) to download and activate it immediately without restarting Luros.
4. To revert a hot-updated built-in pet back to the compiled version inside Luros, or remove a community pack, **swipe left** on its row under **Installed Pets**.

---

## Create a Pet with AI Skill / 使用内置 Skill 快速制作宠物

This repository ships a ready-to-use Agent Skill at [`skills/create-luros-pet`](skills/create-luros-pet/SKILL.md) (compatible with Luros Agent, Antigravity, Claude Code, Codex, etc.).

Point your AI assistant to `skills/create-luros-pet/SKILL.md`, describe your character (or ask it to polish an existing `builtin.*` sprite sheet), and it will follow the exact 12-state animation contract (`idle`, `thinking`, `typing`, `happy`, `sad`, `sleeping`, `tool_use`, `waiting_tool`, `needs_input`, `retrying`, `peek_left`, `peek_right`), scaffold the files with `init_pet.py`, render contact sheets, and verify everything cleanly.

Quick local commands:

```bash
# 1. Scaffold a new pet
python3 skills/create-luros-pet/scripts/init_pet.py \
  --id yourname.fox \
  --name "Pixel Fox" \
  --author "YourName" \
  --description "A curious pixel fox that codes alongside you."

# 2. Preview all states on a contact sheet (+ idle GIF)
python3 skills/create-luros-pet/scripts/preview_sheet.py pets/yourname.fox /tmp/preview-sheet.png --gif /tmp/idle.gif

# 3. Validate before opening a PR
python3 scripts/validate_pets.py --pet yourname.fox
```

---

## Welcome PRs! / 欢迎提交 Pull Request

We warmly welcome community PRs for both:
- **New original / open-licensed pets** under `pets/<author>.<pet>/`
- **Polishes & updates to built-in pets** (`pets/builtin.cat/`, `builtin.girl/`, `builtin.pony/`, `builtin.whale/` — make sure to bump `version` in `manifest.json`)

**You only need to add or edit files inside `pets/<id>/`!**
Do not edit `index.json` or the `README.md` gallery table manually — our GitHub Actions workflows will:
1. Validate your `manifest.json`, sprite dimensions, file limits, and state keys on every PR (`validate-pr.yml`), upload contact-sheet previews as artifacts, and post a validation table comment on your PR.
2. Automatically rebuild `index.json` and refresh the `README.md` gallery right after your PR merges into `main` (`update-catalog.yml`).

Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening your PR.
