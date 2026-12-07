"""
2x2 + 14% Right White Watermark Margin Auto-Cropper
Based on https://kingspledu.github.io/reading-illustration-pipeline-meta/
Usage:
  python engine/crop_2x2_sheets.py <input_sheet.png> <output_dir> <start_scene_num>
Example:
  python engine/crop_2x2_sheets.py raw_sheets/SHEET_02.png assets/illustrations 5
"""
import os
import sys
import numpy as np
from PIL import Image

def find_right_white_margin(arr, white_thresh=245, min_ratio=0.96):
    h, w, _ = arr.shape
    is_white_col = (arr >= white_thresh).all(axis=2).mean(axis=0) >= min_ratio
    cut_x = w
    for x in range(w - 1, int(w * 0.70), -1):
        if is_white_col[x]:
            cut_x = x
        else:
            break
    # Fallback to 86% if no explicit white bar detected
    if cut_x > int(w * 0.96):
        cut_x = int(w * 0.86)
    return cut_x

def trim_white_edges(im, white_thresh=245):
    arr = np.array(im)
    non_white = (arr < white_thresh).any(axis=2)
    ys, xs = np.where(non_white)
    if len(xs) == 0 or len(ys) == 0:
        return im
    return im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))

def crop_sheet_2x2(sheet_path, out_dir, start_num=1):
    os.makedirs(out_dir, exist_ok=True)
    im = Image.open(sheet_path).convert("RGB")
    arr = np.array(im)
    cut_x = find_right_white_margin(arr)
    active = im.crop((0, 0, cut_x, im.height))
    aw, ah = active.size
    mx, my = aw // 2, ah // 2

    quads = [
        active.crop((0, 0, mx, my)),
        active.crop((mx, 0, aw, my)),
        active.crop((0, my, mx, ah)),
        active.crop((mx, my, aw, ah)),
    ]
    saved = []
    for i, q in enumerate(quads):
        clean = trim_white_edges(q)
        out_path = os.path.join(out_dir, f"S{start_num + i:03d}.png")
        clean.save(out_path)
        saved.append(out_path)
        print(f"Saved {out_path} ({clean.size[0]}x{clean.size[1]})")
    return saved

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python engine/crop_2x2_sheets.py <sheet.png> <out_dir> <start_scene_num>")
        sys.exit(1)
    crop_sheet_2x2(sys.argv[1], sys.argv[2], int(sys.argv[3]))
