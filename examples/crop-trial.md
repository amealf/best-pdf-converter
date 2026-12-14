# Six screenshot crops · GPT-6 Luna and GPT-6.3 Astra Light

In a small internal exercise, we checked one screenshot on each of six test pages. The targets included a phone reader, a table preview and a dashboard. Each trial used the same reference rectangles.

A crop passed if it kept at least 95% of the reference area, at least 80% of its own area lay inside that reference, and the screenshot stayed in one piece. The table shows the percentage of the reference area retained, rounded to one decimal place.

## GPT-6 Luna

| Screenshot | Luna with page alone | Luna with crop candidates | Final review |
| --- | ---: | ---: | ---: |
| Upload dialog | 100% | 100% | 100% |
| Mobile reader | 10.6% | 10.0% | 98.8% |
| Table preview | 23.8% | 98.3% | 98.3% |
| Desktop preview | 100% | 100% | 100% |
| Mobile preview | 100% | 100% | 100% |
| Chart dashboard | 100% | 100% | 100% |
| **Passing crops** | **4/6** | **5/6** | **6/6** |

On the mobile reader page, Luna initially kept only the photo at the bottom. A second look recovered the surrounding interface.

## GPT-6.3 Astra Light

| Screenshot | Page alone | With crop candidates | Final review |
| --- | ---: | ---: | ---: |
| Upload dialog | 100% | 100% | 100% |
| Mobile reader | 96.0% | 96.6% | 96.6% |
| Table preview | 100% | 100% | 100% |
| Desktop preview | 100% | 100% | 100% |
| Mobile preview | 100% | 100% | 100% |
| Chart dashboard | 100% | 100% | 100% |
| **Passing crops** | **6/6** | **6/6** | **6/6** |

The mobile reader was close to the cutoff. An independent Astra Light check kept 93.5% of that screen and passed 5 of 6 pages. The two boxes agreed closely enough for the original 96.6% crop to stand.

## How to read the results

These were separate runs on the same six pages, using the same candidate images, reference boxes and thresholds. Prompts were not controlled word for word. Each model could pick an existing crop or draw a new box. We compared two independent candidate selections. If their intersection covered at least 90% of each box, we kept the first. For disagreements where one box was more than 95% inside the other, we kept the larger box.

The score measures screenshot boundaries on six pages. It does not measure text accuracy, equation correction or the cost of converting a whole book. The [public Field Lab example](screen/README.md) is a separate original illustration of a duplicate crop.
