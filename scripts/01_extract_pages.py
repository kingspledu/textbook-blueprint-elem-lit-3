import os
import json
import time
import fitz
import cv2
import numpy as np

PDF_PATH = r"C:\Users\고보민\Downloads\Great Writing Foundation.pdf"
ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\textbook-blueprint"

DIRS = [
    "data/original/pages",
    "data/original/units",
    "data/architecture",
    "data/design",
    "data/components",
    "data/learning",
    "data/schemas",
    "assets/original_pages",
    "assets/images",
    "assets/illustrations",
    "assets/fonts",
    "assets/icons",
    "ai-reference",
    "templates/pages",
    "templates/components",
    "templates/styles",
    "engine",
    "scripts",
]

for d in DIRS:
    os.makedirs(os.path.join(ROOT, d), exist_ok=True)

doc = fitz.open(PDF_PATH)
total_pages = len(doc)
print(f"Opened PDF: {total_pages} pages")

t0 = time.time()
page_visual_meta = []

for i in range(total_pages):
    pno = i + 1
    page = doc[i]
    rect = page.rect
    width_mm = round(rect.width * 25.4 / 72.0, 2)
    height_mm = round(rect.height * 25.4 / 72.0, 2)

    out_jpg = os.path.join(ROOT, "assets", "original_pages", f"page_{pno:03d}.jpg")
    if not os.path.exists(out_jpg):
        pix = page.get_pixmap(dpi=150)
        pix.save(out_jpg, jpg_quality=85)

    # Analyze visual features (dominant colors, photo/image regions, top bar)
    img = cv2.imdecode(np.fromfile(out_jpg, dtype=np.uint8), cv2.IMREAD_COLOR)
    h, w, _ = img.shape

    # Detect non-white photographic / colored regions using saturation & dark pixel density
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    sat = hsv[:, :, 1]
    val = hsv[:, :, 2]

    # Top blue/teal bar check (top 6% of page)
    top_strip = img[int(h * 0.015):int(h * 0.055), int(w * 0.1):int(w * 0.9)]
    mean_bgr = top_strip.mean(axis=(0, 1))
    has_top_bar = bool(mean_bgr[0] > 120 and mean_bgr[2] < 160 and (mean_bgr[0] - mean_bgr[2]) > 20)

    # Full-bleed photo detection (unit openers): high non-white ratio across page
    non_white_mask = (val < 235) | (sat > 25)
    non_white_ratio = float(non_white_mask.mean())
    is_full_bleed = non_white_ratio > 0.58

    # Detect distinct photo/illustration bounding boxes on standard pages
    image_regions = []
    if is_full_bleed:
        image_regions.append({
            "region_id": f"IMG_{pno:03d}_01",
            "type": "full_bleed_photo",
            "x_mm": 0.0,
            "y_mm": 0.0,
            "width_mm": width_mm,
            "height_mm": height_mm,
            "coverage_ratio": round(non_white_ratio, 3)
        })
    else:
        # Mask pixels that are colorful or dense mid-tones (not thin text)
        color_mask = ((sat > 35) & (val < 245)).astype(np.uint8) * 255
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 25))
        closed = cv2.morphologyEx(color_mask, cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        idx = 1
        for cnt in contours:
            x, y, cw, ch = cv2.boundingRect(cnt)
            # Filter out tiny artifacts or thin header rules
            if cw > w * 0.12 and ch > h * 0.07 and (cw * ch) > (w * h * 0.015):
                image_regions.append({
                    "region_id": f"IMG_{pno:03d}_{idx:02d}",
                    "type": "photo_or_illustration",
                    "x_mm": round(x / w * width_mm, 2),
                    "y_mm": round(y / h * height_mm, 2),
                    "width_mm": round(cw / w * width_mm, 2),
                    "height_mm": round(ch / h * height_mm, 2),
                    "coverage_ratio": round((cw * ch) / (w * h), 3)
                })
                idx += 1
        image_regions.sort(key=lambda r: (r["y_mm"], r["x_mm"]))

    page_visual_meta.append({
        "pdf_page": pno,
        "page_id": f"PAGE_{pno:03d}",
        "width_pt": round(rect.width, 2),
        "height_pt": round(rect.height, 2),
        "width_mm": width_mm,
        "height_mm": height_mm,
        "pixel_width": w,
        "pixel_height": h,
        "dpi": 150,
        "image_path": f"assets/original_pages/page_{pno:03d}.jpg",
        "has_top_bar": has_top_bar,
        "is_full_bleed": is_full_bleed,
        "non_white_ratio": round(non_white_ratio, 3),
        "image_regions": image_regions,
    })

    if pno % 50 == 0 or pno == total_pages:
        print(f"Processed {pno}/{total_pages} pages ({time.time() - t0:.1f}s)")

meta_out = os.path.join(ROOT, "scripts", "visual_meta.json")
with open(meta_out, "w", encoding="utf-8") as f:
    json.dump(page_visual_meta, f, ensure_ascii=False, indent=2)

print(f"Saved {meta_out}. Full-bleed pages: {[p['pdf_page'] for p in page_visual_meta if p['is_full_bleed']]}")
