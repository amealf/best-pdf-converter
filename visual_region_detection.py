from __future__ import annotations

import cv2
import numpy as np


VISUAL_LAYOUT_LABELS = {"image", "table"}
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
        if any(intersection_over_union(coordinate, item["coordinate"]) >= 0.72 for item in kept):
            continue
        kept.append(region)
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
