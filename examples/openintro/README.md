# Two pages from OpenIntro Statistics

Each page was run twice on December 26, 2026, on a CPU with PaddleOCR 3.7.0. "Plain OCR" is the output of PP-OCRv6 medium for the whole page, joined with spaces in the order it came out. The images are the crops saved by `convert.py`, with no agent review.

## Page 61

![Original page](../compare/chart-page.png)

**Plain OCR**

```text
3000 1000 2500 rency 2000 Frequency 1500 500 1000 500 0 0 0m 2m 4m 6m 8m 10m 2 3 4 5 6 7 Population (m = millions) log1o(Population) (a) (b)
```

**Converter**

![Two histograms](images/p0061-01.png)

![Caption](images/p0061-02.png)

The caption contains 10⁴, so the converter keeps it as an image and the exponent stays intact.

[Original PDF, p. 61](https://www.openintro.org/go/?id=os4_for_screen_reader#page=61)

## Page 70

![Original page](../compare/table-page.png)

**Plain OCR, Figure 2.17**

```text
homeownership rent mortgage own Total individual 3496 3839 1170 8505 app-type joint 362 950 183 1495 Total 3858 4789 1353 10000
```

**Plain OCR, Figure 2.18**

```text
homeownership Count rent 3858 mortgage 4789 1353 own Total 10000
```

**Converter**

![Figure 2.17](images/p0070-01.png)

Figure 2.17: A contingency table for app_type and homeownership.

![Figure 2.18](images/p0070-02.png)

Figure 2.18: A table summarizing the frequencies of each value for the homeownership variable.

The draft read `app_type` as `app-type` in the first caption. It is corrected here against the page.

[Original PDF, p. 70](https://www.openintro.org/go/?id=os4_for_screen_reader#page=70)

Adapted from *OpenIntro Statistics*, fourth edition, David M. Diez, Mine Çetinkaya-Rundel and Christopher D. Barr. The page excerpts are cropped and resized. Images and transcriptions are shared under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). [Source license](https://openintro.org/go/?id=license)
