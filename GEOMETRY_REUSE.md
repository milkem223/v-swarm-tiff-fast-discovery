# Bounded CPU multichannel surface geometry reuse

Third contribution in the V Swarm December 2026 tooling bundle, AI-assisted. **Original multichannel support and the suggestion to share geometry points belong to Ryan Campbell (@campbelltron1), draft [ScrollPrize/villa #2971](https://github.com/ScrollPrize/villa/pull/2971), head 99d361f032640e9c0321b7876631184830e412dc.** This is a separately implemented follow-up, not that original fix, not an accepted PR, and not a claim he endorsed or collaborated on it. We asked about collaboration in the [PR discussion](https://github.com/ScrollPrize/villa/pull/2971#issuecomment-7825813076); no reply at release.

Changes: preserve exactly the existing tile resampling points/normals and centre in the CPU blocking all-channel loop, then reuse those coordinates for subsequent channels. No interpolation/voxel math changes. Additional cache bounded by min(16 MiB, sampling_work_bytes/8); on unsupported/over-budget requests or allocation failure falls back to draft path. CUDA, single-channel and other unsupported paths unchanged. Additional cache bound, not total-process memory cap.

## Official-data-only practical demo

Two actual published surface regions from PHerc0841 scan 20250821151531 and PHerc0139 scan 20250728140407 (level-2 scans and published tifxyz meshes, official Vesuvius Challenge data). Eight conventional local CT-derived channels (raw, two Gaussian scales, high-pass, gradient magnitude, Laplacian, two directional derivatives); no third-party embeddings, models, weights or ink inference. Four fixed 128² CPU render-to-PNG cases: one and three layer outputs for each region, 10 measured runs per arm, sequential ABBA, two native threads, warmed readers, precomputed channels. Compared to actual native baseline from #2971 draft (not main).

| Case | Draft render ms | Follow-up ms | Time reduction | Render-to-PNG reduction |
|---|---:|---:|---:|---:|
| PHerc0841 one | 13.059 | 8.079 | 38.14% | 30.77% |
| PHerc0841 three | 23.164 | 18.196 | 21.45% | 18.75% |
| PHerc0139 one | 11.690 | 8.094 | 30.76% | 23.98% |
| PHerc0139 three | 21.076 | 14.656 | 30.46% | 26.16% |

All feature data, CT, valid masks, and panel PNG hashes matched across each repeated A/B run. A geometry-only screen required a ten-voxel filter-support margin; initial PHerc0139 region failed that stricter criterion, so before final ABBA sequence a fixed distance-ordered search selected (4416,1152), first complete 128² region. Initial incomplete measurements excluded. Every final interpolation footprint passed interior coverage check. The views are exploratory density/contrast aids, not ink probabilities or improved scientific accuracy. Excludes data download, feature generation, reader opening and full pipeline; no general speed or RAM savings, CUDA validation, model/training results, or unwrapping claims. Peak RSS varied and was sometimes higher. Earlier synthetic 10-case rendering regression on original 8 MiB cache patch was exact; both draft and initial candidate upstream test_surface had 23 passed, 1 CUDA skipped; final 16 MiB cache candidate source-reader suite 60 passed, 2 skipped. Not entire upstream suite.

## Reproduce
Review NATIVE_SETUP.md and pinned environment/dependency description. Use two isolated native CPU builds with same dependencies and flags. Start with villa base eab5a553b3ca6b860531db7f4983b013dd92305b. Retrieve author's draft patch at https://github.com/ScrollPrize/villa/pull/2971.patch at head 99d361f032640e9c0321b7876631184830e412dc. Exact captured patch SHA-256 f1f0b58cef365f734f53341586f95e95812a2d84449d2f984bb82967d2e31f67; if upstream changes, retrieve pinned original commit patch and verify against original source before proceeding. Apply draft to both builds, then apply v_swarm_geometry_cache.patch and large_geometry_cap.patch to follow-up build only. Preserve upstream MIT license. Original contributor's patch is not distributed in this release. Build/stage both packages separately as in native setup; ensure imports and library paths use matching builds. CPU Linux GCC 14.2, -O1, CMake Release, CUDA off. ENVIRONMENT.json is historical pre-native-install environment; final builds are actual native binaries.

From this folder, with native dependencies, SciPy, NumPy, Zarr and Pillow, use fresh working directories:

    python prepare_ct.py
    # Optional geometry-only reproduction of original selection:
    python select_interior.py
    # Use matching PYTHONPATH and LD_LIBRARY_PATH for each build.
    # Draft for draft_a/draft_b, candidate for candidate_a/candidate_b.
    python bench_ct.py --variant draft_a --output private_renders
    python bench_ct.py --variant candidate_a --output private_renders
    python bench_ct.py --variant candidate_b --output private_renders
    python bench_ct.py --variant draft_b --output private_renders
    python compare_ct.py

Use OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1. The commands replace historical per-run JSON files; copy them first for comparison. Official source URLs, byte lengths and SHA-256 in official_manifest.json; numerical evidence in per-run JSONs and official_ct_comparison.json. Raw image/mesh/derived feature files and private PNGs intentionally not redistributed. bench_native.py provides original deterministic synthetic cases; no real data required.

## Data and credit
Vesuvius Challenge — CT Scans of Herculaneum Papyri and corresponding official published segments, CC BY-NC 4.0 unless asset-specific terms apply: https://scrollprize.org/data. Software patches are MIT (original notice retained in root). No third-party feature or model assets included, used in this release's evidence, or claimed to be MIT. Competition research, not commercial licensing of the data. No upstream acceptance or independent user adoption claimed.
