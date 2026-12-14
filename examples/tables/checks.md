# Two table checks

[Source PDF](../tables.pdf) · [Converted pages](book.md) · [Crop coordinates](pages.jsonl)

We ran PaddleOCR 3.7.0 with PP-OCRv6 medium on both unmasked pages at the same scale as the converter. Below are the table tokens in output order, joined with spaces. This comparison uses the text stream alone. The OCR engine also returns coordinates.

## Two levels of column headings

> East West Species Dawn Dusk Dawn Dusk Ducks 12 18 7 11 Herons 3 4 8 6

![Counts by shore](images/p0001-01.png)

Follow **West → Dawn** down to **Herons**. The count is **8**. There are two columns named Dawn, and the merged header tells you which one to use.

## A blank next to a value

> Day Ducks Herons Swans Mon 8 2 3 Tue 11 5 Wed 9 0 4

![Missing observations](images/p0002-01.png)

Tuesday has **11 ducks** and **5 swans**. No heron count was recorded. Wednesday's **0** means someone looked and saw none. A blank and a zero carry different information.

The converter saved both tables as PNGs. We visually checked the headers, outer borders and cells against the rendered pages. Neither crop needed repair.
