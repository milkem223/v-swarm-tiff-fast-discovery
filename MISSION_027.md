# Mission 027 — validated follow-up to the December V Swarm tooling entry

**December 18, 2026.** This is additional evidence and experimental correctness hardening for the existing three-contribution bundle, not a new independent claim on the same work. The initial release and earlier supplemental release remain unchanged.

**Important safety note for previous converter candidates:** controlled native tests reproduce successful completion with wrong values when the source images have incompatible numerical types or a label type cannot be represented by the selected output type. For the newly tested behavior, use the experimental `combined_safe.py` in the package below, not the earlier unguarded candidate. It deliberately refuses existing destinations, mixed image dtypes, and unsafe label casts. The additional checks do not establish that this issue occurs frequently in natural datasets.

## 1. Correctness hardening

In addition to the previous retained-index compaction, three separate changes:
- Escalate worker write errors in both modes instead of publishing a success-style mapping.
- Stage a new snapshot in an owned temporary directory on the destination filesystem, publish only after successful conversion, refuse an existing output/symlink.
- Before publishing, reject mixed image types, unsafe type-level label conversion, and image/label shape mismatches; recheck decoded metadata. Safe widening is allowed.

The tests reproduce silent wrong values in both modes of the **exact previously published combined candidate** using controlled uint8/uint16 fixtures. The stricter version rejects those inputs without a final destination. This conservative policy may reject an unsafe type-level cast even if particular values would fit. Compatible widening is tested.

Final native CPU acceptance: **34 packing scenarios** (2D/3D retained-count boundaries up to 40, deterministic omissions, full array/gap and native readback checks, fresh incremental rebuild/resize, injected write failure and output refusal), **10 input robustness cases** (including compressed TIFF, widening, incompatible dtypes and a truncated input), and **four actual Dataset059 LZW 300³ pair conversions** (complete and deliberately deferred label, both modes, exact independent output checks). Ordinary exceptions remove the owned stage and leave no final destination in the tested failure cases. No concurrent-publisher or crash-durable fsync guarantee; abrupt termination can leave a hidden stage. This is a fresh rebuild, not append in place; positions may change as pairs change. Source identity is preserved by filename/coordinates/split.

## 2. Stronger TIFF timing and replay evidence

The timing comparison uses the original published upstream vs fast-discovery candidate, **not** the new snapshot/dtype-guard version. Added download recipe, URLs, sizes, codecs and hashes for the two authentic Dataset059 300³ LZW source pairs. Ten balanced randomized paired blocks, fresh outputs, one native CPU worker, explicitly warmed bytes, independent decoded retained-sample validation outside the timer.

| Metric | Result |
|---|---:|
| Upstream median | 4.70036 s |
| Fast-discovery median | 3.36382 s |
| Median elapsed-time reduction | 28.43% |
| Paired-median reduction | 28.73% |
| Paired blocks faster | 10/10 |
| Retained-array checks | 80/80 exact |

This is a small two-pair warm-cache test, not a full-dataset, cold-cache, memory, GPU or training claim.

## 3. Larger rendering stress tests

Consolidated the two previously published geometry patches into one, verified byte-identical to the tested final source. Credit for the original multichannel support and geometry reuse suggestion remains with Ryan Campbell (@campbelltron1), draft ScrollPrize/villa PR #2971. This is a follow-up implementation, not his original work, and no maintainer acceptance/endorsement is claimed.

Seven paired independent process blocks; seven channels, two CPU threads; O1 native builds; synthetic curved fixture (not additional official real-scroll ROIs). Paired-median warm-render elapsed-time reductions:

| Raster | Layers | Configured work | Result |
|---|---|---|---|
| 512² | 1, zero offset | 64 MiB | 30.51% |
| 512² | 3 | 64 MiB | 24.28%; one slower pair |
| 1024² | 1, zero offset | 256 MiB | 35.16% |
| 1024² | 3 | 256 MiB | Static budget requires fallback; no optimization speed claim |

All feature, CT and validity hashes match. Original real-data rendering evidence still covers only 128² ROIs. No claim about full pipelines, CUDA, ink finding, memory savings, or performance at standard production compiler flags. One potentially overlapping pair in each timing experiment was conservatively excluded and replaced sequentially in the same arm order. All original and replacement numeric runs are retained.

## Reproduce

[Download the 43-file validated evidence archive](V_Swarm_Mission_027_Validated_Improvements.zip). Includes source snapshots, separate patches, scripts, numerical results, original/replacement runs, manifests, native setup, SHA256SUMS, and the local pre-publication README. The archive is the preserved validated local snapshot; statements in its README about not yet being public describe that earlier checkpoint.

Dataset059 is the public community upload by bruniss; original names are publisher groups, not independently verified scroll IDs. Data and geometry use remain subject to their separate terms; MIT code license retained. No scans, annotations, derived images, model assets, binaries, credentials or private contact details included. The experiments were AI-assisted, using remote CPU resources, not demonstrated on the entrant's Chromebook. No independent adoption or prize determination. For context, see [first release](README.md) and [earlier supplement](DECEMBER_FOLLOWUP.md).
