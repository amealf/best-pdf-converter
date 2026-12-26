<h1 align="center">Best PDF Converter</h1>
<p align="center">本地 PaddleOCR 出初稿，支持视觉的编程智能体逐页校对。</p>
<p align="center">
  <a href="README.md">English</a> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a>
</p>
<p align="center">
  <a href="AGENTS.md"><img alt="Agent workflow" src="https://img.shields.io/badge/Agent-workflow-116B59?style=flat-square"></a>
  <a href="requirements.txt"><img alt="PaddleOCR 3.7.0" src="https://img.shields.io/badge/PaddleOCR-3.7.0-245AC2?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-586579?style=flat-square"></a>
</p>

## 快速开始

把 PDF 交给编程智能体，附上下面这段提示词。支持 **Codex**、[Claude Code](https://code.claude.com/docs/en/overview)、[Google Antigravity](https://antigravity.google/)、[Grok Build](https://x.ai/build)，以及任何能执行终端命令并且查看图片的智能体。

```text
请用 https://github.com/amealf/best-pdf-converter 转换我的 PDF。
按 AGENTS.md 准备环境，逐页对照原稿复核，最后把 ZIP 给我。
```

你会拿到一个 ZIP，里面有 `reviewed.md`、配图 `images/` 和逐页记录 `review.md`，无需另配接口密钥。想先试试，可以用两页的样例 [examples/tables.pdf](examples/tables.pdf)。

只要本地初稿、不需要智能体复核时：

```sh
pip install -r requirements.txt
python convert.py "input.pdf" output
```

## 我们为什么做这个

我们团队转换 PDF 时一直遇到各种问题：上标丢了，左右两栏串在一起，表格的空格子不见了，OCR 给出的置信度却很高。我们遇到一个问题就改一次流程，一直改到现在。

后来大语言模型看图的能力变强了。让它逐页对照原稿检查以后，这套流程终于让人满意。

流程分两步。本地脚本先识别文字、裁出图片，再由你的智能体逐页对照原稿，把错的地方改好。[Flyway](https://theflyway.work/about) 的在线工具 [PDF Done Right](https://pdfdoneright.com/) 用的也是这个思路，还可以导出 Word 和 EPUB。

## 看几个例子

### 上标和分数

在 *OpenIntro Statistics* 中，PaddleOCR 把 `⅓ + ⅓ = ⅔` 识别成了 `3 + 1 = 2`，整行置信度达到 **97.9%**。对照原页复核后才改对。

| 原页局部 | PaddleOCR 3.8.0 | 智能体复核后 | 对比链接 |
| --- | --- | --- | --- |
| <img width="322" alt="第 61 页的上标" src="examples/math2.png"> | `104 = 10,000` | **10⁴ = 10,000** | [原书第 61 页](https://www.openintro.org/go/?id=os4_for_screen_reader#page=61)<br>[转换结果](examples/formulas.md#page-61) |
| <img width="322" alt="第 95 页的分数" src="examples/math3.png"> | `3 + 1 = 2` | **⅓ + ⅓ = ⅔** | [原书第 95 页](https://www.openintro.org/go/?id=os4_for_screen_reader#page=95)<br>[转换结果](examples/formulas.md#page-95) |

### 双栏

双栏页如果横着读过去，两边的句子就会串在一起。现在程序会找出双栏的范围，整块保留，上下的正文仍是文字。

| 以前 | 现在 |
| --- | --- |
| The ferry crew found a red mark just **The green clock by the ticket office** had stopped again. | <img width="410" src="examples/columns/images/p0001-01.png" alt="Birch Point 和 South Harbour 两栏并排保留"> |

[原始 PDF](examples/columns.pdf#page=1) · [转换结果](examples/columns/book.md) · [样例说明](examples/columns/README.md)

### 表格

表格一律保留为图片，每个数字都留在自己的表头下。这是性价比最好的做法：转成可编辑的单元格需要更强、更贵的模型，结果也无法保证完全正确。

| 合并表头保持清晰 | 空白单元格与 0 区分明确 |
| --- | --- |
| ![东西两岸各有清晨和傍晚两列](examples/tables/images/p0001-01.png) | ![周二的 11 和 5 之间有一个空格](examples/tables/images/p0002-01.png) |
| 两列都叫 Dawn，保留顶层分组后可以明确看出「West → Dawn」对应 **8 只苍鹭**，「East → Dawn」对应 **3 只**。 | 周二苍鹭一栏留空，表示未记录，天鹅为 **5 只**。周三的 **0** 表示观测后确认没有出现。 |
| [原书第 1 页](examples/tables.pdf#page=1) · [转换结果](examples/tables/book.md#counts-by-shore) | [原书第 2 页](examples/tables.pdf#page=2) · [转换结果](examples/tables/book.md#missing-observations) |

### 图表和截图

版面检测经常切掉坐标轴标签和边框。程序会在图片四周多留一些，只裁掉空白。

<img width="410" src="examples/result/images/p0001-01.png" alt="统计图保留了标签、条形和数值">

[原始 PDF](examples/pond.pdf#page=1) · [查看在正文中的位置](examples/result/book.md#the-evening-count)

截图里带图表时，只保存一张完整的界面，**Station B** 和 **08:00** 这些信息就能和图表留在一起。

<img width="300" src="examples/screen/images/p0001-01.png" alt="完整的水位观测界面，图表在里面">

[原始 PDF](examples/screen.pdf) · [复核稿](examples/screen/reviewed.md)

## 转换流程

1. **本地初稿。** `convert.py` 渲染每一页，用 `PP-DocLayout_plus-L` 和 OpenCV 找出表格、图表、截图和双栏，从原页裁图，其余文字交给 `PP-OCRv6` 识别。同一段的文字会接起来，页眉和页码不进正文。
2. **逐页复核。** 智能体按 [AGENTS.md](AGENTS.md) 对照原页和初稿。没有问题的页保持原样，有问题的改字，或用 `review.py --box` 重新裁图。
3. **打包交付。** ZIP 里有复核稿、配图和逐页记录，看不清的地方也会写明。

## 模型选择

- [**GPT-6 Luna**](examples/crop-trial.md#gpt-6-luna)：处理长书、想控制开销时的默认选择。
- [**GPT-6.3 Astra Light**](examples/crop-trial.md#gpt-63-astra-light)：在复杂截图边界和密集版面上，首轮复核准确率更高。

---

[提交问题](https://github.com/amealf/best-pdf-converter/issues/new) · [MIT 许可证](LICENSE) · [依赖与示例出处](CREDITS.md)
