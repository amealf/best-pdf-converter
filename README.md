<h1 align="center">Best PDF Converter</h1>
<p align="center">Local text recognition with PaddleOCR. Page-by-page review by an AI agent.</p>
<p align="center">
  <a href="README.md">English</a> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a>
</p>
<p align="center">
  <a href="AGENTS.md"><img alt="Agent workflow" src="https://img.shields.io/badge/Agent-workflow-116B59?style=flat-square"></a>
  <a href="requirements.txt"><img alt="PaddleOCR 3.7.0" src="https://img.shields.io/badge/PaddleOCR-3.7.0-245AC2?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-586579?style=flat-square"></a>
</p>

## Quick start

Running the OCR models requires at least 8 GB of memory and 2 GB of free disk space. For large volumes, or if your computer does not meet these requirements, use [our online service](https://pdfdoneright.com/).

Send your PDF to an AI agent with the prompt below. It works with [GPT](https://learn.chatgpt.com/docs), [Claude Code](https://code.claude.com/docs/en/overview), [Google Antigravity](https://antigravity.google/), [Grok Build](https://x.ai/build), and other agents that can run commands and view images.

```text
Use https://github.com/amealf/best-pdf-converter to convert this PDF.
First check that my computer meets the requirements, then follow AGENTS.md.
Check every page against the original, and return the final ZIP.
```

The result is a ZIP with the reviewed text in `reviewed.md`, the pictures in `images/` and a page-by-page log in `review.md`. No extra API key is required. To try it first, use the two-page sample [examples/tables.pdf](examples/tables.pdf).

If you only need the OCR draft, without AI review:

```sh
pip install -r requirements.txt
python convert.py "input.pdf" output
```

## Background

We ran into a large number of errors when converting PDFs, such as lost superscripts, mixed-up columns and misread tables. All the while, the OCR models still reported high confidence.

Advances in both OCR models and LLMs have solved every problem we ran into. OCR reads text more accurately, and an LLM can now check every page against the original. The rules we wrote while solving these problems can also be reused directly.

We are open-sourcing the entire workflow and hope it helps others facing the same problems.

We take the same approach at [PDF Done Right](https://pdfdoneright.com/). If your computer does not meet the requirements, you have many PDFs to convert, or you need something tailored, please contact us [through the website](https://pdfdoneright.com/support.html#review).

## Examples

### Superscripts and fractions

In *OpenIntro Statistics*, PP-OCRv6 Medium read `⅓ + ⅓ = ⅔` as `3 + 1 = 2` with **97.9% confidence** for the line. The AI review corrected it against the original page.

| Original PDF | PP-OCRv6 Medium | After AI review | Links |
| --- | --- | --- | --- |
| <img width="322" alt="Superscript on page 61" src="examples/math2.png"> | `104 = 10,000` | **10⁴ = 10,000** | [PDF p. 61](https://www.openintro.org/go/?id=os4_for_screen_reader#page=61)<br>[Converted](examples/formulas.md#page-61) |
| <img width="322" alt="Fractions on page 95" src="examples/math3.png"> | `3 + 1 = 2` | **⅓ + ⅓ = ⅔** | [PDF p. 95](https://www.openintro.org/go/?id=os4_for_screen_reader#page=95)<br>[Converted](examples/formulas.md#page-95) |

### Two columns

Two-column text is kept as one image, so the columns never mix.

| Original page | Best PDF Converter |
| --- | --- |
| <img width="395" src="examples/compare/columns-page.png" alt="Original page with a title and two columns"> | **Birch Point**<br>Outbound walk and return journey<br><br><img width="395" src="examples/columns/images/p0001-01.png" alt="The two columns kept side by side"> |

PP-OCRv6 Medium result without separating the columns:

> The ferry crew found a red mark just The green clock by the ticket office had stopped again. I set my watch by the above the morning tide. A second line was still under water. The newer of the radio and asked the porter to call when two marks had been cut into the cedar the next train arrived.

[Original PDF](examples/columns.pdf#page=1) · [Converted](examples/columns/book.md) · [About this example](examples/columns/README.md)

### Tables

This page from *OpenIntro Statistics* has two tables.

| Original page | Best PDF Converter |
| --- | --- |
| <img width="395" src="examples/compare/table-page.png" alt="Original page with Figures 2.17 and 2.18"> | <img width="395" src="examples/openintro/images/p0070-01.png" alt="Figure 2.17 with its grouped header"><br>Figure 2.17: A contingency table for app_type<br>and homeownership.<br><br><img width="190" src="examples/openintro/images/p0070-02.png" alt="Figure 2.18 with each count beside its label"><br>Figure 2.18: A table summarizing the frequencies<br>of each value for the homeownership variable. |

PP-OCRv6 Medium result:

```text
homeownership rent mortgage own Total individual 3496 3839 1170 8505
app-type joint 362 950 183 1495 Total 3858 4789 1353 10000

homeownership Count rent 3858 mortgage 4789 1353 own Total 10000
```

Every number was read correctly, but the table structure was lost. In the first table, `app-type` landed among the numbers, and nothing shows that `homeownership` covers three columns. In the second, `1353` came before `own`.

[Original PDF, p. 70](https://www.openintro.org/go/?id=os4_for_screen_reader#page=70) · [About this example](examples/openintro/README.md#page-70)

Empty cells are even easier to get wrong. In this table, a blank means no count was recorded that day.

| Original page | PP-OCRv6 Medium |
| --- | --- |
| <img width="380" src="examples/compare/blank-page.png" alt="Original page where Tuesday has no heron count"> | `Day Ducks Herons Swans`<br>`Mon 8 2 3`<br>`Tue 11 5`<br>`Wed 9 0 4` |

From the text alone, Tuesday appears to have **11 ducks and 5 herons**. The 5 is actually the number of swans. Keeping the table as an image avoids this mistake.

[Original PDF](examples/tables.pdf#page=2) · [Converted](examples/tables/book.md#missing-observations)

#### Why tables stay as images

<table>
<tr>
<td width="290" align="center" valign="top">
<br><img src="docs/icons/aligned.svg" width="52" alt=""><br><br>
<b>Accurate positions</b><br>
Every number stays<br>under its heading<br><br>
</td>
<td width="290" align="center" valign="top">
<br><img src="docs/icons/faithful.svg" width="52" alt=""><br><br>
<b>True to the original</b><br>
Merged headers, empty cells<br>and notes are all kept<br><br>
</td>
<td width="290" align="center" valign="top">
<br><img src="docs/icons/local.svg" width="52" alt=""><br><br>
<b>No extra cost</b><br>
Cropped locally,<br>with no model calls<br><br>
</td>
</tr>
</table>

Converting tables into editable cells requires a stronger, more expensive model, and the result still can't be guaranteed. For reading and reference, images are the best value.

> **Note:** Numbers inside a table can't be searched, copied or edited, and screen readers can't read them. The surrounding text and most table captions remain searchable.

### Charts

PP-OCRv6 Medium reads the numbers in a chart but loses the graphic.

| Original page | Best PDF Converter |
| --- | --- |
| <img width="395" src="examples/compare/chart-page.png" alt="Original page with two histograms"> | <img width="395" src="examples/openintro/images/p0061-01.png" alt="Both histograms with their axes and labels"><br><img width="395" src="examples/openintro/images/p0061-02.png" alt="The caption, with the exponent intact"> |

PP-OCRv6 Medium result:

```text
3000 1000 2500 rency 2000 Frequency 1500 500 1000 500 0 0
0m 2m 4m 6m 8m 10m 2 3 4 5 6 7 Population (m = millions) log1o(Population) (a) (b)
```

[Original PDF, p. 61](https://www.openintro.org/go/?id=os4_for_screen_reader#page=61) · [About this example](examples/openintro/README.md#page-61) · [A screenshot with a chart inside](examples/screen/README.md)

### Test results

We have 88 test cases. After AI review, every item below was correct.

| What we checked | PP-OCRv6 Medium | After GPT-6 Luna max review |
| --- | ---: | ---: |
| Raised reference numbers | 0 / 8 | **8 / 8** |
| Powers and fractions | 0 / 8 | **8 / 8** |
| Two-column reading order | 0 / 16 | **16 / 16** |
| Web addresses split across lines | 0 / 8 | **8 / 8** |
| Long passages from an 1859 book | 12 / 15 | **15 / 15** |
| Negative amounts | 8 / 8 | 8 / 8 |

**[More model comparisons →](https://pdfdoneright.com/guides/ocr-model-comparison.html)** &nbsp;·&nbsp; **[All cases →](https://pdfdoneright.com/cases.html)**

## How it works

1. **Recognize.** Read the text locally and crop tables, charts and screenshots as images.
2. **Check.** AI compares every page with the original. Matching pages stay unchanged.
3. **Correct.** Pages with problems are fixed and checked again.
4. **Package.** The text, images and review log go into one ZIP.

[Full details](docs/how-it-works.md)

There are two options for step 2.

### Option 1: An LLM checks every page

This project uses this option, with your own AI agent doing the check. It costs slightly more, but makes little difference if you already have a subscription plan.

```mermaid
flowchart LR
    A["Original page<br/>and draft"] --> B["<b>LLM</b><br/>checks every page"]
    B --> C{"Match?"}
    C -->|Yes| D["Keep the draft"]
    C -->|In question| E["LLM corrects and<br/>checks again"]
    D --> F["Done"]
    E --> F
```

### Option 2: A Decisions API screens first

PDF Done Right uses this option for lower cost and faster results. The LLM only handles pages in question.

```mermaid
flowchart LR
    A["Original page<br/>and draft"] --> B["<b>Decisions API</b><br/>checks every page"]
    B --> C{"Match?"}
    C -->|Yes| D["Keep the draft"]
    C -->|In question| E["LLM corrects and<br/>checks again"]
    D --> F["Done"]
    E --> F
```

## Recommended models

These recommendations come from our own hands-on experience.

- **[GPT-6 Luna max](examples/crop-trial.md#gpt-6-luna)** is our first choice. It offers the best value, and its accuracy fully meets our needs.
- **[GPT-6.3 Astra Light](examples/crop-trial.md#gpt-63-astra-light)** suits work that demands the highest precision, at [about 80 times the price of Luna](https://developers.openai.com/api/docs/pricing) per token.

## Conversion and custom services

- **Online conversion.** Upload a PDF to [PDF Done Right](https://pdfdoneright.com/) to get Word, EPUB and Markdown files, with every page checked by AI. The first 30 pages are free.
- **Custom service.** For large volumes or strict accuracy requirements, [contact us](https://pdfdoneright.com/support.html#review) for a tailored plan.

**$1 per 100 pages**, up to A4 size.

---

[Report an issue](https://github.com/amealf/best-pdf-converter/issues/new) · [MIT License](LICENSE) · [Credits](CREDITS.md)
