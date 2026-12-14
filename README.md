<h1 align="center">Best PDF Converter</h1>
<p align="center"><strong>Turn a whole PDF into illustrated Markdown. Let Codex check every page.</strong></p>
<p align="center">
  <a href="README.md">English</a> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a>
</p>
<p align="center">
  <a href="AGENTS.md"><img alt="Codex workflow" src="https://img.shields.io/badge/Codex-agent%20workflow-116B59?style=flat-square"></a>
  <a href="requirements.txt"><img alt="PaddleOCR 3.7.0" src="https://img.shields.io/badge/PaddleOCR-3.7.0-245AC2?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-586579?style=flat-square"></a>
</p>

**PaddleOCR read “3 + 1 = 2” with 97.9% line confidence.** We think this may be the best PDF converter for scanned textbooks. See what a second look at the page catches.


| Original PDF | PaddleOCR 3.8.0 | After LLM review | Compare |
| --- | --- | --- | --- |
| <img width="322" alt="Superscript on page 61" src="examples/math2.png"> | 104 = 10,000 | **10⁴ = 10,000** | [Original PDF](https://www.openintro.org/go/?id=os4_for_screen_reader#page=61)<br>[Converted](examples/formulas.md#page-61) |
| <img width="322" alt="Fractions on page 95" src="examples/math3.png"> | 3 + 1 = 2 | **⅓ + ⅓ = ⅔** | [Original PDF](https://www.openintro.org/go/?id=os4_for_screen_reader#page=95)<br>[Converted](examples/formulas.md#page-95) |

## Give your agent one prompt

Attach your PDF in Codex and paste this. Use an agent with web access, a terminal and image viewing. It handles setup for you.

```text
Use https://github.com/amealf/best-pdf-converter to convert my attached PDF.
Read AGENTS.md and handle setup. Review every page against the original.
Fix equations and keep charts, tables and screenshots in reading order.
Flag unclear details. Return a ZIP with reviewed.md and its images.
```

## Why it works

**Equations.** The converter uses PaddleOCR 3.7.0 (PP-OCRv6 medium) for a first draft. Codex checks digit positions against the page. In the [3.8.0 experiment above](examples/formulas.md), an LLM restored a superscript and three fraction bars.

**Charts and tables.** Ordinary OCR turns the table below into “Visit Ducks Herons Dawn 12 3 Dusk 18 4”. Which count belongs to which bird?

We crop each visual from the original page, mask it during OCR, then put it back between paragraphs. Codex checks labels, rows and edges against the PDF and can recrop a missed or split image. The two examples below came straight from the converter.

| Chart · labels stay with their bars | Table · rows stay under their headers |
| --- | --- |
| ![Evening bird count](examples/result/images/p0001-01.png) | ![Bird counts by time](examples/result/images/p0002-01.png) |
| [Original PDF](examples/pond.pdf#page=1) · [Converted](examples/result/book.md#the-evening-count) | [Original PDF](examples/pond.pdf#page=2) · [Converted](examples/result/book.md#two-visits-to-the-pond) |

## Project files

[AGENTS.md](AGENTS.md) guides the agent. [convert.py](convert.py) drafts the book, [visual_region_detection.py](visual_region_detection.py) finds visuals, [figure_crop.py](figure_crop.py) crops them and [review.py](review.py) renders pages for inspection.

[MIT license](LICENSE) · [Dependencies and OpenIntro credits](CREDITS.md)

## Which model should I use?

Based on our own conversions, we recommend **GPT-6 Luna** for a tight budget and **GPT-6.3 Astra Light** for a closer review.
