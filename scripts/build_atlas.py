#!/usr/bin/python3
"""
Builds Anan.png (1536x2288 ChatGPT Pets v2 sprite sheet), portrait.png,
and clean horizontal strip exports in artwork/.
"""
import os
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

BRAIN = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a3631c90-9ff5-46e1-a4c0-e46153cd18fc"
OUT_DIR = "/home/antigravity/hr632/anan"
ART_DIR = os.path.join(OUT_DIR, "artwork")
os.makedirs(ART_DIR, exist_ok=True)

CW, CH = 192, 208
COLS, ROWS = 8, 11
ATLAS_W, ATLAS_H = CW * COLS, CH * ROWS  # 1536 x 2288


def split_grid_valleys(rgb_arr, ncols, nrows):
    H, W, _ = rgb_arr.shape
    gray = rgb_arr.min(axis=2).astype(np.float32)
    sat = (rgb_arr.max(axis=2).astype(np.int32) - rgb_arr.min(axis=2).astype(np.int32)).astype(np.float32)
    ink = np.maximum(0.0, 246.0 - gray) + sat * 1.5

    x_cuts = [0]
    col_energy = ink.sum(axis=0)
    for c in range(1, ncols):
        ideal = int(round(c * W / ncols))
        win = max(20, int(0.09 * W / ncols))
        lo, hi = max(1, ideal - win), min(W - 1, ideal + win)
        region = col_energy[lo:hi]
        min_val = region.min()
        candidates = np.where(region <= min_val + 1e-3)[0] + lo
        best = int(candidates[np.argmin(np.abs(candidates - ideal))])
        x_cuts.append(best)
    x_cuts.append(W)

    y_cuts = [0]
    row_energy = ink.sum(axis=1)
    for r in range(1, nrows):
        ideal = int(round(r * H / nrows))
        win = max(20, int(0.09 * H / nrows))
        lo, hi = max(1, ideal - win), min(H - 1, ideal + win)
        region = row_energy[lo:hi]
        min_val = region.min()
        candidates = np.where(region <= min_val + 1e-3)[0] + lo
        best = int(candidates[np.argmin(np.abs(candidates - ideal))])
        y_cuts.append(best)
    y_cuts.append(H)

    tiles = []
    for r in range(nrows):
        for c in range(ncols):
            tiles.append(rgb_arr[y_cuts[r]:y_cuts[r+1], x_cuts[c]:x_cuts[c+1]])
    return tiles


def extract_clean_rgba(tile_rgb, keep_floating_carrot=False):
    pad = 4
    rgb = np.pad(tile_rgb, ((pad, pad), (pad, pad), (0, 0)), mode="constant", constant_values=255)
    H, W, _ = rgb.shape

    maxc = rgb.max(axis=2).astype(np.int32)
    minc = rgb.min(axis=2).astype(np.int32)
    sat = maxc - minc
    bg_cand = (minc >= 238) & (sat <= 18)

    labeled_bg, _ = ndimage.label(bg_cand)
    border_labels = set(np.unique(labeled_bg[0, :])) | set(np.unique(labeled_bg[-1, :])) | \
                    set(np.unique(labeled_bg[:, 0])) | set(np.unique(labeled_bg[:, -1]))
    border_labels.discard(0)
    ext_bg = np.isin(labeled_bg, list(border_labels))

    fg = ndimage.binary_fill_holes(~ext_bg)
    labeled_fg, nfg = ndimage.label(fg)
    if nfg == 0:
        raise RuntimeError("Empty foreground tile!")

    areas = ndimage.sum(fg, labeled_fg, range(1, nfg + 1))
    main_id = int(np.argmax(areas)) + 1
    main_area = areas[main_id - 1]
    keep = (labeled_fg == main_id)

    if keep_floating_carrot and nfg > 1:
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        for cid in range(1, nfg + 1):
            if cid == main_id:
                continue
            comp = (labeled_fg == cid)
            if areas[cid - 1] >= max(150, 0.010 * main_area):
                ch, cs = hsv[:, :, 0][comp], hsv[:, :, 1][comp]
                is_carrot = ((cs > 105) & (ch >= 4) & (ch <= 26)).mean() > 0.12
                if is_carrot:
                    keep |= comp

    interior = ndimage.binary_erosion(keep, iterations=2)
    fringe = ndimage.binary_dilation(keep, iterations=1) & (~interior)

    lum = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]).astype(np.float32)
    alpha = np.zeros((H, W), dtype=np.float32)
    alpha[interior] = 1.0

    fringe_alpha = np.clip((251.0 - lum) / (251.0 - 70.0), 0.0, 1.0)
    alpha[fringe] = np.where(keep[fringe], np.maximum(0.35, fringe_alpha[fringe]), fringe_alpha[fringe] * 0.55)
    alpha[alpha < 0.06] = 0.0

    alpha_blur = cv2.GaussianBlur(alpha, (3, 3), 0.6)
    boundary = ndimage.binary_dilation(keep, iterations=1) & (~ndimage.binary_erosion(keep, iterations=1))
    alpha = np.where(boundary, alpha_blur, alpha)
    alpha[interior] = 1.0
    alpha[~ndimage.binary_dilation(keep, iterations=1)] = 0.0
    alpha[alpha < 0.05] = 0.0

    out_rgb = rgb.astype(np.float32).copy()
    edge_mask = (alpha > 0.0) & (alpha < 0.99)
    a_exp = alpha[edge_mask][:, None]
    decontam = (out_rgb[edge_mask] - (1.0 - a_exp) * 255.0) / np.maximum(a_exp, 0.22)
    out_rgb[edge_mask] = np.clip(decontam, 0.0, 255.0)

    out_rgba = np.zeros((H, W, 4), dtype=np.uint8)
    valid = alpha > 0.0
    out_rgba[valid, :3] = np.clip(np.round(out_rgb[valid]), 0, 255).astype(np.uint8)
    out_rgba[valid, 3] = np.clip(np.round(alpha[valid] * 255.0), 1, 255).astype(np.uint8)
    out_rgba[~valid] = 0

    return out_rgba[pad:-pad, pad:-pad]


def bbox_rgba(rgba):
    ys, xs = np.where(rgba[:, :, 3] > 0)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def crop_tight(rgba):
    x0, y0, x1, y1 = bbox_rgba(rgba)
    return rgba[y0:y1, x0:x1]


def resize_rgba_premult(rgba, scale):
    h, w, _ = rgba.shape
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    a = rgba[:, :, 3:4].astype(np.float32) / 255.0
    premult = rgba[:, :, :3].astype(np.float32) * a
    pm_4 = np.concatenate([premult, rgba[:, :, 3:4].astype(np.float32)], axis=2)
    resized = cv2.resize(pm_4, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LANCZOS4)
    out = np.zeros((nh, nw, 4), dtype=np.uint8)
    ra = np.clip(resized[:, :, 3], 0.0, 255.0)
    mask = ra >= 2.0
    out[mask, 3] = np.round(ra[mask]).astype(np.uint8)
    a_norm = ra[mask][:, None] / 255.0
    rgb_rec = resized[mask, :3] / np.maximum(a_norm, 0.02)
    out[mask, :3] = np.clip(np.round(rgb_rec), 0, 255).astype(np.uint8)
    return out


def place_in_cell(sprite_rgba, target_ymax=203, target_cx=96.0, anchor_mode="bbox"):
    sh, sw, _ = sprite_rgba.shape
    max_w, max_h = CW - 10, CH - 10
    if sw > max_w or sh > max_h:
        s = min(max_w / sw, max_h / sh)
        sprite_rgba = resize_rgba_premult(sprite_rgba, s)
        sh, sw, _ = sprite_rgba.shape

    if anchor_mode == "lower_body":
        y_cut = int(0.68 * sh)
        lower_a = sprite_rgba[y_cut:, :, 3].astype(np.float32)
        if lower_a.sum() > 0:
            xs = np.arange(sw, dtype=np.float32)[None, :]
            paws_end = int(0.80 * sw)
            pa = lower_a[:, :paws_end]
            local_cx = float((pa * xs[:, :paws_end]).sum() / pa.sum()) if pa.sum() > 0 else sw / 2.0
        else:
            local_cx = sw / 2.0
    elif anchor_mode == "alpha_centroid":
        a = sprite_rgba[:, :, 3].astype(np.float32)
        xs = np.arange(sw, dtype=np.float32)[None, :]
        local_cx = float((a * xs).sum() / max(a.sum(), 1.0))
    else:
        local_cx = sw / 2.0

    x0 = max(4, min(CW - 4 - sw, int(round(target_cx - local_cx))))
    y0 = max(4, min(CH - 4 - sh, int(round(target_ymax - sh))))

    cell = np.zeros((CH, CW, 4), dtype=np.uint8)
    cell[y0:y0+sh, x0:x0+sw] = sprite_rgba
    return cell


def load_and_extract(path, ncols, nrows, keep_floating_carrot=False):
    rgb = np.array(Image.open(path).convert("RGB"))
    tiles = split_grid_valleys(rgb, ncols, nrows)
    return [crop_tight(extract_clean_rgba(t, keep_floating_carrot=keep_floating_carrot)) for t in tiles]


def build_uniform_row(sprites, target_w=None, target_h=None, ymax_list=None, target_cx=96.0, anchor_mode="bbox", ref_idx=None):
    if ref_idx is not None:
        rw, rh = sprites[ref_idx].shape[1], sprites[ref_idx].shape[0]
    else:
        rw = float(np.median([s.shape[1] for s in sprites]))
        rh = float(np.median([s.shape[0] for s in sprites]))

    if target_w is not None and target_h is not None:
        scale = min(target_w / rw, target_h / rh)
    elif target_w is not None:
        scale = target_w / rw
    else:
        scale = target_h / rh

    cells = []
    for i, sp in enumerate(sprites):
        scaled = resize_rgba_premult(sp, scale)
        ym = ymax_list[i] if ymax_list is not None else 203
        cells.append(place_in_cell(scaled, target_ymax=ym, target_cx=target_cx, anchor_mode=anchor_mode))
    return cells


def main_body_height(sp):
    fg = sp[:, :, 3] > 20
    lab, n = ndimage.label(fg)
    if n <= 1:
        return sp.shape[0]
    areas = ndimage.sum(fg, lab, range(1, n + 1))
    mid = int(np.argmax(areas)) + 1
    ys, _ = np.where(lab == mid)
    return int(ys.max() - ys.min() + 1)


def main():
    print("1. Exporting high-res transparent portrait.png...")
    portrait_rgb = np.array(Image.open(f"{BRAIN}/anan_master_portrait_1798280746766.jpg").convert("RGB"))
    portrait_rgba = crop_tight(extract_clean_rgba(portrait_rgb, keep_floating_carrot=True))
    ph, pw, _ = portrait_rgba.shape
    port_canvas = np.zeros((ph + 80, pw + 80, 4), dtype=np.uint8)
    port_canvas[40:40+ph, 40:40+pw] = portrait_rgba
    Image.fromarray(port_canvas).save(os.path.join(OUT_DIR, "portrait.png"))

    print("2. Extracting all 11 rows for Anan...")
    # Row 0: pretending to be asleep + sneaky one-eye peek (6 frames) + col 6 resting pose
    idle_sprites = load_and_extract(f"{BRAIN}/anan_row0_idle_1798280925463.jpg", 3, 2)
    neutral_sp = load_and_extract(f"{BRAIN}/anan_pretend_sleep_base_1798280825985.jpg", 1, 1)[0]
    row0_cells = build_uniform_row(idle_sprites, target_w=156, ymax_list=[203]*6, target_cx=96.0, anchor_mode="bbox")
    neutral_cell = build_uniform_row([neutral_sp], target_w=156, ymax_list=[203], target_cx=96.0, anchor_mode="bbox")[0]

    # Row 1: zoomies running-right (8 frames) & Row 2: zoomies running-left (8 frames with true asymmetric left face!)
    run_r_sprites = load_and_extract(f"{BRAIN}/anan_row1_zoomies_r_1798280927741.jpg", 4, 2)
    run_l_sprites = load_and_extract(f"{BRAIN}/anan_row2_zoomies_l_1798281104476.jpg", 4, 2)
    run_ymax = [202, 198, 185, 202, 202, 197, 185, 202]
    row1_cells = build_uniform_row(run_r_sprites, target_w=172, ymax_list=run_ymax, target_cx=96.0, anchor_mode="bbox")
    row2_cells = build_uniform_row(run_l_sprites, target_w=172, ymax_list=run_ymax, target_cx=96.0, anchor_mode="bbox")

    # Row 3: waving (4 frames)
    wave_sprites = load_and_extract(f"{BRAIN}/anan_row3_waving_1798280834800.jpg", 2, 2)
    row3_cells = build_uniform_row(wave_sprites, target_h=168, ymax_list=[203]*4, target_cx=94.0, anchor_mode="lower_body")

    # Row 4: jumping for feathered carrot toy (5 frames, 30px vertical jump lift!)
    jump_sprites = load_and_extract(f"{BRAIN}/anan_row4_jumping_1798280834945.jpg", 5, 1, keep_floating_carrot=True)
    cat_heights = [main_body_height(sp) for sp in jump_sprites]
    jump_ymax = [203, 191, 173, 187, 203]
    target_cat_h = [110, 146, 152, 140, 128]
    row4_cells = []
    for i, sp in enumerate(jump_sprites):
        sc = target_cat_h[i] / max(cat_heights[i], 1)
        scaled = resize_rgba_premult(sp, sc)
        row4_cells.append(place_in_cell(scaled, target_ymax=jump_ymax[i], target_cx=96.0, anchor_mode="alpha_centroid"))

    # Row 5: failed (8 frames dramatic Ragdoll sideways flop)
    fail_sprites = load_and_extract(f"{BRAIN}/anan_row5_failed_1798280933691.jpg", 4, 2)
    row5_cells = build_uniform_row(fail_sprites, target_h=164, ymax_list=[203]*8, target_cx=96.0, anchor_mode="bbox", ref_idx=0)

    # Row 6: waiting (6 frames wide-eyed doll meow)
    wait_sprites = load_and_extract(f"{BRAIN}/anan_row6_waiting_1798280938403.jpg", 3, 2)
    row6_cells = build_uniform_row(wait_sprites, target_h=168, ymax_list=[203]*6, target_cx=92.0, anchor_mode="lower_body")

    # Row 7: running [active feathered-carrot bunny-kick play] (6 frames)
    work_sprites = load_and_extract(f"{BRAIN}/anan_row7_carrot_play_1798280945675.jpg", 3, 2)
    row7_cells = build_uniform_row(work_sprites, target_w=166, target_h=168, ymax_list=[203]*6, target_cx=96.0, anchor_mode="bbox")

    # Row 8: review (6 frames dainty paw-lick grooming + head tilt)
    rev_sprites = load_and_extract(f"{BRAIN}/anan_row8_review_1798281100633.jpg", 3, 2)
    row8_cells = build_uniform_row(rev_sprites, target_h=168, ymax_list=[203]*6, target_cx=92.0, anchor_mode="lower_body", ref_idx=4)

    # Rows 9 & 10: 16 cursor directions (0..157.5 and 180..337.5)
    look9_sprites = load_and_extract(f"{BRAIN}/anan_row9_look_1798281190383.jpg", 4, 2)
    look10_sprites = load_and_extract(f"{BRAIN}/anan_row10_look_1798281209217.jpg", 4, 2)
    all_look = look9_sprites + look10_sprites
    look_cells = []
    med_h = float(np.median([s.shape[0] for s in all_look]))
    base_scale = 164.0 / med_h
    for sp in all_look:
        s_i = 0.65 * base_scale + 0.35 * (164.0 / sp.shape[0])
        scaled = resize_rgba_premult(sp, s_i)
        look_cells.append(place_in_cell(scaled, target_ymax=202, target_cx=88.0, anchor_mode="lower_body"))
    row9_cells = look_cells[:8]
    row10_cells = look_cells[8:]

    anchor_sprites = load_and_extract(f"{BRAIN}/anan_look_anchors_1798281108402.jpg", 4, 1)
    anchor_cells = build_uniform_row(anchor_sprites, target_h=164, ymax_list=[202]*4, target_cx=88.0, anchor_mode="lower_body")

    atlas = np.zeros((ATLAS_H, ATLAS_W, 4), dtype=np.uint8)

    def put_row(r, cells):
        for c, cell in enumerate(cells):
            atlas[r*CH:(r+1)*CH, c*CW:(c+1)*CW] = cell

    put_row(0, row0_cells + [neutral_cell])
    put_row(1, row1_cells)
    put_row(2, row2_cells)
    put_row(3, row3_cells)
    put_row(4, row4_cells)
    put_row(5, row5_cells)
    put_row(6, row6_cells)
    put_row(7, row7_cells)
    put_row(8, row8_cells)
    put_row(9, row9_cells)
    put_row(10, row10_cells)

    atlas_path = os.path.join(OUT_DIR, "Anan.png")
    Image.fromarray(atlas).save(atlas_path, optimize=True)
    print(f"3. Saved {atlas_path} ({os.path.getsize(atlas_path):,} bytes)")

    strips = {
        "idle.png": row0_cells,
        "running-right.png": row1_cells,
        "running-left.png": row2_cells,
        "waving.png": row3_cells,
        "jumping.png": row4_cells,
        "failed.png": row5_cells,
        "waiting.png": row6_cells,
        "running.png": row7_cells,
        "review.png": row8_cells,
        "look-anchors-approved.png": anchor_cells,
        "look-row-9.png": row9_cells,
        "look-row-10.png": row10_cells,
    }
    for fname, cells in strips.items():
        strip = np.concatenate(cells, axis=1)
        Image.fromarray(strip).save(os.path.join(ART_DIR, fname), optimize=True)
    print("4. Saved all clean RGBA strips in artwork/!")


if __name__ == "__main__":
    main()
