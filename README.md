# PDF Free Convert

Turn a scanned book into **clean text and illustrated Markdown** on your own computer. Run one command for the whole PDF. Keep the chart between the paragraphs that explain it, with its labels, legend and numbers still together.

[Open the two-page PDF](examples/pond.pdf) · [Read the converted book](examples/result/book.md) · [See the plain text](examples/result/book.txt)

| Page 1 · chart | Page 2 · table |
| --- | --- |
| ![Dusk counts for ducks, herons and swans](examples/result/images/p0001-01.png) | ![Dawn and dusk counts in a ruled table](examples/result/images/p0002-01.png) |

These are the actual PNGs from the sample run. Both visuals came through intact. The text file contains the surrounding prose, with no stray rows of numbers from the chart or table.

## Try it

Use 64-bit Python 3.12 and Git. Tested on Windows x64 with CPU inference.

~~~sh
git clone https://github.com/amealf/pdf-free-convert.git
cd pdf-free-convert
python -m venv .venv
~~~

Activate with `.\.venv\Scripts\Activate.ps1` on Windows PowerShell or `source .venv/bin/activate` on macOS/Linux. Then run:

~~~sh
python -m pip install -r requirements.txt
python convert.py examples/pond.pdf output
~~~

The first run needs internet access to fetch the Paddle models. Conversion runs locally without an API key. For your own book, run `python convert.py "My Book.pdf" "My Book output"`. Choose a **new directory** for each run to keep earlier results safe.

Open `book.md` in a Markdown viewer and keep the `images/` folder beside it. Use `book.txt` for search or editing. Each line of [pages.jsonl](examples/result/pages.jsonl) records one page, its rendered dimensions and the crop coordinates in pixels from the top left. Check crops marked `content_touches_source_crop_edge` for possible clipping.

## Why the pictures stay together

A single diagram can be built from dozens of PDF objects. The converter renders each page first, finds visual regions with a layout model and connected components, then cuts them from that rendering. This keeps vector lines, raster images and printed labels together. It leaves room around each detection and trims blank margins conservatively.

A separate copy of the page has those regions masked before OCR. The converter skips detected running headers and footers, joins nearby text lines and inserts the crops back into top-to-bottom reading order.

## What a second look can catch

Both lines below scored **over 97%** in an earlier PaddleOCR run. Both changed the math. In a separate experiment, a large language model (LLM) reviewed each line against its original page crop. You can check the corrections directly below.

| Original page detail | Plain OCR | OCR + experimental LLM review |
| --- | --- | --- |
| ![Page 61, exponent four](examples/math2.png) | 104 = 10,000 | **10⁴ = 10,000** |
| ![Page 95, addition of fractions](examples/math3.png) | 3 + 1 = 2 | **⅓ + ⅓ = ⅔** |

On page 61, the superscript became a regular digit (97.6% line confidence). On page 95, the fraction bars disappeared (97.9%). These are two selected errors from a GPU run using PaddleOCR 3.8.0 and PP-OCRv6 medium. Confidence describes the OCR line, not overall accuracy. **The command above runs local OCR and cropping only.** The experimental reviewer is separate.

[Check the source PDF](https://www.openintro.org/go?id=os4_for_screen_reader) · *OpenIntro Statistics*, 4th edition, David M. Diez, Mine Çetinkaya-Rundel and Christopher D. Barr, printed pages 61 and 95. The two cropped excerpts and their transcriptions are shared under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) following [OpenIntro’s license guidance](https://openintro.org/go/?id=license).

## Limits

Upright, single-column books work best. Columns and sidebars can interleave. Small figures, full-page illustrations and screenshots that resemble body text can be missed or split. A false detection can hide prose from OCR. Tables stay as images. Check equations, unusual symbols and important numbers against the PDF. Every page goes through OCR, even when it has a text layer.

## License and dependencies

[MIT](LICENSE) covers the code and original pond example. The two textbook excerpts have the separate license above.

PaddlePaddle, PaddleOCR, PaddleX and OpenCV use Apache 2.0, NumPy uses BSD-3-Clause and Pillow uses MIT-CMU. pypdfium2 offers Apache 2.0 or BSD-3-Clause with separate PDFium and third-party notices. Dependencies and weights are distributed separately under their own terms. The models are PP-DocLayout_plus-L, PP-OCRv6_medium_det and PP-OCRv6_medium_rec.
