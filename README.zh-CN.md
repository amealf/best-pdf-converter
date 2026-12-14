<h1 align="center">Best PDF Converter</h1>
<p align="center"><strong>PaddleOCR 生成全书初稿，能看图的大语言模型（LLM）逐页复核。</strong></p>
<p align="center">
  <a href="README.md">English</a> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a>
</p>
<p align="center">
  <a href="AGENTS.md"><img alt="Agent workflow" src="https://img.shields.io/badge/Agent-workflow-116B59?style=flat-square"></a>
  <a href="requirements.txt"><img alt="PaddleOCR 3.7.0" src="https://img.shields.io/badge/PaddleOCR-3.7.0-245AC2?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-586579?style=flat-square"></a>
</p>

这个仓库提供一套整书转换流程、一段可以直接复制的提示词（prompt）和一组 Python 工具。智能体用它们把 PDF 转成图文混排的 Markdown，尤其适合处理少一个符号就会改变答案的扫描版教材。

**PaddleOCR 把算式读成了「3 + 1 = 2」，这一行的识别置信度高达 97.9%。** 对照原页，问题就很明显了。

| 原页局部 | PaddleOCR 3.8.0 | 大模型复核后 | 查看示例 |
| --- | --- | --- | --- |
| <img width="322" alt="第 61 页的上标" src="examples/math2.png"> | 104 = 10,000 | **10⁴ = 10,000** | [原始 PDF](https://www.openintro.org/go/?id=os4_for_screen_reader#page=61)<br>[转换结果](examples/formulas.md#page-61) |
| <img width="322" alt="第 95 页的分数" src="examples/math3.png"> | 3 + 1 = 2 | **⅓ + ⅓ = ⅔** | [原始 PDF](https://www.openintro.org/go/?id=os4_for_screen_reader#page=95)<br>[转换结果](examples/formulas.md#page-95) |

## 从原页裁下整张表

程序用版面检测（layout detection）定位表格，把整张表裁成 PNG，放回正文。识别文字时会遮住表格区域。复核时要看表头、边框和最后一行有没有被裁掉。下面两张图就是 Markdown 里的实际配图。

| 两列都叫「清晨」，西岸有几只苍鹭？ | 周二记录的「5」指的是哪种鸟？ |
| --- | --- |
| ![东西两岸各有清晨和傍晚两列](examples/tables/images/p0001-01.png) | ![周二的 11 和 5 之间有一个空格](examples/tables/images/p0002-01.png) |
| **西岸有 8 只苍鹭。** 沿着「West → Dawn」往下找到「Herons」。东岸同一时段有 3 只。 | **5 只天鹅。** 周二的苍鹭一栏空着，表示没记录。周三填了 0，表示观察过，没看到。 |
| [原始 PDF · 第 1 页](examples/tables.pdf#page=1) · [转换结果](examples/tables/book.md#counts-by-shore) | [原始 PDF · 第 2 页](examples/tables.pdf#page=2) · [转换结果](examples/tables/book.md#missing-observations) |

## 把 PDF 和这段话交给智能体

附上 PDF 或告诉智能体（agent）文件路径。可以试试 **Codex**、[Claude Code](https://code.claude.com/docs/en/overview)、[Google Antigravity](https://antigravity.google/) 或 [Grok Build](https://x.ai/build)。其他能下载文件、运行命令和查看图片的智能体也可以照这套流程做。

```text
请用 https://github.com/amealf/best-pdf-converter 转换我的 PDF。
阅读 AGENTS.md，准备好运行环境，逐页对照原稿复核。
复核公式，确认表格整张裁出、边缘完整。按阅读顺序插入配图，去掉重复截图。
标出无法确认的地方，把 reviewed.md、配图和复核记录 review.md 打包成 ZIP 给我。
```

## 从 PDF 到复核稿

1. **本地生成初稿。** 提示词让智能体按 [AGENTS.md](AGENTS.md) 准备环境。脚本在飞桨（PaddlePaddle 3.2.2）上运行 PaddleOCR 3.7.0，从原页裁出图表，识别正文时遮住图表，再把图片放回初稿 `book.md` 的相应段落之间。
2. **逐页对照原稿。** 智能体调用自身的视觉模型，查看原页，检查公式、阅读顺序和图表边缘。上面的 [PaddleOCR 3.8.0 实验](examples/formulas.md)中，模型找回了一个上标和三条分数线。
3. **交付复核稿。** 智能体保留初稿，在副本上修正文字、重裁缺图，最后把 `reviewed.md`、配图和逐页复核记录打包成 ZIP。单独运行 `convert.py` 会得到初稿。

上面两张表和下面这张统计图都来自程序第一次裁图的结果，标签和边框完整保留。

<img width="410" src="examples/result/images/p0001-01.png" alt="统计图保留了标签、条形和数值">

[原始 PDF](examples/pond.pdf#page=1) · [查看统计图在正文中的位置](examples/result/book.md#the-evening-count)

## 同一张截图，折线图为什么出现了两次？

这道练习问的是「哪个观测站，几点读数？」初稿先插入整张界面，又把里面的折线图插了一次。复核时保留整张界面，去掉重复的小图，读者就能在图上找到「B 站，早上 8 点」。

| 复核稿保留的完整截图 | 初稿多插入的一张图 |
| --- | --- |
| <img width="238" src="examples/screen/images/p0001-01.png" alt="完整水位观测界面"> | <img width="238" src="examples/screen/images/p0001-02.png" alt="重复的局部折线图"> |

[原始 PDF](examples/screen.pdf) · [初稿](examples/screen/draft.md) · [复核稿](examples/screen/reviewed.md)

## 模型怎么选

想尽量省钱就选 **GPT-6 Luna**，对复核质量有更高要求就选 **GPT-6.3 Astra Light**。

[查看 Luna 和 Astra Light 在同组六张截图上的裁图结果](examples/crop-trial.md)

## 先拿两页试试

把[这份两页 PDF](examples/tables.pdf) 和上面的提示词交给智能体。解压后打开 `reviewed.md`，看看能不能一眼找到西岸的 8 只苍鹭，分清空白和零。再试试自己书里最难的一章，打开 `review.md` 就能看到哪些地方还需要你确认。

[反馈转换问题](https://github.com/amealf/best-pdf-converter/issues/new) · [MIT 许可证](LICENSE) · [依赖与教材出处](CREDITS.md)
