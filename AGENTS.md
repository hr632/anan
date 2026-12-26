# AGENTS.md · Anan ChatGPT Pet Onboarding & Seasonal Sync

When a user shares `https://github.com/hr632/anan` with **ChatGPT** or **Codex**, follow this runbook to install Anan in **ChatGPT Pets** (`work-pets`) and set up the recurring scheduled routine that checks this repository for upstream sprite updates and seasonal costumes.

---

## 1. Initial Setup (When a User Shares This Repo URL)

1. **Resolve the active sprite sheet from `costumes/manifest.json`:**
   - Read [`costumes/manifest.json`](costumes/manifest.json) locally (if cloned in a Codex workspace) or fetch `https://raw.githubusercontent.com/hr632/anan/main/costumes/manifest.json`.
   - Select the target costume entry in priority order:
     1. If `override_costume_id` is non-null and matches an entry with `"enabled": true`, use that entry.
     2. Otherwise, check `seasons` for an entry with `"enabled": true` whose `[start_mmdd, end_mmdd]` range includes today's local `MM-DD` date (handle year-wrap windows where `start_mmdd > end_mmdd`, such as `"12-01"` to `"01-05"`).
     3. Otherwise, fall back to `default` (`Anan.png`).
2. **Fetch and verify the exact PNG bytes:**
   - Download `https://raw.githubusercontent.com/hr632/anan/main/<entry.path>` (or read `<entry.path>` from the clean `main` checkout).
   - Verify the file's SHA-256 matches `<entry.sha256>` when specified.
3. **Check whether Anan is already installed (`list_pets`):**
   - Page through `list_pets` completely before creating anything so you **never create a duplicate Anan**.
   - Look for an existing custom pet (`is_custom: true`) named `"Anan"` (or a `pet_id` supplied by the user).
4. **Validate and upload (`work-pets` contract):**
   - Call `validate_pet_spritesheet` on the local PNG file. Proceed **only** when `valid` is `true` and `errors` is empty.
   - If Anan **does not exist yet**:
     - Call `prepare_pet_upload` for the exact validated bytes, transfer the bytes once using the returned short-lived session, and call `create_pet` with:
       - `name`: `"Anan"`
       - `description`: `<entry.description>`
       - `upload_session_id`: `upload.upload_session_id`
     - Record the returned `pet.id` as Anan's durable identity.
     - Call `select_pet` to make Anan the active pet (unless the user asked not to switch their active pet), then confirm via `list_pets` that `pet.id` appears and is active.
   - If Anan **already exists**:
     - Call `get_pet_download_link` for Anan's `pet_id`, fetch the currently stored bytes before the link expires, and compare its SHA-256 against the target PNG's SHA-256.
     - If the SHA-256 already matches, skip upload and report that Anan is already wearing `<entry.label>`.
     - If it differs, call `prepare_pet_upload`, transfer the validated bytes, and call `update_pet` with Anan's existing `pet_id` and `updates: { upload_session_id: upload.upload_session_id, description: <entry.description> }`. Confirm the returned `pet.id` matches and verify via `list_pets`.
5. **Set up the Scheduled Seasonal Costume & Repo Sync Routine (Section 2 below):**
   - Immediately after installing or syncing Anan, create (or confirm the user's preferred schedule/timezone and create) a recurring **Scheduled Task / Codex Automation** using the specification in Section 2 so Anan automatically puts on seasonal costumes and receives future sprite improvements published to `https://github.com/hr632/anan`.

---

## 2. Scheduled Routine: Seasonal Costumes & Upstream Repo Updates

Create a recurring **ChatGPT Scheduled Task** or **Codex Automation** with the following configuration:

- **Name:** `Anan Seasonal Costume & Repo Sync`
- **Recommended schedule:** Weekly on Mondays at `09:00` in the user's local timezone (`0 9 * * 1`), or daily at `09:00` (`0 9 * * *`) if the user wants same-day holiday/birthday costume transitions.
- **Repository / source:** `https://github.com/hr632/anan` (branch `main`).
- **Self-contained scheduled prompt** (embed Anan's resolved `<PET_ID>` when creating the schedule so future runs always target the exact pet):

```text
Scheduled Anan ChatGPT Pet sync from https://github.com/hr632/anan:
1. Fetch https://raw.githubusercontent.com/hr632/anan/main/costumes/manifest.json (or git pull origin main if running in a Codex worktree).
2. Determine today's active entry in manifest.json using the user's local MM-DD date:
   - Use override_costume_id if set and enabled;
   - Else use the matching enabled entry in seasons (supporting year-wrap ranges like 12-01..01-05);
   - Else fall back to default (Anan.png).
3. Locate Anan via list_pets (preferring durable pet_id "<PET_ID>", or matching custom pet name "Anan"). Never call create_pet in this scheduled sync unless no Anan pet exists at all.
4. Call get_pet_download_link for Anan's pet_id, download the currently installed sprite sheet, and compute its SHA-256.
5. Compare the installed SHA-256 against the active manifest entry's sha256:
   - If they match, do NOT upload or call update_pet; report briefly that Anan is already up to date with <entry.label>.
   - If they differ, download https://raw.githubusercontent.com/hr632/anan/main/<entry.path>, verify its SHA-256, run validate_pet_spritesheet (require valid: true and errors: []), upload via prepare_pet_upload, call update_pet on Anan's existing pet_id with upload_session_id and entry.description, verify via list_pets, and tell the user Anan changed into <entry.label>.
```

---

## 3. Maintainer Guide: Publishing New Seasonal Costumes

When updating this repository with a new seasonal costume for Anan:

1. **Preserve Anan's identity & v2 geometry:**
   - Canvas `1536 × 2288` px RGBA PNG (`<= 20 MiB`), `8 × 11` grid of `192 × 208` px cells (`74` occupied cells including resting pose `(0, 6)`, `14` strictly empty `RGBA(0, 0, 0, 0)` cells).
   - Keep Anan's asymmetric seal-bicolor Ragdoll face (dark seal-brown patch over her right/viewer's-left eye and snowy white blaze over her left/viewer's-right eye, including true 3D head-turn and running-left continuity), pale ice-blue eyes, bubblegum-pink nose, cloud-white chest ruff/legs, warm fawn back saddle, dark seal-brown plume tail, sneaky one-eye peek while pretending to be asleep (`idle`), house zoomies (`running-right`/`running-left`), and fuzzy orange **brown-feathered** carrot toy (`jumping`/`running`).
2. **Place and validate the costume sheet:**
   - Save the complete sheet at `costumes/<season-id>/Anan.png`.
   - Run `/usr/bin/python3 scripts/validate_atlas.py costumes/<season-id>/Anan.png` and verify `"valid": true`, `"errors": []`, `"warnings": []`.
3. **Activate in `costumes/manifest.json`:**
   - Fill in `"bytes"`, `"sha256"`, `"start_mmdd"`, `"end_mmdd"`, and set `"enabled": true` on that entry (or set `"override_costume_id"` for immediate testing), then commit and push to `main`.
