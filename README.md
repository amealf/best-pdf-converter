<h1 align="center">Best PDF Converter</h1>
<p align="center">Local PaddleOCR for the first draft. A vision-capable coding agent to check every page.</p>
<p align="center">
  <a href="README.md">English</a> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a>
</p>
<p align="center">
  <a href="AGENTS.md"><img alt="Agent workflow" src="https://img.shields.io/badge/Agent-workflow-116B59?style=flat-square"></a>
  <a href="requirements.txt"><img alt="PaddleOCR 3.7.0" src="https://img.shields.io/badge/PaddleOCR-3.7.0-245AC2?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-586579?style=flat-square"></a>
</p>

Best PDF Converter is the open-source companion to [PDF Done Right](https://pdfdoneright.com/) by [Flyway](https://theflyway.work/about). Use this repository to create illustrated Markdown locally, or use the web app for Word, EPUB and Markdown with images.

Converting a scanned textbook or technical PDF to Markdown usually breaks down in predictable ways. Pure OCR is fast, but it fails quietly—dropping exponents, flattening fractions, and scrambling multi-row tables while reporting high confidence. Feeding raw pages straight into a vision model gets expensive fast and risks skipped lines or rewritten prose.

This repo splits the work in two:

1. **Local scripts (`convert.py`)** run PaddleOCR to extract the body text and crop tables, charts, and screenshots straight out of the source PDF as PNGs.
2. **Your coding agent (`AGENTS.md`)** opens the rendered pages alongside the draft, fixes formulas and reading order, removes duplicate crops, and re-crops anything that got clipped.

**Review policy.** Compare every page with its source before editing. Keep a matching draft unchanged. Inspect flagged text or layout against the page, verify repairs and report any unresolved pages. The hosted PDF Done Right workflow uses a Decisions first pass. This local workflow uses your agent and requires no additional API key.

Here is why the second pass matters. On *OpenIntro Statistics*, PaddleOCR read `⅓ + ⅓ = ⅔` as `3 + 1 = 2` with **97.9% line confidence**:

| Original PDF | PaddleOCR 3.8.0 | After agent review | Links |
| --- | --- | --- | --- |
| <img width="322" alt="Superscript on page 61" src="examples/math2.png"> | `104 = 10,000` | **10⁴ = 10,000** | [PDF p. 61](https://www.openintro.org/go/?id=os4_for_screen_reader#page=61)<br>[Converted](examples/formulas.md#page-61) |
| <img width="322" alt="Fractions on page 95" src="examples/math3.png"> | `3 + 1 = 2` | **⅓ + ⅓ = ⅔** | [PDF p. 95](https://www.openintro.org/go/?id=os4_for_screen_reader#page=95)<br>[Converted](examples/formulas.md#page-95) |

## Quick start

Give your agent your PDF (attached or as a local path) along with this prompt. Works with **Codex**, [Claude Code](https://code.claude.com/docs/en/overview), [Google Antigravity](https://antigravity.google/), [Grok Build](https://x.ai/build), or any agent that can run shell commands and view images.

```text
Use https://github.com/amealf/best-pdf-converter to convert my PDF.
Follow AGENTS.md to handle setup, review every page, and return the final ZIP.
```

[AGENTS.md](AGENTS.md) walks the agent through setting up Python 3.12, running the local converter, reviewing pages in small batches, and packaging the final ZIP (`reviewed.md`, linked `images/`, and a page-by-page `review.md`).

If you only want the raw local draft without agent review:

```sh
pip install -r requirements.txt
python convert.py "input.pdf" output
```

## Tables, charts, and screenshots

### Keep complex tables as images

Markdown tables fall apart on merged headers, nested columns, and blank cells. To preserve exact layout, `convert.py` detects each table, masks it out before text recognition, and embeds the original crop directly in the Markdown. During review, the agent checks that headers, borders, and the bottom row are all intact.

Both tables below came straight out of the local converter and needed no re-cropping:

| Merged headers stay readable | Blank cells stay distinct from zero |
| --- | --- |
| ![East and West each span Dawn and Dusk](examples/tables/images/p0001-01.png) | ![Tuesday has a blank cell between 11 and 5](examples/tables/images/p0002-01.png) |
| Two columns are both labeled *Dawn*. Keeping the grouped header makes it clear that West → Dawn has **8 herons** and East → Dawn has **3**. | On Tuesday, Herons is blank (no observation) while Swans is **5**. On Wednesday, **0** means someone looked and saw none. |
| [PDF p. 1](examples/tables.pdf#page=1) · [Converted](examples/tables/book.md#counts-by-shore) | [PDF p. 2](examples/tables.pdf#page=2) · [Converted](examples/tables/book.md#missing-observations) |

### Pad charts conservatively, clean up duplicates in review

Layout detectors frequently slice off axis labels or chart borders. `figure_crop.py` pads crops generously and only trims pure white margin, so labels and axes survive the first pass:

<img width="410" src="examples/result/images/p0001-01.png" alt="Bar chart with labels and values kept together">

[Original PDF](examples/pond.pdf#page=1) · [Converted chart in context](examples/result/book.md#the-evening-count)

The trade-off with recall-first detection is occasional nested duplicates. When a UI screenshot contains a chart inside it, the detector may save the full screenshot *and* crop the inner chart again. During review, the agent compares the draft against the rendered page, keeps the full screenshot (preserving surrounding UI context like **Station B at 08:00**), and drops the redundant inner crop:

| Keep the full screenshot | Drop the duplicate inner crop |
| --- | --- |
| <img width="238" src="examples/screen/images/p0001-01.png" alt="Full station screen"> | <img width="238" src="examples/screen/images/p0001-02.png" alt="Repeated chart alone"> |

[Original PDF](examples/screen.pdf) · [Draft](examples/screen/draft.md) · [Reviewed copy](examples/screen/reviewed.md)

## How it works

1. **Local draft (`convert.py`)** — Renders each page with `pypdfium2` (up to 3600 px on the long edge), detects visual regions with `PP-DocLayout_plus-L` plus OpenCV connected components, masks them out, and runs `PP-OCRv6` on the remaining text. Writes `book.md`, `book.txt`, `pages.jsonl`, and `images/`.
2. **Visual review (`review.py` + `AGENTS.md`)** — Copies `book.md` to `reviewed.md` so the draft stays untouched. The agent renders original pages in batches of up to four, checks formulas, reading order, and image edges, and runs `review.py --box` to re-crop anything clipped or missed.
3. **Packaged output** — Bundles `reviewed.md`, all referenced images, and a `review.md` log listing page coverage and anything the agent could not read clearly.

## Which model to use

- [**GPT-6 Luna**](examples/crop-trial.md#gpt-6-luna) — best pick if you want to keep token costs low on long books.
- [**GPT-6.3 Astra Light**](examples/crop-trial.md#gpt-63-astra-light) — stronger first-pass accuracy on tricky crop boundaries and dense layouts.

## Try a small sample first

Before running a 400-page textbook, hand your agent the 2-page sample in [examples/tables.pdf](examples/tables.pdf) with the prompt above. Open `reviewed.md` to check the table crops and `review.md` to see how page notes look, then try one hard chapter from your own PDF.

---

[Report an issue](https://github.com/amealf/best-pdf-converter/issues/new) · [MIT License](LICENSE) · [Credits](CREDITS.md)
