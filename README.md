# Anan · ChatGPT Pets

![Anan pretending to be asleep and sneaking a one-eye peek](animations/idle.gif)

[**Anan.png**](Anan.png) is the complete ChatGPT Pets v2 sprite sheet for **Anan**—a sweet, ultra-fluffy seal-bicolor Ragdoll doll who loves pretending to be asleep (while sneaking a one-eye peek), tearing around the house in wild zoomies, and pouncing on and bunny-kicking her fuzzy orange feathered carrot toy. Use this single file to create or restore Anan in ChatGPT Pets. The [animation reel](previews/Anan.gif), [pose map](previews/poses.png), [expressions banner](previews/Expressions.png) and [cursor preview](animations/look.gif) are for visual review only.

## ChatGPT Pets constraints

| Property | Required layout for new or replacement artwork |
| --- | --- |
| File | One static PNG or WebP with an alpha channel, at most 20 MiB (20,971,520 bytes) |
| Canvas | Exactly 1536 × 2288 px, 8 columns × 11 rows |
| Cell | Exactly 192 × 208 px, no gaps or outer margin between the grid and canvas |
| Frame order | Count rows and columns from 0 at the top left. Fill each row from left to right, starting at column 0. |
| Occupied cells | 57 animation frames plus 16 cursor directions, plus 1 resting pose at row 0, column 6 (`74` of `88` cells occupied). |
| Empty cells | Leave the other 14 cells fully transparent (`RGBA(0, 0, 0, 0)`). |

All sprites keep Anan, her dark seal-brown plume tail, fluffy white paws, and her feathered carrot toy strictly inside each cell with clear 4 px minimum margins, clear canvas corners, color-decontaminated anti-aliased edges, and `RGBA(0, 0, 0, 0)` across all transparent pixels.

## Anan's markings & personality

- **Asymmetric seal-bicolor face:** Rich dark seal-brown patch covering her right eye (viewer's left) and ear, paired with a snowy-white asymmetric blaze sweeping over her left eye (viewer's right)—preserved with true 3D directional continuity across both `running-right` vs. `running-left` and all 16 `look` angles.
- **Doll coat & features:** Pale ice-blue Ragdoll irises around glossy dilated pupils, bubblegum-pink nose and toe beans, cloud-white chest ruff and pantaloons, warm fawn back saddle, and a thick dark seal-brown bushy plume tail.
- **Signature habits & favorite toy:** Curled on the floor pretending to be fast asleep before cracking one icy-blue eye open to peek (`idle`), full house zoomies (`running-right` / `running-left`), dramatic Ragdoll flop (`failed`), and leaping for or bunny-kicking her fuzzy bright-orange **brown-feathered** carrot toy (`jumping` / `running`).

## Animation rows

| Row | Pets state | Frames | Anan | Preview holds (ms) |
| ---: | --- | ---: | --- | --- |
| 0 | [`idle`](animations/idle.gif) | 6 (+ resting at col 6) | Pretends to be asleep, twitches an ear, sneaks a one-eye peek, and squeezes it shut again | 300, 140, 160, 220, 130, 320 |
| 1 | [`running-right`](animations/running-right.gif) | 8 | Full house-zoomies gallop right (showing her dark seal-brown right-eye patch) | 7 × 105, 190 |
| 2 | [`running-left`](animations/running-left.gif) | 8 | Full house-zoomies gallop left (showing her snowy-white left-eye side) | 7 × 105, 190 |
| 3 | [`waving`](animations/waving.gif) | 4 | Sits like a fluffy princess and daintily waves her pink-beaned white paw | 3 × 140, 280 |
| 4 | [`jumping`](animations/jumping.gif) | 5 | Leaps `30 px` into the air to catch and hug her feathered orange carrot toy | 4 × 140, 280 |
| 5 | [`failed`](animations/failed.gif) | 8 | Goes limp in a dramatic sideways Ragdoll flop and pretends she meant to sleep there | 7 × 140, 260 |
| 6 | [`waiting`](animations/waiting.gif) | 6 | Stares up with huge round dilated doll eyes and lets out a sweet `"mew!"` | 5 × 150, 260 |
| 7 | [`running`](animations/running.gif) | 6 | Hugs and energetically bunny-kicks her fuzzy orange feathered carrot toy while work is in progress | 5 × 115, 210 |
| 8 | [`review`](animations/review.gif) | 6 | Daintily licks her fluffy white paw and tilts her head curiously | 5 × 150, 280 |

The [fake-sleep → feathered-carrot leap → fake-sleep preview](previews/idle-jump-idle.gif) shows the transition from her pretend nap into catching her carrot toy.

## Cursor directions

Rows 9 and 10 hold 16 individual clockwise `22.5°` head-turn poses starting at `0° up` while keeping her fluffy white chest ruff, planted front paws, and right-side dark plume tail anchored in place (`0 px` baseline drift, `1.88 px` paw-centroid span) with true 3D rotation of her asymmetric eye patch.

| Row | Column 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- |
| 9 | 0° up | 22.5° | 45° | 67.5° | 90° right | 112.5° | 135° | 157.5° |
| 10 | 180° down | 202.5° | 225° | 247.5° | 270° left | 292.5° | 315° | 337.5° |

## Automatic Setup with ChatGPT or Codex

If you send **`https://github.com/hr632/anan`** directly to **ChatGPT** (Work mode with the Pets connector) or **Codex**, the agent will read [**AGENTS.md**](AGENTS.md) and [**costumes/manifest.json**](costumes/manifest.json) to install Anan and configure automatic seasonal costume updates.

### Copy-paste prompt for ChatGPT / Codex
> Set up Anan from `https://github.com/hr632/anan` following `AGENTS.md`: install Anan as my active ChatGPT Pet, and set up the recurring scheduled task to check the repo for seasonal costumes and sprite updates.

### What the agent does automatically
1. **Installs Anan without duplicates:** Reads [`costumes/manifest.json`](costumes/manifest.json) to resolve today's active sheet (defaulting to [`Anan.png`](Anan.png), or an enabled seasonal costume matching today's `MM-DD` date), verifies the SHA-256, checks `list_pets`, runs `validate_pet_spritesheet` → `prepare_pet_upload` → `create_pet` (or `update_pet` if Anan already exists), and activates Anan via `select_pet`.
2. **Schedules weekly seasonal costume & repo syncs:** Creates a recurring **Scheduled Task / Codex Automation** (every Monday at `09:00` local time by default, or daily on request) that revisits `https://github.com/hr632/anan`, checks [`costumes/manifest.json`](costumes/manifest.json) against Anan's currently installed sprite sheet (`get_pet_download_link` SHA-256), skips quietly when unchanged, and calls `update_pet` on Anan's durable `pet_id` whenever a seasonal costume window begins or an updated `Anan.png` is pushed to `main`.

## Manual create or update

1. Download [**Anan.png**](Anan.png) (`https://raw.githubusercontent.com/hr632/anan/main/Anan.png`) and inspect the motion previews in `animations/` and `previews/`.
2. Validate the exact file with `scripts/validate_atlas.py` or the ChatGPT Pets connector's `validate_pet_spritesheet` (`valid: true`, `errors: []`).
3. Use `prepare_pet_upload` to transfer the validated bytes, then call `create_pet` (or `update_pet` with Anan's existing `pet_id` to keep her identity across updates and costumes).
4. Confirm Anan is selected in ChatGPT.

This copy of `Anan.png` is `2,542,162` bytes. Its SHA-256 is `c4fe8cef0dde94814f48eb44bd0feee2fb89b95a15a1cdae39e676c022f7b69c`.
