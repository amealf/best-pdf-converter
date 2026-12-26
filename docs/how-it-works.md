# How it works, step by step

[Back to the README](../README.md) · [简体中文](how-it-works.zh-CN.md)

1. **Recognize.** `convert.py` renders each page, finds tables, charts, screenshots and two-column blocks with `PP-DocLayout_plus-L` and OpenCV, and crops them from the original. `PP-OCRv6` reads the rest. Paragraphs are joined, and headers and page numbers are left out.
2. **Check.** The AI agent follows [AGENTS.md](../AGENTS.md), compares each original page with its draft and pictures, and records one result:

   | Result | Meaning |
   | --- | --- |
   | `same` | Everything matches. The page stays unchanged. |
   | `minor` | Small, obvious typos |
   | `critical` | A wrong name, number, unit, formula or other important detail |
   | `structure` | Missing or repeated text, mixed columns or a clipped picture |
   | `uncertain` | Not clear enough to decide |

3. **Correct.** For every result except `same`, the agent fixes the text or crops the picture again with `review.py --box`, then checks the change against the original.
4. **Package.** The ZIP has the reviewed text, its images and a log of every page. If any page is still unresolved, the book is marked incomplete.

## Checking with a Decisions API

The model returns only a result and a confidence score, with no generated text. PDF Done Right also checks the text with a program. A page passes directly when the result is `same`, the confidence is high enough and the program finds no problem. All other pages go to an LLM. Pages that can't be resolved are listed by number.
