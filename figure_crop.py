"""Recall-first source crops: remove blank padding, never uncertain content."""
from __future__ import annotations

import cv2
import math
import numpy as np
from PIL import ImageOps


def prepare_figure_crop(image, coordinate, padding=18, excluded_boxes=(), neighbor_figures=(),
                        captions=(), *, fixed_bounds=False):
    width, height = image.size
    x0, y0, x1, y1 = map(float, coordinate)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(width, x1), min(height, y1)
    if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
        raise ValueError(f"Invalid figure coordinates: {coordinate}")
    margin = max(0, int(padding))
    # A column region is already sized against surrounding OCR lines. Keep
    # the usual white display border without borrowing additional page pixels.
    x_margin = 0 if fixed_bounds else max(margin, math.ceil((x1-x0) * .06))
    y_margin = 0 if fixed_bounds else max(margin, math.ceil((y1-y0) * .06))
    bounds = [max(0, math.floor(x0)-x_margin), max(0, math.floor(y0)-y_margin),
              min(width, math.ceil(x1)+x_margin), min(height, math.ceil(y1)+y_margin)]
    requested_bounds = list(bounds)
    proposed = list(bounds)
    for box in excluded_boxes:
        bx0, by0, bx1, by1 = box
        if bx0 < x1 and bx1 > x0:
            if by1 <= y0:
                proposed[1] = max(proposed[1], min(math.floor(y0), math.ceil(by1)+1))
            elif by0 >= y1:
                proposed[3] = min(proposed[3], max(math.ceil(y1), math.floor(by0)-1))
        if by0 < y1 and by1 > y0:
            if bx1 <= x0:
                proposed[0] = max(proposed[0], min(math.floor(x0), math.ceil(bx1)+1))
            elif bx0 >= x1:
                proposed[2] = min(proposed[2], max(math.ceil(x1), math.floor(bx0)-1))
    for bx0, by0, bx1, by1 in neighbor_figures:
        if bx0 < x1 and bx1 > x0:
            if by1 <= y0:
                proposed[1] = max(proposed[1], math.floor((by1 + y0) / 2))
            elif by0 >= y1:
                proposed[3] = min(proposed[3], math.ceil((y1 + by0) / 2))
        if by0 < y1 and by1 > y0:
            if bx1 <= x0:
                proposed[0] = max(proposed[0], math.floor((bx1 + x0) / 2))
            elif bx0 >= x1:
                proposed[2] = min(proposed[2], math.ceil((x1 + bx0) / 2))
    pixels = np.asarray(image.convert("RGB"))
    blocked_trims = []
    strips = [(bounds[0], bounds[1], proposed[0], bounds[3]),
              (bounds[0], bounds[1], bounds[2], proposed[1]),
              (proposed[2], bounds[1], bounds[2], bounds[3]),
              (bounds[0], proposed[3], bounds[2], bounds[3])]
    for side, (left, top, right, bottom) in enumerate(strips):
        strip = pixels[top:bottom, left:right]
        if strip.size and np.any(strip < 250):
            blocked_trims.append(side)
        else:
            bounds[side] = proposed[side]
    # A generous bottom margin can include the caption that OCR already transcribed.
    # Cut it only across an empty gutter, outside the model's detected figure.
    caption_cut = False
    for left,top,right,_ in captions:
        if not (left < x1 and right > x0 and y1+4 < top < bounds[3]):
            continue
        start,stop=math.ceil(y1),int(top)
        blank=np.all(pixels[start:stop,bounds[0]:bounds[2]] >= 250,axis=(1,2))
        if len(blank)>=5:
            rows=np.flatnonzero(np.convolve(blank.astype(int),np.ones(5,dtype=int),'valid')==5)
            if rows.size:
                bounds[3]=start+int(rows[-1])+2
                caption_cut=True
                if 3 in blocked_trims:
                    blocked_trims.remove(3)
    # A line of separately transcribed text can straddle the outer padding.
    # Keep its entire line outside the image only when there is a clear gap.
    separated_lines = []
    for left,top,right,bottom in excluded_boxes:
        if right <= x0 or left >= x1:
            continue
        if top <= bounds[1] < bottom and bottom+5 <= y0:
            side, start, stop = 1, math.ceil(bottom), math.floor(y0)
        elif top < bounds[3] <= bottom and y1+5 <= top:
            side, start, stop = 3, math.ceil(y1), math.floor(top)
        else:
            continue
        blank = np.all(pixels[start:stop,bounds[0]:bounds[2]] >= 250,axis=(1,2))
        if len(blank) < 5:
            continue
        gaps = np.flatnonzero(np.convolve(blank.astype(int),np.ones(5,dtype=int),'valid')==5)
        if gaps.size:
            bounds[side] = start+int(gaps[0 if side == 1 else -1])+2
            separated_lines.append(side)
            if side in blocked_trims:
                blocked_trims.remove(side)
    crop = image.crop(tuple(bounds)).convert("RGB")
    gray = cv2.cvtColor(np.asarray(crop), cv2.COLOR_RGB2GRAY)
    foreground = cv2.findNonZero((gray < 250).astype(np.uint8))
    touches_edge = False
    content_bounds = list(bounds)
    if foreground is not None:
        left, top, content_width, content_height = cv2.boundingRect(foreground)
        right, bottom = left+content_width, top+content_height
        touches_edge = left == 0 or top == 0 or right == crop.width or bottom == crop.height
        # Trim only blank padding outside the detected figure, never its interior.
        left = min(left, max(0, math.floor(x0)-bounds[0]))
        top = min(top, max(0, math.floor(y0)-bounds[1]))
        right = max(right, min(crop.width, math.ceil(x1)-bounds[0]))
        bottom = max(bottom, min(crop.height, math.ceil(y1)-bounds[1]))
        crop = crop.crop((left, top, right, bottom))
        content_bounds = [bounds[0]+left, bounds[1]+top, bounds[0]+right, bounds[1]+bottom]
    crop = ImageOps.expand(crop, border=margin, fill="white")
    return crop, {"crop_coordinate": content_bounds, "display_border": margin,
                  "priority": "figure_recall", "requested_coordinate": requested_bounds,
                  "separated_caption": caption_cut, "separated_lines": separated_lines, "adaptive_margin": [x_margin, y_margin], "content_trim_blocked_sides": blocked_trims,
                  "content_touches_source_crop_edge": touches_edge,
                  "size": list(crop.size)}
