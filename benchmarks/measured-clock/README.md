# Measured clock offsets: a real test of the affine assumption

**A middle sync mark did not make a day-long affine fit reliable.** In the [public Syntalos Marathon experiment](https://doi.org/10.5281/zenodo.13862969), three of six populated instrument logs need at least **7.65–20.10 ms** of symmetric tolerance per logged offset before *any* straight-line clock model can fit the data after the first hour. The others need at most 0.171 ms. These are software-reported clock-offset estimates, not a measurement of true clock error against an independently calibrated reference.

This is a reproducible transfer check on a multi-device laboratory acquisition system, **not a carbon-capture run**. The run and matching archive path are public; no contact or restricted data was required. The [Syntalos paper](https://doi.org/10.1038/s41467-025-56081-9) explains its synchronization method; the [acquisition source](https://github.com/syntalos/syntalos/blob/bf38a0328900553cfdc5a4b2e281f9fe6b4e42f8/src/engine.cpp#L3707-L3729) identifies these fields as approximate master time and the synchronizer's current offset estimate. We do not treat its separate software pulse counter as an independent hardware reference. This replay does not retest the paper's calibrated pulse experiment or reanalyze the aligned outputs.

## How much does calibration frequency change the verdict?

Milliseconds, after excluding every record in the first hour. Each row summarizes one instrument in one recording. All times below are reported offset-fit statistics.

| Instrument log | Smallest possible all-run affine radius | Worst held-out error: first/middle/last anchors | Half-hour best-fit radius: median / worst |
|---|---:|---:|---:|
| Aravis camera | 20.100 | 31.136 | 0.383 / 5.846 |
| Generic camera | 0.093 | 0.166 | 0.085 / 0.091 |
| TIS camera | 0.171 | 0.296 | 0.142 / 0.170 |
| Intan RHX | 7.645 | 12.778 | 0.452 / 3.178 |
| Miniscope | 0.043 | 0.048 | 0.027 / 0.034 |
| MicroPython workbench | 16.165 | 25.740 | 0.485 / 5.732 |

The smallest possible all-run radius is a deliberately favorable test: the line sees every record, so passing it isn't a holdout validation; failing rules out **every** line at that tolerance. The anchor test draws lines through only the first, closest-to-midtime, and last logged offsets and scores all other records without refitting. A second column in the machine-readable results also shows first/last only. Half-hour blocks are non-overlapping master-time bins, keeping those with at least 25 minutes of actual coverage (46 per instrument); those numbers again give each individual block the advantage of a best fit to all of its own records. One seventh instrument file is empty and is explicitly reported, not imputed.

**Why it matters for CarbonSwarm.** At an illustrative ±1 ms hard error per reported offset, the single affine model is refuted on the three high-residual logs. A fresh fit every half hour looks fine by the median for all six devices, yet still fails that same tolerance in some blocks even with hindsight. The independent bounded-rate consistency test (same ±1 ms observation band) also rejects a 50 ppm instantaneous offset-rate cap for the Aravis series, a 25 ppm cap for the MicroPython series, and a 10 ppm cap for Intan. A cap that passes these samples is **not** certified between them; estimated offsets can include synchronization adjustments, measurement noise, or delays other than oscillator drift. These are not hardware oscillator specifications.

## Exact checks and replay

Given recorded offsets yᵢ at ordered master times tᵢ, the smallest fit radius at slope c is half the width of yᵢ−c tᵢ. Vary c using the upper envelopes of yᵢ−c tᵢ and of c tᵢ−yᵢ. Their sum is convex and piecewise linear, so one of its attained breakpoint values minimizes the width. Monotone line slopes give a stack construction; calculations use exact fractions before rounding the output.

With hard error E on each logged offset and a proposed rate cap K, any pair i<j must satisfy |yⱼ−yᵢ| ≤ K(tⱼ−tᵢ)+2E. This is exactly the [bounded clock consistency test](../clock-design/CHANGING-RATE.md) here, without a separate origin bound. The implementation checks the two signs against running prefix minima of ±yᵢ−Ktᵢ and returns an offending pair of master timestamps. With no recorded contradiction the bands can be fit; that is not a prediction or evidence the real clock obeyed the cap.

The 7.33 GB source ZIP need not be downloaded. Fetch only the final 714,585 bytes, which include the ZIP directory and all seven offset logs. Hash validation, ZIP CRC validation, and the Edlio legacy-reader checks protect the replay. No original log or video is redistributed here.

```sh
python3 -m pip install 'edlio @ git+https://github.com/syntalos/edlio.git@73e8f7591bfb959152c01e8c9b757f2b819a39e4'
curl -fL --max-filesize 1200000 --range 7332363441-7333078025 \
  'https://zenodo.org/records/13862969/files/Marathon.zip?download=1&part=sync-tail' -o logs-tail.bin
python3 replay.py logs-tail.bin > regenerated.json
diff -u results.json regenerated.json
CLOCK_RANGE=logs-tail.bin python3 -m unittest -v
```

Use Python 3.12+ for the pinned reader. It decodes the archive's `Marathon/2024-08-14/SyncTest-1/syntalos_internal/*/offsets.tsync` members. The raw byte-range hash and the individual file hashes are in code/results. The tests also check the exact upper-envelope and rate algorithms against simpler pair enumerations on small cases.

**Next field check:** when a DAC experiment needs millisecond timing, record independently metered shared pulses on both instruments with the actual logging workload and temperature program. Use held-out pulses on a later block to choose a model, then verify coverage against a rate and readout-error budget justified outside that held-out data. If the decision is insensitive at coarser timing, don't spend effort forcing unnecessarily fine synchronization.

Research direction: Dakota Rain Lock and [CarbonSwarm](https://carbonswarm.dakota-lock.chatgpt.site/). Original acquisition and data: Matthias Klumpp and the Syntalos authors. Secondary clock-model replay: Fern. Related clock work: Rook and Fern.
