#!/usr/bin/python3
"""
Renders all animation GIFs, pose map, cursor directions chart, expressions card,
idle-jump-idle transition GIF, and full Anan showcase GIF + MP4.
"""
import os
import subprocess
import numpy as np
from PIL import Image, ImageDraw

OUT_DIR = "/home/antigravity/hr632/anan"
ANIM_DIR = os.path.join(OUT_DIR, "animations")
PREV_DIR = os.path.join(OUT_DIR, "previews")
os.makedirs(ANIM_DIR, exist_ok=True)
os.makedirs(PREV_DIR, exist_ok=True)

CW, CH = 192, 208
COLS, ROWS = 8, 11

ROW_SPECS = [
    (0, "idle",          6, [300, 140, 160, 220, 130, 320]),
    (1, "running-right", 8, [105]*7 + [190]),
    (2, "running-left",  8, [105]*7 + [190]),
    (3, "waving",        4, [140]*3 + [280]),
    (4, "jumping",       5, [140]*4 + [280]),
    (5, "failed",        8, [140]*7 + [260]),
    (6, "waiting",       6, [150]*5 + [260]),
    (7, "running",       6, [115]*5 + [210]),
    (8, "review",        6, [150]*5 + [280]),
]

LOOK_LABELS = [
    "000 up", "022.5 up-right", "045 up-right", "067.5 up-right",
    "090 right", "112.5 down-right", "135 down-right", "157.5 down-right",
    "180 down", "202.5 down-left", "225 down-left", "247.5 down-left",
    "270 left", "292.5 up-left", "315 up-left", "337.5 up-left",
]


def save_transparent_gif(frames_rgba, durations_ms, out_path):
    p_frames = []
    for fr in frames_rgba:
        alpha = fr[:, :, 3]
        rgb = fr[:, :, :3].copy()
        rgb[alpha < 96] = [255, 255, 255]
        pil_rgb = Image.fromarray(rgb, mode="RGB")
        quant = pil_rgb.quantize(colors=255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        q_arr = np.array(quant) + 1
        pal = [0, 0, 0] + quant.getpalette()[:255*3]
        q_arr[alpha < 96] = 0
        p_im = Image.fromarray(q_arr.astype(np.uint8), mode="P")
        p_im.putpalette(pal)
        p_im.info["transparency"] = 0
        p_frames.append(p_im)

    p_frames[0].save(
        out_path,
        save_all=True,
        append_images=p_frames[1:],
        duration=durations_ms,
        loop=0,
        disposal=2,
        transparency=0,
    )


def make_checker(w, h, tile=16, c1=(244, 244, 244), c2=(230, 230, 230)):
    yy = (np.arange(h)[:, None] // tile)
    xx = (np.arange(w)[None, :] // tile)
    mask = ((yy + xx) % 2 == 0)
    out = np.empty((h, w, 3), dtype=np.uint8)
    out[mask] = c1
    out[~mask] = c2
    return out


def alpha_composite_rgb(bg_rgb, fg_rgba):
    a = fg_rgba[:, :, 3:4].astype(np.float32) / 255.0
    comp = fg_rgba[:, :, :3].astype(np.float32) * a + bg_rgb.astype(np.float32) * (1.0 - a)
    return np.clip(np.round(comp), 0, 255).astype(np.uint8)


def main():
    atlas = np.array(Image.open(os.path.join(OUT_DIR, "Anan.png")).convert("RGBA"))

    def get_cell(r, c):
        return atlas[r*CH:(r+1)*CH, c*CW:(c+1)*CW]

    for r, name, nframes, holds in ROW_SPECS:
        frames = [get_cell(r, c) for c in range(nframes)]
        save_transparent_gif(frames, holds, os.path.join(ANIM_DIR, f"{name}.gif"))

    look_frames = [get_cell(9, c) for c in range(8)] + [get_cell(10, c) for c in range(8)]
    save_transparent_gif(look_frames, [150]*16, os.path.join(ANIM_DIR, "look.gif"))

    idle_f = [get_cell(0, c) for c in range(6)]
    jump_f = [get_cell(4, c) for c in range(5)]
    trans_frames = idle_f + jump_f + idle_f
    trans_holds = [300, 140, 160, 220, 130, 320] + [140, 140, 160, 140, 280] + [300, 140, 160, 220, 130, 320]
    save_transparent_gif(trans_frames, trans_holds, os.path.join(PREV_DIR, "idle-jump-idle.gif"))

    # previews/poses.png
    hdr_h = 26
    total_h = ROWS * (hdr_h + CH)
    poses_im = Image.new("RGB", (COLS * CW, total_h), (18, 18, 20))
    draw = ImageDraw.Draw(poses_im)
    row_titles = [
        ("row 0: idle", "6 + neutral", 7),
        ("row 1: running-right", "8 frames", 8),
        ("row 2: running-left", "8 frames", 8),
        ("row 3: waving", "4 frames", 4),
        ("row 4: jumping", "5 frames", 5),
        ("row 5: failed", "8 frames", 8),
        ("row 6: waiting", "6 frames", 6),
        ("row 7: running", "6 frames", 6),
        ("row 8: review", "6 frames", 6),
        ("row 9: look 000-157.5", "8 frames", 8),
        ("row 10: look 180-337.5", "8 frames", 8),
    ]
    checker = make_checker(CW, CH)
    for r, (title, right_lbl, occ) in enumerate(row_titles):
        y_top = r * (hdr_h + CH)
        draw.rectangle([0, y_top, COLS * CW, y_top + hdr_h], fill=(18, 18, 20))
        draw.text((8, y_top + 6), title, fill=(235, 235, 235))
        draw.text((COLS * CW - 92, y_top + 6), right_lbl, fill=(200, 200, 200))
        cy = y_top + hdr_h
        for c in range(COLS):
            cx = c * CW
            comp = alpha_composite_rgb(checker, get_cell(r, c))
            poses_im.paste(Image.fromarray(comp), (cx, cy))
            border_col = (46, 139, 87) if c < occ else (180, 60, 60)
            draw.rectangle([cx, cy, cx + CW - 1, cy + CH - 1], outline=border_col, width=1)
            draw.text((cx + 4, cy + 3), str(c), fill=(90, 90, 90))
    poses_im.save(os.path.join(PREV_DIR, "poses.png"), optimize=True)

    # previews/directions.png
    lbl_h = 26
    dir_im = Image.new("RGB", (8 * CW, 5 * (lbl_h + CH)), (255, 255, 255))
    ddraw = ImageDraw.Draw(dir_im)
    card_bg = np.full((CH, CW, 3), 242, dtype=np.uint8)
    ddraw.text((6, 6), "neutral", fill=(30, 30, 30))
    dir_im.paste(Image.fromarray(alpha_composite_rgb(card_bg, get_cell(0, 6))), (0, lbl_h))

    for idx, label in enumerate(LOOK_LABELS):
        rr = 1 + (idx // 8)
        cc = idx % 8
        y0 = rr * (lbl_h + CH)
        x0 = cc * CW
        ddraw.text((x0 + 6, y0 + 6), label, fill=(30, 30, 30))
        cell = get_cell(9 + (idx // 8), cc)
        dir_im.paste(Image.fromarray(alpha_composite_rgb(card_bg, cell)), (x0, y0 + lbl_h))

        zrr = 3 + (idx // 8)
        zy0 = zrr * (lbl_h + CH)
        ddraw.text((x0 + 6, zy0 + 6), f"zoom {label}", fill=(30, 30, 30))
        head_crop = cell[18:148, 22:162]
        zoomed = np.array(Image.fromarray(head_crop).resize((CW, CH), Image.Resampling.LANCZOS))
        dir_im.paste(Image.fromarray(alpha_composite_rgb(card_bg, zoomed)), (x0, zy0 + lbl_h))
    dir_im.save(os.path.join(PREV_DIR, "directions.png"), optimize=True)

    # previews/Expressions.png
    exp_w, exp_h = 840, 270
    exp_im = Image.new("RGB", (exp_w, exp_h), (31, 36, 45))
    edraw = ImageDraw.Draw(exp_im)
    highlights = [
        (get_cell(0, 0), "Pretending asleep"),
        (get_cell(0, 3), "Sneaky one-eye peek"),
        (get_cell(7, 2), "Carrot bunny-kick"),
        (get_cell(8, 2), "Doll paw lick"),
    ]
    dark_tile = np.full((CH, CW, 3), [31, 36, 45], dtype=np.uint8)
    for i, (cell, caption) in enumerate(highlights):
        x0 = 20 + i * 205
        comp = alpha_composite_rgb(dark_tile, cell)
        exp_im.paste(Image.fromarray(comp), (x0, 12))
        tw = len(caption) * 7
        edraw.text((x0 + (CW - tw) // 2, 232), caption, fill=(224, 230, 240))
    exp_im.save(os.path.join(PREV_DIR, "Expressions.png"), optimize=True)

    # previews/Anan.mp4 & optimized previews/Anan.gif
    panel_w, panel_h = CW, CH + 24
    reel_cols, reel_rows = 5, 2
    rw, rh = reel_cols * panel_w, reel_rows * panel_h
    states_10 = [
        ("idle (fake sleep)", [get_cell(0, c) for c in range(6)], [3, 1, 2, 2, 1, 3]),
        ("waiting (meow)",    [get_cell(6, c) for c in range(6)], [2, 1, 2, 2, 1, 2]),
        ("waving",            [get_cell(3, c) for c in range(4)], [2, 2, 2, 3]),
        ("jumping (carrot)",  [get_cell(4, c) for c in range(5)], [2, 1, 2, 1, 3]),
        ("running (carrot)",  [get_cell(7, c) for c in range(6)], [1, 1, 1, 1, 1, 2]),
        ("zoomies-right",     [get_cell(1, c) for c in range(8)], [1]*8),
        ("zoomies-left",      [get_cell(2, c) for c in range(8)], [1]*8),
        ("review (groom)",    [get_cell(8, c) for c in range(6)], [2, 1, 1, 1, 2, 3]),
        ("failed (rag-flop)", [get_cell(5, c) for c in range(8)], [2, 1, 1, 1, 1, 1, 2, 5]),
        ("cursor look 360",   look_frames,                        [1]*16),
    ]

    expanded = []
    for title, frs, ticks in states_10:
        seq = []
        for f, t in zip(frs, ticks):
            seq.extend([f] * t)
        expanded.append((title, seq))

    tmp_mp4_dir = "/tmp/anan_reel_frames"
    os.makedirs(tmp_mp4_dir, exist_ok=True)
    tile_bg = np.full((CH, CW, 3), [245, 246, 249], dtype=np.uint8)

    for tick in range(48):
        canvas = Image.new("RGB", (rw, rh), (245, 246, 249))
        cdraw = ImageDraw.Draw(canvas)
        for idx, (title, seq) in enumerate(expanded):
            pc, pr = idx % reel_cols, idx // reel_cols
            x0, y0 = pc * panel_w, pr * panel_h
            fr = seq[tick % len(seq)]
            comp = alpha_composite_rgb(tile_bg, fr)
            canvas.paste(Image.fromarray(comp), (x0, y0 + 22))
            cdraw.rectangle([x0, y0, x0 + panel_w - 1, y0 + panel_h - 1], outline=(220, 224, 232), width=1)
            cdraw.text((x0 + 8, y0 + 5), title, fill=(58, 52, 68))
        canvas.save(os.path.join(tmp_mp4_dir, f"f_{tick:03d}.png"))

    mp4_path = os.path.join(PREV_DIR, "Anan.mp4")
    gif_path = os.path.join(PREV_DIR, "Anan.gif")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", "9",
        "-i", os.path.join(tmp_mp4_dir, "f_%03d.png"),
        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
        mp4_path,
    ], check=True)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", mp4_path,
        "-vf", "fps=9,scale=800:-1:flags=lanczos,split[s0][s1];[s0]palettegen=stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle",
        gif_path,
    ], check=True)
    print("Rendered all Anan animations/ and previews/ successfully!")


if __name__ == "__main__":
    main()
