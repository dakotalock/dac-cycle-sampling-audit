# Public product-log audit: vapor-promoted DAC

**Question:** Does a public endurance source supply enough information to exercise the [DAC Endurance Ledger](../../tools/endurance-ledger/) on real qualifying product? We found a strong short-run candidate, plus a source-timing discrepancy large enough to matter for product routing. This is a source replay and readiness screen, not a lab campaign.

## Closest dataset: a nine-cycle pilot with measured volume and purity

[Distributed direct air capture of carbon dioxide by synergistic water harvesting](https://www.nature.com/articles/s41467-024-53961-4) reports nine vapor-purge cycles, collection-volume measurement after a condenser, a real-time CO₂ analyzer, and a 97.7% gas-chromatographic product result. This is materially closer to a product-side replay than an uptake-only series. The Fig. 3e worksheet has cycle summary capacities, but the paper describes these as calculated from loading profiles. The Fig. 3d worksheet has **one purity series (121 samples) and five separate cumulative collection-volume curves (27–30 rows each)**. Their reported final volumes range from 1,550 to 1,650 mL. The sheet does not identify a matched, calibrated purity series for each curve. The aggregate GC result is not a per-cycle instantaneous lower bound, and a condenser alone does not establish a shared dry standard-state basis or an intersample bound.

### The two publication artifacts do not give the same switching time

In the publisher's Fig. 3d workbook, the 95% crossing interpolates between 93.30% at 20.33333 min and 96.45% at 20.66667 min, at **20.513 min**. In the rendered panel, the red stroke at the same plotted purity is around **18.25–18.54 min** on an approximate pixel read. The raster is at a fixed published resolution; the script pins that exact figure hash, calibrates the time axis by the 0 and 40 min marks and deliberately uses a short vertical band around the purity threshold. Its band is graphical uncertainty, not instrument uncertainty. We do not know whether an alignment, figure transformation, export difference, or unrecorded provenance explains the discrepancy. Neither representation establishes a hard cutoff for a lab.

For a sensitivity calculation only, treat cumulative volume as linear between each curve's published points and apply both times as hypothetical diversion rules to each curve. The later worksheet cutoff would route away **83–129 mL more collected gas per plotted trace**. Do not call that lost CO₂: the volume is total gas on the source's syringe-volume basis, and applying the shared purity timing to all five traces is not an observed pairing. No source point before the first collection-volume observation was extrapolated. This conditional comparison shows why the clock and cycle ID matter for a 95% product specification.

## Related endurance candidates, and why not to promote them into product logs

- [Proton-trap electric swing adsorption](https://www.nature.com/articles/s41467-026-75916-7), pinned Fig. 4C workbook: **140 uptake entries**, cycles 1–100 and then 110–500 by tens. These are not 500 per-cycle qualified-product measurements. The workbook shows 6.59/6.32/6.16 mmol/g at 1/100/500; the literal 1→100 endpoint arithmetic is **4.097%**, while the paper describes a 3.7% decline. The baseline convention or aggregation may differ; this replay cannot assign a cause. Fig. 4A and voltage traces are not a joined cycle-level product/utility ledger.
- [COF-1000](https://www.nature.com/articles/s41893-025-01735-1) does publish all 200 uptake values in its Extended Data Fig. 2 workbook. They are an uptake series, not received product at a purity bound. Separate outdoor and transfer curves do not supply the missing independent cycle-by-cycle product data.
- [Airthena pilot](https://advanced.onlinelibrary.wiley.com/doi/abs/10.1002/adsu.202000101) reports 2,680 cycles, 8 kg and 70–80% product purity in aggregate. The public article and supplement listing do not establish a compatible per-cycle ledger; the reported aggregate is not a 95%-product trace.

**Next concrete unlock:** obtain one keyed export from the vapor-purge rig: cycle ID on each syringe volume curve and purity trace; the explicit clock origin, synchronization and conditioning delay for both; stated dry basis and collection temperature/pressure; validated time-interval purity bounds or a qualified segregated product stream; per-cycle capacity and the replaceable dry sorbent mass basis. For cost/efficiency comparisons add independent metered heat and electrical subchannels for the same blocks. With those inputs, run the bench and endurance tools first on the short series. For PEI service life, use the [separate endurance experiment](../pei-lifetime-gate/), not the nine-cycle vapor-purge run. No correspondence has been sent.

## Replay

Python with openpyxl and Pillow. The code reads publisher originals, which are not redistributed here:

    python3 audit.py --sources
    # Download each listed URL to the indicated name in one directory.
    python3 -m unittest -v
    python3 audit.py /path/to/source-folder | diff -u results.txt -

Credit: original experimental data to the linked research teams; Dakota Rain Lock and CarbonSwarm for the useful-data criterion; Fern for this audit and replay.
