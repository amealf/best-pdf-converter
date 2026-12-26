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

## Quick start

Give your PDF to a coding agent with this prompt. It works with **Codex**, [Claude Code](https://code.claude.com/docs/en/overview), [Google Antigravity](https://antigravity.google/), [Grok Build](https://x.ai/build), or any agent that can run shell commands and view images.

```text
Use https://github.com/amealf/best-pdf-converter to convert my PDF.
Follow AGENTS.md to handle setup, review every page, and return the final ZIP.
```

You get a ZIP with `reviewed.md`, its `images/` and a page-by-page `review.md`. No extra API key is needed. To try it first, use the two-page sample [examples/tables.pdf](examples/tables.pdf).

If you only want the local draft, with no agent review:

```sh
pip install -r requirements.txt
python convert.py "input.pdf" output
```

## Why we built it

Our team kept running into problems when we converted PDFs. Exponents disappeared, columns got mixed up, and tables lost their empty cells. OCR reported high confidence all the while. We kept fixing the process, one problem at a time.

Then language models got better at looking at pages. With one checking every page against the original, the process finally gave us results we were happy with.

It works in two steps. A local script reads the text and crops the pictures. Then your agent compares every page with the original and fixes what is wrong. We use the same approach in [PDF Done Right](https://pdfdoneright.com/) by [Flyway](https://theflyway.work/about), which also gives you Word and EPUB.

## Examples

### Exponents and fractions

On *OpenIntro Statistics*, PaddleOCR read `⅓ + ⅓ = ⅔` as `3 + 1 = 2` with **97.9% line confidence**. Checking the line against the page fixed it.

| Original PDF | PaddleOCR 3.8.0 | After agent review | Links |
| --- | --- | --- | --- |
| <img width="322" alt="Superscript on page 61" src="examples/math2.png"> | `104 = 10,000` | **10⁴ = 10,000** | [PDF p. 61](https://www.openintro.org/go/?id=os4_for_screen_reader#page=61)<br>[Converted](examples/formulas.md#page-61) |
| <img width="322" alt="Fractions on page 95" src="examples/math3.png"> | `3 + 1 = 2` | **⅓ + ⅓ = ⅔** | [PDF p. 95](https://www.openintro.org/go/?id=os4_for_screen_reader#page=95)<br>[Converted](examples/formulas.md#page-95) |

### Two columns

Read straight across, two columns turn into sentences that make no sense. The converter now finds the block and keeps it whole. The text above and below stays text.

| Before | Now |
| --- | --- |
| The ferry crew found a red mark just **The green clock by the ticket office** had stopped again. | <img width="410" src="examples/columns/images/p0001-01.png" alt="Two columns, Birch Point and South Harbour, kept side by side"> |

[Original PDF](examples/columns.pdf#page=1) · [Converted](examples/columns/book.md) · [About this example](examples/columns/README.md)

### Tables

Tables stay as images, so every number stays under its heading. This gives the best value for money. Turning a table into editable cells takes a stronger, more expensive model, and even then no one can guarantee that every number is right.

| Merged headers stay readable | Blank cells stay distinct from zero |
| --- | --- |
| ![East and West each span Dawn and Dusk](examples/tables/images/p0001-01.png) | ![Tuesday has a blank cell between 11 and 5](examples/tables/images/p0002-01.png) |
| Two columns are both labeled *Dawn*. Keeping the grouped header makes it clear that West → Dawn has **8 herons** and East → Dawn has **3**. | On Tuesday, Herons is blank (no observation) while Swans is **5**. On Wednesday, **0** means someone looked and saw none. |
| [PDF p. 1](examples/tables.pdf#page=1) · [Converted](examples/tables/book.md#counts-by-shore) | [PDF p. 2](examples/tables.pdf#page=2) · [Converted](examples/tables/book.md#missing-observations) |

### Charts and screenshots

Layout detectors often cut off axis labels and borders. The converter leaves extra room around each picture and trims only blank paper.

<img width="410" src="examples/result/images/p0001-01.png" alt="Bar chart with labels and values kept together">

[Original PDF](examples/pond.pdf#page=1) · [Converted chart in context](examples/result/book.md#the-evening-count)

A screenshot with a chart inside is saved once, as the full screen. That keeps details such as **Station B at 08:00** next to the chart.

<img width="300" src="examples/screen/images/p0001-01.png" alt="Full station screen with the chart inside">

[Original PDF](examples/screen.pdf) · [Reviewed copy](examples/screen/reviewed.md)

## How it works

1. **Local draft.** `convert.py` renders each page, finds tables, charts, screenshots and two-column blocks with `PP-DocLayout_plus-L` and OpenCV, and crops them from the original. `PP-OCRv6` reads the rest. Paragraphs are joined, and headers and page numbers are left out.
2. **Page review.** The agent follows [AGENTS.md](AGENTS.md) and compares each page with the draft. A page that matches stays unchanged. For the others, it fixes the text or crops the picture again with `review.py --box`.
3. **Final ZIP.** You get the reviewed copy, its images and a log of every page, including anything the agent couldn't read clearly.

## Which model to use

- [**GPT-6 Luna**](examples/crop-trial.md#gpt-6-luna) — best pick if you want to keep token costs low on long books.
- [**GPT-6.3 Astra Light**](examples/crop-trial.md#gpt-63-astra-light) — stronger first-pass accuracy on tricky crop boundaries and dense layouts.

---

[Report an issue](https://github.com/amealf/best-pdf-converter/issues/new) · [MIT License](LICENSE) · [Credits](CREDITS.md)
