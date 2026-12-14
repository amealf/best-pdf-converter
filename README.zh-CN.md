<h1 align="center">Best PDF Converter</h1>
<p align="center"><strong>把整本 PDF 转成图文混排的 Markdown，交给 Codex 逐页复核。</strong></p>
<p align="center">
  <a href="README.md">English</a> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a>
</p>
<p align="center">
  <a href="AGENTS.md"><img alt="Codex workflow" src="https://img.shields.io/badge/Codex-agent%20workflow-116B59?style=flat-square"></a>
  <a href="requirements.txt"><img alt="PaddleOCR 3.7.0" src="https://img.shields.io/badge/PaddleOCR-3.7.0-245AC2?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-586579?style=flat-square"></a>
</p>

**PaddleOCR 把算式读成了「3 + 1 = 2」，这一行的识别置信度高达 97.9%。** 我们觉得，这可能是最适合扫描版教材的 PDF 转换工具。看看对照原页后找回了什么。

| 原页局部 | PaddleOCR 3.8.0 | 大模型复核后 | 查看示例 |
| --- | --- | --- | --- |
| <img width="322" alt="第 61 页的上标" src="examples/math2.png"> | 104 = 10,000 | **10⁴ = 10,000** | [原始 PDF](https://www.openintro.org/go/?id=os4_for_screen_reader#page=61)<br>[转换结果](examples/formulas.md#page-61) |
| <img width="322" alt="第 95 页的分数" src="examples/math3.png"> | 3 + 1 = 2 | **⅓ + ⅓ = ⅔** | [原始 PDF](https://www.openintro.org/go/?id=os4_for_screen_reader#page=95)<br>[转换结果](examples/formulas.md#page-95) |

## 把 PDF 和这段话交给 Codex

在 Codex 里附上 PDF，复制下面的提示词。智能体（agent）需要能联网、运行命令和查看图片，下载项目和安装依赖都交给它。

```text
请用 https://github.com/amealf/best-pdf-converter 转换我附上的 PDF。
阅读 AGENTS.md，准备好运行环境，逐页对照原稿复核。
修正公式，按阅读顺序保留完整的插图、表格和截图。标出看不清的地方。
把复核后的 reviewed.md 和配图打包成 ZIP 给我。
```

## 为什么要对照原页

**公式**　开源版用 PaddleOCR 3.7.0（PP-OCRv6 medium）生成初稿，Codex 再回到原页看数字的位置。在上面的 [3.8.0 版实验](examples/formulas.md)里，大语言模型（LLM）找回了一个上标和三条分数线。

**图表**　直接用光学字符识别（OCR）读右边的表格，会得到「Visit Ducks Herons Dawn 12 3 Dusk 18 4」。现在还能一眼看出傍晚有几只苍鹭吗？

程序从原页裁下整张图表，识别正文时遮住这块区域，再把图放回段落之间。Codex 对照原页检查标签、行列和边框，遇到漏图或裁切不全时可以重裁。下面两张图都是程序直接裁出来的。

| 统计图里的标签和条形一一对应 | 表头和数据保留在同一张图里 |
| --- | --- |
| ![傍晚的鸟类数量](examples/result/images/p0001-01.png) | ![清晨和傍晚的鸟类数量](examples/result/images/p0002-01.png) |
| [原始 PDF](examples/pond.pdf#page=1) · [转换结果](examples/result/book.md#the-evening-count) | [原始 PDF](examples/pond.pdf#page=2) · [转换结果](examples/result/book.md#two-visits-to-the-pond) |

## 项目结构

[AGENTS.md](AGENTS.md) 说明智能体的工作步骤。[convert.py](convert.py) 生成初稿，[visual_region_detection.py](visual_region_detection.py) 定位图表，[figure_crop.py](figure_crop.py) 裁图，[review.py](review.py) 提供复核用的原页和局部图。

[MIT 许可证](LICENSE) · [依赖与教材出处](CREDITS.md)

## 模型怎么选

按我们转换书籍的经验，想尽量省钱就选 **GPT-6 Luna**。对复核质量有更高要求，推荐 **GPT-6.3 Astra Light**。
