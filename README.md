<h1 align="center">Best PDF Converter</h1>
<p align="center"><strong>PaddleOCR drafts the book. A vision-capable LLM checks it page by page.</strong></p>
<p align="center">
  <a href="README.md">English</a> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a>
</p>
<p align="center">
  <a href="AGENTS.md"><img alt="Agent workflow" src="https://img.shields.io/badge/Agent-workflow-116B59?style=flat-square"></a>
  <a href="requirements.txt"><img alt="PaddleOCR 3.7.0" src="https://img.shields.io/badge/PaddleOCR-3.7.0-245AC2?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-586579?style=flat-square"></a>
</p>

This repository gives your agent a workflow, a ready-to-use prompt and Python tools to turn a whole PDF into illustrated Markdown. We think it shines on scanned textbooks, where one lost mark changes the answer.

**PaddleOCR read “3 + 1 = 2” with 97.9% line confidence.** Here’s what a second look caught.

| Original PDF | PaddleOCR 3.8.0 | After LLM review | Compare |
| --- | --- | --- | --- |
| <img width="322" alt="Superscript on page 61" src="examples/math2.png"> | 104 = 10,000 | **10⁴ = 10,000** | [Original PDF](https://www.openintro.org/go/?id=os4_for_screen_reader#page=61)<br>[Converted](examples/formulas.md#page-61) |
| <img width="322" alt="Fractions on page 95" src="examples/math3.png"> | 3 + 1 = 2 | **⅓ + ⅓ = ⅔** | [Original PDF](https://www.openintro.org/go/?id=os4_for_screen_reader#page=95)<br>[Converted](examples/formulas.md#page-95) |

## Keep the table as a single image

The converter locates the table, crops it from the original page as a PNG and masks that area during text recognition. The agent checks that the entire table fits inside the crop, from the top header to the last row. These are the actual images embedded in the Markdown.

| How many herons were on the west shore at dawn? | Which birds does the 5 on Tuesday refer to? |
| --- | --- |
| ![East and West each span Dawn and Dusk](examples/tables/images/p0001-01.png) | ![Tuesday has a blank cell between 11 and 5](examples/tables/images/p0002-01.png) |
| **8 herons.** Follow West → Dawn down to Herons. The other Dawn column gives 3. | **5 swans.** The heron count is blank. Wednesday’s zero means someone looked and saw none. |
| [Original PDF · p. 1](examples/tables.pdf#page=1) · [Converted](examples/tables/book.md#counts-by-shore) | [Original PDF · p. 2](examples/tables.pdf#page=2) · [Converted](examples/tables/book.md#missing-observations) |

## One prompt for your agent

Attach the PDF or give its local path. Try **Codex**, [Claude Code](https://code.claude.com/docs/en/overview), [Google Antigravity](https://antigravity.google/) or [Grok Build](https://x.ai/build). Any agent that can download files, run commands and inspect images can follow the same instructions.

```text
Use https://github.com/amealf/best-pdf-converter to convert my PDF.
Read AGENTS.md and handle setup. Compare every page with the original.
Check equations. Keep each table as one complete image. Place figures and
screenshots in reading order, remove duplicates and flag uncertainties.
Return a ZIP with reviewed.md, its images and review.md.
```

## From PDF to reviewed book

1. **Draft locally.** The prompt sends your agent to [AGENTS.md](AGENTS.md) for setup and review instructions. The scripts run PaddleOCR 3.7.0 on PaddlePaddle 3.2.2. They crop visuals from each rendered page, mask them during text recognition and insert the images back into `book.md`.
2. **Review against the PDF.** Your agent supplies the vision-capable language model (LLM). It opens each page and checks equations, reading order and image edges. In the [PaddleOCR 3.8.0 experiment](examples/formulas.md), visual review restored a superscript and three fraction bars.
3. **Deliver a reading copy.** The agent corrects a copy of the draft and recrops incomplete visuals. The ZIP contains `reviewed.md`, the linked images and a page-by-page review log. Running `convert.py` alone produces the draft.

The two tables above and the chart below came straight from the converter. All three kept their labels and borders on the first pass.

<img width="410" src="examples/result/images/p0001-01.png" alt="Bar chart with labels and values kept together">

[Original PDF](examples/pond.pdf#page=1) · [Converted chart in context](examples/result/book.md#the-evening-count)

## One screenshot, two copies of the chart

The exercise asks which station was selected and when the reading was taken. The draft included the whole screen and then repeated the chart inside it. The reviewed copy keeps the full screen once, so the reader can see **Station B at 08:00**.

| Keep the whole screen | Drop the duplicate crop |
| --- | --- |
| <img width="238" src="examples/screen/images/p0001-01.png" alt="Full station screen"> | <img width="238" src="examples/screen/images/p0001-02.png" alt="Repeated chart alone"> |

[Original PDF](examples/screen.pdf) · [Draft](examples/screen/draft.md) · [Reviewed copy](examples/screen/reviewed.md)

## Which model should I use?

I recommend **GPT-6 Luna** when keeping costs low matters most and **GPT-6.3 Astra Light** when you want higher review quality.

[Compare Luna and Astra Light on the same six screenshot crops.](examples/crop-trial.md)

## Try two pages first

Give your agent [the sample PDF](examples/tables.pdf) and the prompt above. Open `reviewed.md` in the extracted ZIP. Can you find the eight herons and tell a missing count from a zero? Then try a tricky chapter of your own. Check `review.md` for anything the agent couldn’t verify.

[Report a conversion issue](https://github.com/amealf/best-pdf-converter/issues/new) · [MIT license](LICENSE) · [Credits](CREDITS.md)
