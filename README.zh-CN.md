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

[Flyway](https://theflyway.work/about) 开发了在线转换工具 [PDF Done Right](https://pdfdoneright.com/) 和配套的开源项目 Best PDF Converter。用本仓库可以在本地生成带图的 Markdown。网页版还可以导出 Word 和 EPUB。

扫描版教材和技术书转 Markdown，常见方案各有短板。纯 OCR 速度快，但容易静默出错，经常丢掉上标、吞掉分数线、把复杂表格认乱，还会给出很高的置信度。直接把整本书的原页喂给视觉大模型，成本偏高，也容易漏行或改写原文。

这个仓库把流程拆成两步：

1. **本地脚本**（`convert.py`）：用 PaddleOCR 提取正文，同时把表格、统计图和截图直接从原页裁成 PNG。
2. **编程智能体**（`AGENTS.md`）：把渲染后的原页和初稿放在一起逐页核对，修正公式和阅读顺序，删掉重复切图，重裁被切边的内容。

**复核规则。** 先逐页对照原图、文字和配图。确认无误就保留原稿，发现差异或疑点才放大检查，修订后再核对。列明仍无法确认的页码。网站版采用 Decisions 初审，本地版由你的编程智能体完成同一判断，无需另配接口密钥。

下面是一个真实案例。在 *OpenIntro Statistics* 中，PaddleOCR 把 `⅓ + ⅓ = ⅔` 识别成了 `3 + 1 = 2`，整行置信度达到 **97.9%**：

| 原页局部 | PaddleOCR 3.8.0 | 智能体复核后 | 对比链接 |
| --- | --- | --- | --- |
| <img width="322" alt="第 61 页的上标" src="examples/math2.png"> | `104 = 10,000` | **10⁴ = 10,000** | [原书第 61 页](https://www.openintro.org/go/?id=os4_for_screen_reader#page=61)<br>[转换结果](examples/formulas.md#page-61) |
| <img width="322" alt="第 95 页的分数" src="examples/math3.png"> | `3 + 1 = 2` | **⅓ + ⅓ = ⅔** | [原书第 95 页](https://www.openintro.org/go/?id=os4_for_screen_reader#page=95)<br>[转换结果](examples/formulas.md#page-95) |

## 快速开始

把 PDF 发给智能体（直接上传或提供本地路径），附上下面这段提示词。支持 **Codex**、[Claude Code](https://code.claude.com/docs/en/overview)、[Google Antigravity](https://antigravity.google/)、[Grok Build](https://x.ai/build)，以及任何能执行终端命令并且查看图片的智能体。

```text
请用 https://github.com/amealf/best-pdf-converter 转换我的 PDF。
阅读 AGENTS.md，准备好运行环境，逐页对照原稿复核。
复核公式，确认表格整张裁出、边缘完整。按阅读顺序插入配图，去掉重复截图。
标出无法确认的地方，把 reviewed.md、配图和复核记录 review.md 打包成 ZIP 给我。
```

智能体会按照 [AGENTS.md](AGENTS.md) 自动配置 Python 3.12 环境、运行本地脚本、分批对照原页校对，最后打包交付 ZIP（包含 `reviewed.md`、引用的 `images/` 目录和逐页记录 `review.md`）。

如果只需要本地初稿，可以直接运行脚本：

```sh
pip install -r requirements.txt
python convert.py "input.pdf" output
```

## 表格、统计图与截图的处理方式

### 复杂表格整张保留为图片

遇到合并表头、多层分组或留白单元格时，硬转成 Markdown 表格很容易错位。`convert.py` 会先定位表格区域，在正文 OCR 时遮住这块区域，再把完整表格从原页裁成 PNG 插回正文。复核阶段，智能体会确认表头、边框和末行都在画面里。

下面两张表都是本地脚本一次裁出的原图，直接可用：

| 合并表头保持清晰 | 空白单元格与 0 区分明确 |
| --- | --- |
| ![东西两岸各有清晨和傍晚两列](examples/tables/images/p0001-01.png) | ![周二的 11 和 5 之间有一个空格](examples/tables/images/p0002-01.png) |
| 两列都叫 Dawn，保留顶层分组后可以明确看出「West → Dawn」对应 **8 只苍鹭**，「East → Dawn」对应 **3 只**。 | 周二苍鹭一栏留空，表示未记录，天鹅为 **5 只**。周三的 **0** 表示观测后确认没有出现。 |
| [原书第 1 页](examples/tables.pdf#page=1) · [转换结果](examples/tables/book.md#counts-by-shore) | [原书第 2 页](examples/tables.pdf#page=2) · [转换结果](examples/tables/book.md#missing-observations) |

### 初稿宁宽勿漏，复核阶段去重

版面检测很容易把坐标轴标签或图框边缘切掉。`figure_crop.py` 会先多留一圈安全边距，只裁掉纯白留白，保证图表的标签和边框在第一轮就完整保留：

<img width="410" src="examples/result/images/p0001-01.png" alt="统计图保留了标签、条形和数值">

[原始 PDF](examples/pond.pdf#page=1) · [查看在正文中的位置](examples/result/book.md#the-evening-count)

这种召回优先的策略偶尔会产出嵌套重复图。例如一张软件截图里包含折线图时，程序可能先裁下整张界面，又把里面的折线图单独裁了一遍。智能体对照原页复核时，会保留带完整上下文的界面截图（例如 **Station B** 与 **08:00**），删掉多余的局部图：

| 保留完整界面截图 | 删掉重复的局部折线图 |
| --- | --- |
| <img width="238" src="examples/screen/images/p0001-01.png" alt="完整水位观测界面"> | <img width="238" src="examples/screen/images/p0001-02.png" alt="重复的局部折线图"> |

[原始 PDF](examples/screen.pdf) · [初稿](examples/screen/draft.md) · [复核稿](examples/screen/reviewed.md)

## 转换流程

1. **生成本地初稿**（`convert.py`）：用 `pypdfium2` 渲染每一页（长边最高 3600 px），通过 `PP-DocLayout_plus-L` 和 OpenCV 连通域检测定位图表区域，遮盖图表后再用 `PP-OCRv6` 识别正文，输出 `book.md`、`book.txt`、`pages.jsonl` 和 `images/`。
2. **逐页视觉复核**（`review.py` 与 `AGENTS.md`）：复制一份 `reviewed.md` 进行修改，保留原始初稿。智能体每次最多打开四页原图对照检查，修正公式、排版顺序和裁图边缘，遇到漏裁或切边时调用 `review.py --box` 重裁。
3. **打包交付**：输出最终 ZIP，包含 `reviewed.md`、所有引用的配图，以及记录复核范围与存疑处的 `review.md`。

## 模型选择

- [**GPT-6 Luna**](examples/crop-trial.md#gpt-6-luna)：处理长书、想控制开销时的默认选择。
- [**GPT-6.3 Astra Light**](examples/crop-trial.md#gpt-63-astra-light)：在复杂截图边界和密集版面上，首轮复核准确率更高。

## 先用两页试跑

正式转换整本书前，可以先拿仓库里的两页样例 [examples/tables.pdf](examples/tables.pdf) 配合上面的提示词试跑一次。解压后看看 `reviewed.md` 的表格裁图和 `review.md` 的记录格式，确认符合预期，再换自己书里最难的一章。

---

[提交问题](https://github.com/amealf/best-pdf-converter/issues/new) · [MIT 许可证](LICENSE) · [依赖与示例出处](CREDITS.md)
