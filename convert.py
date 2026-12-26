"""Convert a PDF to a reading copy and a page-indexed set of source crops."""
import argparse
import json
import re
from pathlib import Path

import numpy as np
import pypdfium2 as pdf
from paddleocr import LayoutDetection, PaddleOCR

from figure_crop import prepare_figure_crop
from visual_region_detection import column_region, detect_visual_regions, mask_visual_regions


# Marks a line-end hyphen until the page is complete. It never leaves read_page.
BREAK = "\ue000"


_LOG_DISTANCE = re.compile(
    r"(Log)[ \t]*(?:[:：][ \t]*)?([0-9]+(?:[-–—/][0-9]+)+)[ \t]*"
    r"(Distance)[ \t]*(?:[:：][ \t]*)?([+−-]?[0-9]+(?:[.,][0-9]+)?)[ \t]+"
    r"(?:mm|cm|km|m|mi|ft|yd|in|met(?:er|re)s?)[.]?",
    re.IGNORECASE,
)


def log_distance_line(text):
    """Keep a complete pair of labelled fields. Insert only missing spaces."""
    match = _LOG_DISTANCE.fullmatch(text)
    if not match:
        return None
    for position in reversed([match.start(2), match.start(3), match.start(4)]):
        if not text[position - 1].isspace():
            text = text[:position] + " " + text[position:]
    return text


def join_line(text, following):
    """Join a printed line to the next one. Line-end hyphens are listed in pages.jsonl for review."""
    if following[0].isalnum() and re.search(r"[^\W_][-\u2010]$", text):
        soft = text[-2].islower() and following[0].islower()
        return text[:-1] + BREAK + ("" if soft else "-") + following
    space = "" if text[-1] >= "\u3000" and following[0] >= "\u3000" else " "
    return text + space + following


def line_ends(blocks, breaks=None):
    """Remove the marks. Record each as [word on the page, offset in it, hyphen kept]."""
    clean, words = [], 0
    for block in blocks:
        if not block.startswith("![Page "):
            for index, word in enumerate(block.split(), words):
                while breaks is not None and BREAK in word:
                    at = word.index(BREAK)
                    word = word.replace(BREAK, "", 1)
                    breaks.append([index, at, int(word[at] == "-")])
            block = block.replace(BREAK, "")
            words += len(block.split())
        clean.append(block)
    return clean


def paragraphs(lines):
    parts = []
    previous = None
    for (x, y, right, bottom), text in lines:
        if previous is None or y - previous[3] > 0.8 * (bottom - y):
            parts.append(text)
        else:
            parts[-1] = join_line(parts[-1], text)
        previous = (x, y, right, bottom)
    return parts


def heading_hints(boxes, result):
    """Reuse the existing PP-DocLayout pass, including unrecognized display type."""
    from statistics import median
    rows = [(s.strip(), list(map(int, rect))) for s, rect in
            zip(result['rec_texts'], result['rec_boxes']) if s.strip()]
    base = max(1, median([b-y for _, (_,y,_,b) in rows] or [1]))
    hints = []
    for box in boxes:
        if box['label'] not in ('doc_title','paragraph_title'):
            continue
        left,top,right,bottom = box['coordinate']
        level = 1 if box['label']=='doc_title' else 2
        inside = [(s,b-y) for s,(x,y,r,b) in rows
                  if left <= (x+r)/2 <= right and top <= (y+b)/2 <= bottom]
        if not inside and level==1:
            inside=[('',bottom-top)]
        for s,h in inside:
            if len(s)<=120:
                hints.append([s,level,round(float(h/base),2)])
    return hints[:24]


def read_page(image, layout, ocr, out, number, *, headings=None, breaks=None):
    pixels = np.asarray(image)
    boxes = list(layout.predict(pixels))[0]["boxes"]
    regions = detect_visual_regions(pixels, boxes)
    masked = mask_visual_regions(pixels, regions)
    result = ocr.predict(masked)[0]
    margins = [b["coordinate"] for b in boxes if b["label"] in {"header", "footer", "number"}]
    footnotes = [b["coordinate"] for b in boxes if b["label"] == "footnote"]
    lines, marginal = [], []
    for box, raw in zip(result["rec_boxes"], result["rec_texts"]):
        x, y, r, b = map(int, box)
        text = raw.strip()
        if not text:
            continue
        # A page-bottom log number and measurement may share a layout box
        # that the model also calls a footer. Keep the fields in the draft.
        log = log_distance_line(text) if (y+b)/2 >= image.height * .67 else None
        if log is not None:
            lines.append(((x, y, r, b), log))
            continue
        if any(l <= (x+r)/2 <= h and t <= (y+b)/2 <= k for l,t,h,k in margins):
            marginal.append(((x, y, r, b), text))
            continue
        if any(abs(l-x) < image.width*.04 and t-10 <= y <= t+(b-y)*.45
               for l,t,h,k in footnotes):
            # Restrict superscript restoration to a fused reference at a note's first line.
            marker = re.match(r"^([1-9]\d?)(?=[A-Z][a-z]{2,}\b)", text)
            if marker:
                text = marker[0].translate(str.maketrans("0123456789","⁰¹²³⁴⁵⁶⁷⁸⁹"))+" "+text[marker.end():]
        lines.append(((x, y, r, b), text))
    if not lines and not regions and sum(len(s) for _,s in marginal) >= 60:
        # A short credits page is sometimes labelled entirely as running furniture.
        lines = [entry for entry in marginal if not entry[1].isdigit()]

    columns = column_region(lines, boxes, regions, image.width, image.height)
    if columns is not None:
        regions = sorted([*regions, columns],
                         key=lambda region: (region["coordinate"][1], region["coordinate"][0]))
        left, top, right, bottom = columns["coordinate"]
        lines = [(rect, text) for rect, text in lines
                 if not (left <= rect[0] and top <= rect[1]
                         and rect[2] <= right and rect[3] <= bottom)]
    if headings is not None:
        heading_input = result if columns is None else {
            "rec_boxes": [rect for rect, _ in lines], "rec_texts": [text for _, text in lines]
        }
        headings.extend(heading_hints(boxes, heading_input))
    events = [(box, text) for box, text in lines]
    crops = []
    for i, region in enumerate(regions, 1):
        box = region["coordinate"]
        crop, info = prepare_figure_crop(
            image, box, excluded_boxes=[rect for rect, _ in lines],
            captions=[rect for rect,text in lines if re.match(r"^(?:Figure|Fig\.|Table|Listing)\s+\d",text,re.I)],
            neighbor_figures=[item["coordinate"] for item in regions if item is not region],
            fixed_bounds=region is columns)
        path = f"images/p{number:04d}-{i:02d}.png"
        crop.save(out / path)
        crops.append(dict(path=path, kind=region["label"], merged=region.get("merged",0), **info))
        events.append((box, i))
    # A masked chart sometimes leaves one digit of a label visible at the
    # edge. Drop only a duplicate whose ink is already inside the saved crop.
    def repeated_digit(rect, value):
        if not (isinstance(value, str) and re.fullmatch(r"[0-9]",value)):
            return False
        x,y,r,b = rect
        for region, meta in zip(regions,crops):
            l,t,h,k = region["coordinate"]
            if not (t <= y and b <= k and (x <= l <= r or x <= h <= r)):
                continue
            left,top,right,bottom = meta["crop_coordinate"]
            if top <= y and b <= bottom and left < (x+r)/2 < right:
                outside = (pixels[y:b,x:max(x,left)],pixels[y:b,min(r,right):r])
                if all(np.all(part >= 250) for part in outside):
                    return True
        return False
    events = [(rect,value) for rect,value in events if not repeated_digit(rect,value)]
    titles = {text for text, _, _ in (headings or []) if text}
    markdown, pending = [], []
    for box, value in sorted(events, key=lambda e: (e[0][1], e[0][0])):
        if isinstance(value, str):
            if value in titles:
                markdown.extend(paragraphs(pending))
                pending.clear()
                markdown.append(value)
            else:
                pending.append((box, value))
        else:
            markdown.extend(paragraphs(pending))
            pending.clear()
            markdown.append(f"![Page {number}, crop {value}]({crops[value-1]['path']})")
    markdown.extend(paragraphs(pending))
    return line_ends(markdown, breaks), crops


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
            headings, breaks = [], []
            blocks, crops = read_page(image, layout, ocr, out, number, headings=headings, breaks=breaks)
            md.write(f"<!-- Page {number} -->\n\n" + "\n\n".join(blocks) + "\n\n")
            txt.write("\n\n".join(b for b in blocks if not b.startswith("![Page ")) + "\n\n")
            record = dict(page=number, pixels=image.size, crops=crops, headings=headings, breaks=breaks)
            log.write(json.dumps(record) + "\n")
            print(f"Page {number}/{len(doc)}: {len(crops)} crops", flush=True)


if __name__ == "__main__":
    main()
