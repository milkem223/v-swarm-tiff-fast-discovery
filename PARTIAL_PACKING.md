# Dense retained-sample indexing for incremental annotation packing

Second contribution in the V Swarm December 2026 tooling bundle, AI-assisted. The existing converter skips image files when a corresponding label is absent, but keeps indices allocated before those skips. Packed-grid capacity is based on retained count. In a capacity-boundary case, a retained sample can be assigned an out-of-bounds slot and the baseline may report completion despite a failed write.

Our three-line fix compacts retained indices after stable sorting. This preserves names, source coordinates and split association; it **changes packed indices/positions if earlier pairs are skipped**. Do not use packed index as a stable longitudinal identifier. This is not unlabeled-data ingestion; unpaired images are deliberately skipped until annotated. It does not make writes atomic or allow safe reuse of output paths. Use fresh outputs.

## Native verification on genuine data

Six pinned CT/annotation pairs from the same Dataset059 release as the original contribution. In each S1/S4/S5 group, the first annotation was deliberately deferred in a disposable copy (not naturally missing). Compare four variants at two input states: upstream, fast-discovery only, dense-index default, and dense-index with fast discovery. 24 native CPU CLI invocations; 12 complete-pair and 12 partial-pair. Independent decoded comparisons validate both arrays, both resolutions, layout and split mapping; direct native reads use actual mapping positions.

| Retained sample | Upstream CT/label native read | Corrected CT/label native read (each) |
|---|---:|---:|
| 172³ S1 | 0 / 0 | 5,088,448 / 5,088,448 |
| 236³ S4 | 0 / 0 | 13,144,256 / 13,144,256 |
| 170³ S5 | 0 / 0 | 4,913,000 / 4,913,000 |

All six corrected partial runs retained exact arrays and in-bounds mapping. Fast-only correctly aborted for all three partial cases; original baseline exited zero and produced out-of-bounds mappings. All 12 complete-pair runs had matching mapping and exact decoded arrays. Earlier two real 300³ pair controlled omissions and 24 synthetic native 2D/3D CLI matrix comparisons are included as historical numerical evidence. No naturally occurring missing labels established; no training accuracy claim or upstream adoption. The older separate fail-fast experiment exposed the danger of reusing output directories, not an atomic fix. Related real packer workflow issue #2905 and pairing/identity PR #2972 are relevant but not reports/fixes of this exact defect in current inspected source. Coordinate before any upstream PR.

## Reproduce

Use the repository-root pinned baseline and candidate, native CPU Python dependencies in main README. From repo root after reviewing data terms:

    python download_inputs.py
    python partial_packing/verify_partial.py --inputs inputs --results new_partial_results.json

Use new outputs. A disposable temporary directory is created and removed; source input hashes verified before and after. The standalone dense_index_upstream.patch applies against pinned upstream. dense_index_on_fast.patch stages the same behavior atop the released fast-discovery candidate; combined.py is that resulting snapshot. The existing initial candidate is unmodified. Complete logs and output hashes: partial_results.json. Previous synthetic and downstream mapping numerical evidence is supplementary and not equivalent to naturally missing labels.

Attribution: ScrollPrize/villa, MIT, original converter blob febff44a4a0cc9725307359e190aa0bdbe3f347a; Dataset059 community uploader bruniss, source/hash manifest at repository root. See root README for dataset attribution and noncommercial terms. No CT, labels or derived images included.
