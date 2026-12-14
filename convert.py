"""Convert a PDF to a reading copy and a page-indexed set of source crops."""
import argparse
import json
import re
from pathlib import Path

import numpy as np
import pypdfium2 as pdf
from paddleocr import LayoutDetection, PaddleOCR

from figure_crop import prepare_figure_crop
from visual_region_detection import detect_visual_regions, mask_visual_regions


def paragraphs(lines):
    parts = []
    previous = None
    for (x, y, right, bottom), text in lines:
        if previous is None or y - previous[3] > 0.8 * (bottom - y):
            parts.append(text)
        elif re.search(r"[a-z]-$", parts[-1]) and re.match("[a-z]", text):
            parts[-1] = parts[-1][:-1] + text
        else:
            space = "" if parts[-1][-1] >= "\u3000" and text[0] >= "\u3000" else " "
            parts[-1] += space + text
        previous = (x, y, right, bottom)
    return parts


def read_page(image, layout, ocr, out, number):
    pixels = np.asarray(image)
    boxes = list(layout.predict(pixels))[0]["boxes"]
    regions = detect_visual_regions(pixels, boxes)
    masked = mask_visual_regions(pixels, regions)
    result = ocr.predict(masked)[0]
    margins = [b["coordinate"] for b in boxes if b["label"] in {"header", "footer", "number"}]
    lines = []
    for box, raw in zip(result["rec_boxes"], result["rec_texts"]):
        x, y, r, b = map(int, box)
        if not raw.strip() or any(l <= (x+r)/2 <= h and t <= (y+b)/2 <= k
                                  for l, t, h, k in margins):
            continue
        lines.append(((x, y, r, b), raw.strip()))
    events = [(box, text) for box, text in lines]
    crops = []
    for i, region in enumerate(regions, 1):
        box = region["coordinate"]
        crop, info = prepare_figure_crop(
            image, box, excluded_boxes=[rect for rect, _ in lines],
            neighbor_figures=[item["coordinate"] for item in regions if item is not region])
        path = f"images/p{number:04d}-{i:02d}.png"
        crop.save(out / path)
        crops.append(dict(path=path, kind=region["label"], **info))
        events.append((box, i))
    markdown, pending = [], []
    for box, value in sorted(events, key=lambda e: (e[0][1], e[0][0])):
        if isinstance(value, str):
            pending.append((box, value))
        else:
            markdown.extend(paragraphs(pending))
            pending.clear()
            markdown.append(f"![Page {number}, crop {value}]({crops[value-1]['path']})")
    markdown.extend(paragraphs(pending))
    return markdown, crops


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("output", type=Path, help="A new directory")
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    (out / "images").mkdir()
    options = dict(device="cpu", enable_mkldnn=False)
    layout = LayoutDetection(model_name="PP-DocLayout_plus-L", threshold=0.4, **options)
    ocr = PaddleOCR(text_detection_model_name="PP-OCRv6_medium_det",
                    text_recognition_model_name="PP-OCRv6_medium_rec",
                    use_doc_orientation_classify=False, use_doc_unwarping=False,
                    use_textline_orientation=False, text_det_limit_type="max",
                    text_det_limit_side_len=1280, **options)
    with (
        pdf.PdfDocument(args.pdf) as doc,
        (out / "book.md").open("w", encoding="utf8") as md,
        (out / "book.txt").open("w", encoding="utf8") as txt,
        (out / "pages.jsonl").open("w", encoding="utf8") as log,
    ):
        for index in range(len(doc)):
            page = doc[index]
            scale = min(4, 3600 / max(page.get_size()))
            image = page.render(scale=scale).to_pil().convert("RGB")
            page.close()
            number = index + 1
            blocks, crops = read_page(image, layout, ocr, out, number)
            md.write(f"<!-- Page {number} -->\n\n" + "\n\n".join(blocks) + "\n\n")
            txt.write("\n\n".join(b for b in blocks if not b.startswith("![Page ")) + "\n\n")
            record = dict(page=number, pixels=image.size, crops=crops)
            log.write(json.dumps(record) + "\n")
            print(f"Page {number}/{len(doc)}: {len(crops)} crops", flush=True)


if __name__ == "__main__":
    main()
