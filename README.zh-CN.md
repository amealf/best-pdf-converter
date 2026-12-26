<h1 align="center">Best PDF Converter</h1>
<p align="center">PaddleOCR 本地识别，AI 智能体逐页校对。</p>
<p align="center">
  <a href="README.md">English</a> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a>
</p>
<p align="center">
  <a href="AGENTS.md"><img alt="Agent workflow" src="https://img.shields.io/badge/Agent-workflow-116B59?style=flat-square"></a>
  <a href="requirements.txt"><img alt="PaddleOCR 3.7.0" src="https://img.shields.io/badge/PaddleOCR-3.7.0-245AC2?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-586579?style=flat-square"></a>
</p>

## 快速开始

运行 OCR 模型至少需要 8 GB 内存和 2 GB 空闲磁盘。如需大批量转换，或电脑配置不足，可使用[我们的在线服务](https://pdfdoneright.com/)。

将 PDF 和以下提示词一并发给 AI 智能体。支持 [GPT](https://learn.chatgpt.com/docs)、[Claude Code](https://code.claude.com/docs/en/overview)、[Google Antigravity](https://antigravity.google/)、[Grok Build](https://x.ai/build)，以及其他能运行命令和查看图片的智能体。

```text
请使用 https://github.com/amealf/best-pdf-converter 转换这份 PDF。
先检查电脑配置是否满足要求，再按 AGENTS.md 操作。
逐页与原稿核对，完成后提供 ZIP 文件。
```

转换完成后会生成一个 ZIP，包含校对后的 `reviewed.md`、图片文件夹 `images/` 和逐页记录 `review.md`，无需额外的 API key。可先用两页的样例 [examples/tables.pdf](examples/tables.pdf) 试用。

如果只需要 OCR 初稿，不需要 AI 校对：

```sh
pip install -r requirements.txt
python convert.py "input.pdf" output
```

## 项目由来

我们在转换 PDF 时遇到了大量错误，例如上标丢失、左右两栏串行、表格识别错误等。与此同时，OCR 模型仍然显示很高的置信度。

OCR 模型和大模型的同时进步，完美地解决了我们遇到的所有问题。OCR 识别更准确，同时可以接入大模型，对照原稿逐页校对。我们以前解决这些问题时留下的规则，也可以直接复用。

我们将整个工作流程开源，希望能帮助到遇到同样问题的朋友。

我们在 [PDF Done Right](https://pdfdoneright.com/) 上采用同样的思路。如果您的电脑配置不满足要求、有大量 PDF 文件需要转换，或有特殊的定制需求，欢迎通过[网站](https://pdfdoneright.com/support.html#review)联系我们。

## 效果示例

### 上标和分数

《OpenIntro Statistics》里的 `⅓ + ⅓ = ⅔`，被 PP-OCRv6 Medium 识别为 `3 + 1 = 2`，置信度高达 **97.9%**。AI 对照原页后予以更正。

| 原文 | PP-OCRv6 Medium | AI 校对后 | 链接 |
| --- | --- | --- | --- |
| <img width="322" alt="第 61 页的上标" src="examples/math2.png"> | `104 = 10,000` | **10⁴ = 10,000** | [原书第 61 页](https://www.openintro.org/go/?id=os4_for_screen_reader#page=61)<br>[转换结果](examples/formulas.md#page-61) |
| <img width="322" alt="第 95 页的分数" src="examples/math3.png"> | `3 + 1 = 2` | **⅓ + ⅓ = ⅔** | [原书第 95 页](https://www.openintro.org/go/?id=os4_for_screen_reader#page=95)<br>[转换结果](examples/formulas.md#page-95) |

### 双栏

左右两栏的正文整块保留为图片，避免串行。

| 原页 | Best PDF Converter |
| --- | --- |
| <img width="395" src="examples/compare/columns-page.png" alt="原页，标题下有两栏"> | **Birch Point**<br>Outbound walk and return journey<br><br><img width="395" src="examples/columns/images/p0001-01.png" alt="两栏并排保留"> |

不区分左右栏时，PP-OCRv6 Medium 的识别结果：

> The ferry crew found a red mark just The green clock by the ticket office had stopped again. I set my watch by the above the morning tide. A second line was still under water. The newer of the radio and asked the porter to call when two marks had been cut into the cedar the next train arrived.

[原始 PDF](examples/columns.pdf#page=1) · [转换结果](examples/columns/book.md) · [样例说明](examples/columns/README.md)

### 表格

此页选自《OpenIntro Statistics》，包含两张表格。

| 原页 | Best PDF Converter |
| --- | --- |
| <img width="395" src="examples/compare/table-page.png" alt="原页，图 2.17 和图 2.18"> | <img width="395" src="examples/openintro/images/p0070-01.png" alt="图 2.17，分组表头完整"><br>Figure 2.17: A contingency table for app_type<br>and homeownership.<br><br><img width="190" src="examples/openintro/images/p0070-02.png" alt="图 2.18，每个数量都对着自己的名称"><br>Figure 2.18: A table summarizing the frequencies<br>of each value for the homeownership variable. |

PP-OCRv6 Medium 的识别结果：

```text
homeownership rent mortgage own Total individual 3496 3839 1170 8505
app-type joint 362 950 183 1495 Total 3858 4789 1353 10000

homeownership Count rent 3858 mortgage 4789 1353 own Total 10000
```

数字全部识别正确，表格结构却已丢失。第一张表中，`app-type` 混入数字之间，也无法看出 `homeownership` 下分三列。第二张表中，`1353` 排到了 `own` 之前。

[原始 PDF 第 70 页](https://www.openintro.org/go/?id=os4_for_screen_reader#page=70) · [样例说明](examples/openintro/README.md#page-70)

空白单元格更容易出错。下表中，空白表示当天没有记录。

| 原页 | PP-OCRv6 Medium |
| --- | --- |
| <img width="380" src="examples/compare/blank-page.png" alt="原页，周二没有苍鹭的记录"> | `Day Ducks Herons Swans`<br>`Mon 8 2 3`<br>`Tue 11 5`<br>`Wed 9 0 4` |

仅看文字，会误以为周二有 **11 只鸭子、5 只苍鹭**，实际上 5 是天鹅的数量。保留为图片可以避免这种误读。

[原始 PDF](examples/tables.pdf#page=2) · [转换结果](examples/tables/book.md#missing-observations)

#### 为什么将表格保留为图片

<table>
<tr>
<td width="290" align="center" valign="top">
<br><img src="docs/icons/aligned.svg" width="52" alt=""><br><br>
<b>位置准确</b><br>
每个数字都与表头对应<br><br>
</td>
<td width="290" align="center" valign="top">
<br><img src="docs/icons/faithful.svg" width="52" alt=""><br><br>
<b>与原书一致</b><br>
合并表头、空白单元格<br>和表注完整保留<br><br>
</td>
<td width="290" align="center" valign="top">
<br><img src="docs/icons/local.svg" width="52" alt=""><br><br>
<b>没有额外费用</b><br>
在本地裁图<br>无需调用模型<br><br>
</td>
</tr>
</table>

转换为可编辑的表格需要更强、更昂贵的模型，结果仍无法保证完全正确。用于阅读和查对，保留图片的性价比最高。

> **说明**：表格内的数字无法搜索、复制或编辑，读屏软件也无法读取。前后正文和大多数表格标题仍可搜索。

### 图表

PP-OCRv6 Medium 能识别图中的数字，但会丢失图形。

| 原页 | Best PDF Converter |
| --- | --- |
| <img width="395" src="examples/compare/chart-page.png" alt="原页，两张直方图"> | <img width="395" src="examples/openintro/images/p0061-01.png" alt="两张直方图，坐标轴和标签完整"><br><img width="395" src="examples/openintro/images/p0061-02.png" alt="图注，上标完整"> |

PP-OCRv6 Medium 的识别结果：

```text
3000 1000 2500 rency 2000 Frequency 1500 500 1000 500 0 0
0m 2m 4m 6m 8m 10m 2 3 4 5 6 7 Population (m = millions) log1o(Population) (a) (b)
```

[原始 PDF 第 61 页](https://www.openintro.org/go/?id=os4_for_screen_reader#page=61) · [样例说明](examples/openintro/README.md#page-61) · [带图表的截图样例](examples/screen/README.md)

### 测试结果

我们共有 88 个测试案例。经过 AI 校对，以下项目全部正确。

| 检查内容 | PP-OCRv6 Medium | GPT-6 Luna max 校对后 |
| --- | ---: | ---: |
| 上标的注释编号 | 0 / 8 | **8 / 8** |
| 10 的幂和分数 | 0 / 8 | **8 / 8** |
| 双栏的阅读顺序 | 0 / 16 | **16 / 16** |
| 跨行的网址 | 0 / 8 | **8 / 8** |
| 1859 年旧书的长段落 | 12 / 15 | **15 / 15** |
| 负数金额 | 8 / 8 | 8 / 8 |

**[更多模型对比 →](https://pdfdoneright.com/guides/ocr-model-comparison.html)** &nbsp;·&nbsp; **[全部案例 →](https://pdfdoneright.com/cases.html)**

## 工作流程

1. **识别**：在本地识别文字，并将表格、图表和截图裁切为图片。
2. **核对**：AI 逐页对照原稿，一致的页面保持不变。
3. **修改**：修正有问题的页面，并再次核对。
4. **打包**：将正文、图片和校对记录打包为 ZIP。

[详细说明](docs/how-it-works.zh-CN.md)

第 2 步有两种方案。

### 方案一：大模型核对每一页

本项目采用此方案，由您自己的 AI 智能体完成核对。成本略高，但如果已有订阅套餐，影响不大。

```mermaid
flowchart LR
    A["原页和初稿"] --> B["<b>大模型</b><br/>逐页核对"]
    B --> C{"是否一致？"}
    C -->|一致| D["保留初稿"]
    C -->|有疑问| E["大模型修改后<br/>再核对"]
    D --> F["完成"]
    E --> F
```

### 方案二：Decisions API 初筛

PDF Done Right 采用此方案，成本更低，速度更快。大模型只需处理有疑问的页面。

```mermaid
flowchart LR
    A["原页和初稿"] --> B["<b>Decisions API</b><br/>逐页核对"]
    B --> C{"是否一致？"}
    C -->|一致| D["保留初稿"]
    C -->|有疑问| E["大模型修改后<br/>再核对"]
    D --> F["完成"]
    E --> F
```

## 模型推荐

以下推荐总结自我们的实践经验。

- **[GPT-6 Luna max](examples/crop-trial.md#gpt-6-luna)**：首选，性价比最高，准确率完全满足需求。
- **[GPT-6.3 Astra Light](examples/crop-trial.md#gpt-63-astra-light)**：适合对精度要求极高的场景，单价[约为 Luna 的 80 倍](https://developers.openai.com/api/docs/pricing)。

## 转换与定制服务

- **在线转换**：将 PDF 上传至 [PDF Done Right](https://pdfdoneright.com/)，即可获得 Word、EPUB 和 Markdown 文件，每一页均经过 AI 校对。前 30 页免费。
- **定制服务**：如需大批量转换，或对准确率有严格要求，请[联系我们](https://pdfdoneright.com/support.html#review)定制方案。

**1 美元 100 页**，按 A4 及以下页面计算。

---

[提交问题](https://github.com/amealf/best-pdf-converter/issues/new) · [MIT 许可证](LICENSE) · [依赖和示例来源](CREDITS.md)
