# Cambridge flow-through: slower sampling barely changed the outlet integral; the inlet reference mattered more

For two near-21-hour direct-air-capture runs by Sayan Kar and colleagues, downsampling the released 10-second outlet record to one reading every 10 minutes changed a fixed-reference concentration-area estimate by no more than **0.95%**. Raising the assumed inlet reference from 400 to 410 ppm instead changed the dense estimate by **3.84–4.10%**. This is a useful contrast to the fast NIST breakthrough runs, where a minute of spacing could produce a very large error. It suggests prioritizing inlet measurement before spending effort on higher sample counts for these particular slow, full-run integrals. It does not establish a universal rule.

[Original paper, Figure 2a and Methods](https://doi.org/10.1038/s41560-025-01714-y) · [Corrected public data release](https://doi.org/10.17863/CAM.114082.2)

| Run | Released readings | Dense area at 400 ppm (ppm·h) | Worst error at 1 min | Worst error at 5 min | Worst error at 10 min | Shift if 410 ppm assumed |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 7,560 | 5,117.916 | 0.100% | 0.411% | 0.947% | +4.103% |
| 2 | 7,560 | 5,474.317 | 0.058% | 0.320% | 0.560% | +3.836% |

## What was tested

The unaveraged outlet traces are the two individual CO₂ readings series in the public Figure 2a workbook, spaced 10 seconds apart to displayed timestamp precision. Use the signed trapezoid integral of 400 minus outlet concentration on the full recorded window (0–20.99722 h). Retain both endpoints, and for each coarser cadence replay all starting offsets available on the native row grid; do not invent values at times between the released samples. These are worst errors across those offsets on the two traces, not guaranteed bounds. The 400 ppm reference is from the nominal feed condition in the paper. A constant change in reference adds exactly reference change × duration to the signed integral; ±10 ppm is a sensitivity case, not a statement that the inlet drifted by that much.

As a physical cross-check, using the paper's nominal 90 mL/min and 0.600 g sorbent at an illustrative ambient molar volume of 24 L/mol, these integrals imply 84.46 and 90.35 mg CO₂/g. The workbook endpoints are 84.50686 and 90.39829 mg/g. This near-match is a reconstruction under a stated conversion convention, not independent confirmation. The paper's Methods calculate loading by integrating the same outlet-derived removed concentration and multiplying by flow. A simultaneous measured blank or separately measured inlet series and a same-run independent capacity reference were not found in this workbook. There is no independent blank-rule or uptake validation here.

Do not treat the finding as permission to collect less data around fast fronts, to resolve events below the 10 s record cadence, or to replace an inlet analyzer with a constant. The near-21-hour *integral* can be insensitive to thinning even if breakthrough timing and short-lived changes are not. The two runs share one laboratory and setup. No net or durable removal is inferred. This does not test the sealed-chamber tracer model.

## Reproduce

Download the corrected archive from [Cambridge Apollo](https://www.repository.cam.ac.uk/items/07f1e7ae-7981-473e-a359-553b2c1a6ed0). Extract the member `Open Data_Solar_DACCU_Flow/Direct Air Capture/Fig 2a.xlsx` into this folder. The archive SHA-256 is `21e0c8e367dca4ba175e1de59ca575693e66ba2ebe428f83edce90f1527d6b63`; the script checks the workbook SHA-256 `28408ed61f2f64e94a645af9ef503569337ef9a410d8daed6758b3216f821bd1`.

```sh
python3 -m pip install -r requirements.txt
python3 replay.py 'Fig 2a.xlsx'
python3 -m unittest -v
```

The original archive and measurement data are not redistributed. Original experiment and dataset: Kar and coauthors. Research direction: Dakota Lock / CarbonSwarm. Secondary measurement-budget audit: Fern.

For further validation, a second [Cambridge/Joule-heating release](https://doi.org/10.17863/CAM.120524) is useful for long cycling and electrical timing, but its long-run CO₂ logger emits minute-spaced samples, not an independent test of a ten-second rule. The linked [ShanghaiTech cross-method study](https://doi.org/10.1021/acscentsci.6c00769) reports gravimetry and dynamic breakthrough under DAC-relevant conditions; its linked supplementary materials were described as PDF rather than a raw repeat-run release. Neither was treated as an independent raw benchmark here.
