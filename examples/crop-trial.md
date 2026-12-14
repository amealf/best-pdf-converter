# What we measured with Luna

In a small internal exercise, we checked one screenshot on each of six test pages. The targets included a phone reader, a table preview and a dashboard. Each trial used the same reference rectangles.

A crop passed if it kept at least 95% of the reference area, at least 80% of its own area lay inside that reference, and the screenshot stayed in one piece. The table shows the percentage of the reference area retained, rounded to one decimal place.

| Screenshot | Luna with page alone | Luna with crop candidates | Final review |
| --- | ---: | ---: | ---: |
| Upload dialog | 100% | 100% | 100% |
| Mobile reader | 10.6% | 10.0% | 98.8% |
| Table preview | 23.8% | 98.3% | 98.3% |
| Desktop preview | 100% | 100% | 100% |
| Mobile preview | 100% | 100% | 100% |
| Chart dashboard | 100% | 100% | 100% |
| **Passing crops** | **4/6** | **5/6** | **6/6** |

The mobile reader shows why we ask the agent to inspect the whole page. The first crop kept only the photo inside the screen. A second look recovered the surrounding interface.

The final column includes reconciliation and rechecking. These numbers measure screenshot boundaries in one experiment. They do not estimate book-wide OCR accuracy.
