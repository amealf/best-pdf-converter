from __future__ import annotations

from statistics import median

import cv2
import numpy as np


VISUAL_LAYOUT_LABELS = {"image", "table", "chart"}
DENSE_VISUAL_SOURCE_TYPE = "dense_visual"


def box_area(box: list[float]) -> float:
    return max(0.0, box[2] - box[0]) * max(0.0, box[3] - box[1])


def intersection_over_union(left: list[float], right: list[float]) -> float:
    intersection = [
        max(left[0], right[0]),
        max(left[1], right[1]),
        min(left[2], right[2]),
        min(left[3], right[3]),
    ]
    intersection_area = box_area(intersection)
    union_area = box_area(left) + box_area(right) - intersection_area
    return intersection_area / union_area if union_area > 0 else 0.0


def merge_visual_regions(regions: list[dict]) -> list[dict]:
    kept: list[dict] = []
    for region in sorted(regions, key=lambda item: box_area(item["coordinate"]), reverse=True):
        coordinate = region["coordinate"]
        for item in kept:
            a, b, c, d = item["coordinate"]
            x, y, r, s = coordinate
            overlap = box_area([max(a,x), max(b,y), min(c,r), min(d,s)])
            # A screenshot may have a solid panel, or a chart may have several axes.
            # Keep the outer image and include every pixel of the nested detection.
            if (overlap >= .985 * box_area(coordinate) or
                    intersection_over_union(coordinate, item["coordinate"]) >= .72):
                item["coordinate"] = [min(a,x),min(b,y),max(c,r),max(d,s)]
                item["merged"] = item.get("merged", 0) + 1
                break
        else:
            kept.append(dict(region))
    return sorted(kept, key=lambda item: (item["coordinate"][1], item["coordinate"][0]))


def layout_visual_regions(
    layout_boxes: list[dict],
    page_width: int,
    page_height: int,
) -> list[dict]:
    page_area = page_width * page_height
    regions: list[dict] = []
    for item in layout_boxes:
        if item.get("label") not in VISUAL_LAYOUT_LABELS:
            continue
        coordinate = [float(value) for value in item.get("coordinate", [])]
        if len(coordinate) != 4:
            continue
        width = coordinate[2] - coordinate[0]
        height = coordinate[3] - coordinate[1]
        area = box_area(coordinate)
        if width < 120 or height < 80 or area < 18000:
            continue
        if area > page_area * 0.82:
            continue
        regions.append(
            {
                "label": item.get("label", "image"),
                "score": float(item.get("score", 0.0)),
                "coordinate": coordinate,
                "source_type": "layout_visual",
            }
        )
    # Inline formula masks split words on either side of the equation. A short,
    # self-contained caption or footnote can be retained intact instead.
    formulas = [b["coordinate"] for b in layout_boxes if b.get("label") == "formula"
                and b.get("score",0) >= .55 and len(b.get("coordinate",[])) == 4]
    for item in layout_boxes:
        if item.get("label") not in {"figure_title", "footnote"} or item.get("score",0) < .5:
            continue
        l,t,r,b = map(float,item["coordinate"])
        if b-t > page_height*.10 or r-l < page_width*.15:
            continue
        containing = [(x,y,u,v) for x,y,u,v in formulas
                      if l <= (x+u)/2 <= r and t <= (y+v)/2 <= b]
        if not containing:
            continue
        for x,y,u,v in containing:
            l,t,r,b = min(l,x),min(t,y),max(r,u),max(b,v)
        regions.append(dict(label="math_note",coordinate=[l,t,r,b],score=float(item["score"]),
                            source_type="math_in_note"))
    return regions


def detect_dense_visual_regions(image_array: np.ndarray) -> list[dict]:
    page_height, page_width = image_array.shape[:2]
    page_area = page_width * page_height
    gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
    nonwhite = (gray < 247).astype(np.uint8)
    component_count, _, stats, _ = cv2.connectedComponentsWithStats(nonwhite, 8)

    regions: list[dict] = []
    for component_index in range(1, component_count):
        x, y, width, height, component_area = stats[component_index]
        rectangle_area = width * height
        if width < page_width * 0.28 or height < page_height * 0.12:
            continue
        if rectangle_area < page_area * 0.045 or rectangle_area > page_area * 0.82:
            continue
        fill_ratio = component_area / max(rectangle_area, 1)
        if fill_ratio < 0.34:
            continue
        regions.append(
            {
                "label": "image",
                "score": round(float(fill_ratio), 4),
                "coordinate": [float(x), float(y), float(x + width), float(y + height)],
                "source_type": DENSE_VISUAL_SOURCE_TYPE,
            }
        )
    return regions


def detect_visual_regions(image_array: np.ndarray, layout_boxes: list[dict]) -> list[dict]:
    page_height, page_width = image_array.shape[:2]
    regions = layout_visual_regions(layout_boxes, page_width, page_height)
    regions.extend(detect_dense_visual_regions(image_array))
    return merge_visual_regions(regions)


def column_region(lines, layout_boxes, visual_regions, page_width, page_height):
    """Find a sustained, two-column prose block without reclassifying existing visual regions."""
    # The line spacing establishes the vertical scale. Layout boxes corroborate
    # the two prose runs and distinguish them from individual table cells.
    def center(rect):
        return (rect[1] + rect[3]) / 2

    def prose(text):
        if sum(character.isalpha() for character in text) < 10:
            return False
        return len(text.split()) >= 2 or sum(
            '\u3040' <= character <= '\u9fff' or '\uac00' <= character <= '\ud7a3'
            for character in text
        ) >= 8

    if len(lines) < 10:
        return None
    fields = [rect for rect, text in lines if prose(text)]
    if len(fields) < 10:
        return None
    height = median(rect[3] - rect[1] for rect in fields)
    if height < 1:
        return None
    blocks = [box["coordinate"] for box in layout_boxes
              if box["label"] == "text"
              and box["coordinate"][2] - box["coordinate"][0] >= page_width * .16
              and box["coordinate"][3] - box["coordinate"][1] >= height * 2.4]

    # Infer the gutter from neighbouring text blocks rather than from the exact
    # centre of a sheet. Test each distinct gutter against the recognized lines.
    gutters = set()
    for left in blocks:
        for right in blocks:
            if right[0] - left[2] < page_width * .024:
                continue
            if min(left[3], right[3]) - max(left[1], right[1]) < height * 2:
                continue
            gutter = (left[2] + right[0]) / 2
            if page_width * .28 <= gutter <= page_width * .72:
                gutters.add(round(gutter / max(1, page_width * .008)))

    choices = []
    for point in sorted(gutters):
        gutter = point * max(1, page_width * .008)
        left = sorted((rect for rect in fields if rect[2] < gutter), key=center)
        right = sorted((rect for rect in fields if rect[0] > gutter), key=center)
        if min(len(left),len(right)) < 5:
            continue

        # Pair adjacent lines at similar heights. A sustained sequence matters,
        # not a single alignment between running labels and page numbers.
        runs = []
        right_index = 0
        last_match = -1
        for a in left:
            y = center(a)
            while (right_index + 1 < len(right)
                   and abs(center(right[right_index + 1]) - y) <= abs(center(right[right_index]) - y)):
                right_index += 1
            b = right[right_index]
            if right_index == last_match or abs(center(b) - y) > 1.06 * height:
                continue
            last_match = right_index
            level = (y + center(b)) / 2
            if not runs or level - runs[-1][-1][0] > 5.75 * height:
                runs.append([])
            runs[-1].append((level, a, b))
        for run in runs:
            if len(run) < 5 or run[-1][0] - run[0][0] < height * 4:
                continue
            top = min(rect[1] for rect in run[0][1:])
            bottom = max(rect[3] for rect in run[-1][1:])
            crossing = [rect for rect, _ in lines if rect[0] < gutter < rect[2]]
            if any(rect[1] < bottom and rect[3] > top for rect in crossing):
                continue

            # Include short paragraph tails and paired headings. Stop at an
            # independent line rather than sweeping it into the screenshot.
            nearby = [(rect, text) for rect, text in lines if not rect[0] < gutter < rect[2]]
            for rect, _ in sorted(nearby, key=lambda row: center(row[0])):
                if rect[3] > bottom and bottom <= center(rect) <= bottom + 1.2 * height:
                    if any(block[0] <= (rect[0] + rect[2]) / 2 <= block[2]
                           and block[1] - height / 2 <= center(rect) <= block[3] + height / 2
                           for block in blocks):
                        bottom = rect[3]
            headings = [
                rect for rect, _ in nearby if rect[3] <= top and top - rect[3] <= height * 2.1
                and any(box["label"] == "paragraph_title"
                        and box["coordinate"][0] <= (rect[0] + rect[2]) / 2 <= box["coordinate"][2]
                        and box["coordinate"][1] <= center(rect) <= box["coordinate"][3]
                        for box in layout_boxes)
            ]
            for a in headings:
                for b in headings:
                    if a[2] < gutter < b[0] and abs(center(a) - center(b)) <= height:
                        top = min(top, a[1], b[1])

            # OCR boxes can overlap each other vertically, in particular when
            # a scan tilts. Include every overlapping row before setting the
            # crop edges so a line can never appear both cropped and as text.
            members = [rect for rect, _ in lines if rect[1] < bottom and rect[3] > top]
            bounds = (min(rect[1] for rect in members), max(rect[3] for rect in members))
            members = [rect for rect, _ in lines if rect[1] < bounds[1] and rect[3] > bounds[0]]
            left_edge = min(rect[0] for rect in members)
            right_edge = max(rect[2] for rect in members)
            top = min(rect[1] for rect in members)
            bottom = max(rect[3] for rect in members)
            left_right = max(rect[2] for rect in members if rect[2] < gutter)
            right_left = min(rect[0] for rect in members if rect[0] > gutter)
            if (right_left - left_right < page_width * .024
                    or any(rect[0] < gutter < rect[2] for rect in members)):
                continue

            # Keep a narrow strip around the OCR bounds, stopping before the
            # next recognised line. Use the original pixels, including the gutter.
            pad = max(2, round(height * .32))
            top_edge = max(0, top - pad, max(
                (rect[3] for rect, _ in lines if rect[3] <= top), default=0))
            bottom_edge = min(page_height, bottom + pad, min(
                (rect[1] for rect, _ in lines if rect[1] >= bottom), default=page_height))
            coordinate = [max(0, left_edge - pad), top_edge,
                          min(page_width, right_edge + pad), bottom_edge]
            if any(intersection_over_union(coordinate, region["coordinate"]) > 0
                   for region in visual_regions):
                continue
            l, t, r, b = coordinate
            if any(rect[0] < r and rect[2] > l and rect[1] < b and rect[3] > t
                   and not (l <= rect[0] and t <= rect[1] and rect[2] <= r and rect[3] <= b)
                   for rect, _ in lines):
                continue
            if box_area(coordinate) > page_width * page_height * .82:
                continue
            choices.append((len(run), coordinate))
    if not choices:
        return None
    _, coordinate = max(choices)
    # Leave ambiguous arrangements to ordinary review. Competing rectangles
    # that find the same column block may differ just at the line edges.
    if any(intersection_over_union(coordinate, other) < .8 for _, other in choices):
        return None
    return {"label": "columns", "coordinate": coordinate}


def mask_visual_regions(
    image_array: np.ndarray,
    regions: list[dict],
    padding: int = 4,
) -> np.ndarray:
    masked = image_array.copy()
    page_height, page_width = masked.shape[:2]
    for region in regions:
        x1, y1, x2, y2 = region["coordinate"]
        left = max(0, int(round(x1 - padding)))
        top = max(0, int(round(y1 - padding)))
        right = min(page_width, int(round(x2 + padding)))
        bottom = min(page_height, int(round(y2 + padding)))
        masked[top:bottom, left:right] = 255
    return masked
