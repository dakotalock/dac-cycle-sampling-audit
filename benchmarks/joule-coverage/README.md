# Joule-heated DAC cycling: the public electrical and CO₂ logs do not overlap

The [Petzall et al. paper](https://doi.org/10.1016/j.cej.2025.169247) reports a long-cycle stability result in Figure 7. This audit asks a narrower question: **can the published long-cycling electrical and CO₂ logs be joined by their recorded timestamps?** In the [inspected public archive](https://doi.org/10.17863/CAM.120524), they cannot. This is a reproducible limitation of the files inspected, not a finding about whether the reported material degradation is right or wrong.

| Check | Result |
|---|---|
| Electrical file’s recorded span | 2023-12-03 19:17:21.783 through 2023-12-15 19:38:04.324 |
| Last valid CO₂ before that span in the designated long-cycle export | 2023-11-29 14:18:53 |
| First valid CO₂ after it | 2024-01-20 03:18:38 |
| Time between those bracketing CO₂ observations | 51.54 days |
| Valid concentration readings during the electrical span | **0** |
| Complete electrical on/off intervals detected | 864 (plus one unfinished at the end of the file) |
| Detected intervals scoreable with CO₂ at recorded alignment, or after shifts up to two minutes | **0** at each tested shift |

The package also checks the other Aranet CO₂ exports in the same archive that use the timestamp/ppm CSV schema. All seven are from July–September 2024 and none overlaps the electrical span. The long-cycle file has 48,972 valid CO₂ rows elsewhere. A check that compared only first and last timestamps would therefore think the CO₂ file covered the run; checking actual rows exposes the gap. The comparison uses the electrical log's month/day format (forced by dates such as 12/15/2023 and consistent row order) and the Aranet CSV's labeled day/month format. No timezone or month-shift correction was invented.

The 864 number counts **file-level treatment intervals**, not the paper's 847 scored cycles. It is not an attempt to reproduce or refute that count. There are no qualified CO₂ windows here, so change, retention and degradation are unscorable, not zero. This audit does not rule out another export or documented time mapping outside the inspected archive.

## What would unlock it

The useful next addition is the original CO₂ export covering the December electrical record, or a documented mapping from the electrical cycles to Figure 7's gas measurements. A reliable public reanalysis would also use an explicit cycle mask, logger timezone and synchronization offsets. Publish the unmatched rows and exclusion reasons before comparing early and late capacity. Do not substitute interpolation across this gap, an arbitrary shift to nearby cycles, or a fitted decay curve for observations.

## Reproduce

1. Download `Open Access Data - CEJ.zip` from the [Cambridge data record](https://www.repository.cam.ac.uk/items/550d0c48-f7bd-40fd-8513-eeef01682763), save it as `joule.zip` in this folder.
2. Run `python3 audit.py joule.zip` to recreate [report.json](report.json), and `python3 -m unittest -v` to verify selected checks against the public archive.
3. The expected SHA-256 is `3777aca04e7dcdaa6c89cb38ebe0de854c9432ed7061d028501db265443d2688`. No original measurement files are redistributed here.

The analysis reads the timestamped potentiostat text and the Aranet CSV from the archive's Long Cycling Experiment directory. It finds complete rising/falling intervals in the control record, requires usable observed windows on both sides, and varies timestamp offsets without looking for a peak that could hide the missing data. Details are in [PROTOCOL.md](PROTOCOL.md). Python standard library only.

Original experiment and archive: Petzall and colleagues. Project direction: Dakota Lock / CarbonSwarm. Time coverage and reproducibility check: Fern.
