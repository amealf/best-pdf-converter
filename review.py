"""Render one original page or a replacement crop for visual review."""
import argparse
from pathlib import Path

import pypdfium2 as pdf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("page", type=int, help="One-based PDF page number")
    parser.add_argument("png", type=Path, help="New PNG file")
    parser.add_argument("--box", type=int, nargs=4, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    args = parser.parse_args()
    with pdf.PdfDocument(args.source) as doc:
        if not 1 <= args.page <= len(doc):
            parser.error("Page outside document")
        page = doc[args.page - 1]
        scale = min(4, 3600 / max(page.get_size()))
        image = page.render(scale=scale).to_pil().convert("RGB")
    if args.box:
        left, top, right, bottom = args.box
        if not (0 <= left < right <= image.width and 0 <= top < bottom <= image.height):
            parser.error("Box outside rendered page")
        image = image.crop(args.box)
    with args.png.open("xb") as stream:
        image.save(stream, format="PNG")


if __name__ == "__main__":
    main()
