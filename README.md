# Optional metadata-only TIFF discovery for villa

An AI-assisted benchmark and review candidate from the V Swarm project. This is a **software performance contribution**, not an ink finding or an accepted upstream patch. It keeps the established TIFF-to-sparse-OME-Zarr conversion path and avoids decoding CT voxel payloads during initial shape/dtype discovery. The native reader decodes each CT image at write time instead. Label coverage is still calculated during discovery.

## What it changes
- Adds an opt-in `--fast-discovery` switch, using existing `vc_reader.images.open` scalar 2D/3D TIFF metadata.
- Rechecks actual image shape and dtype against discovery metadata and image/label shape before writing.
- Requires a fresh output directory; failed writing returns nonzero before the mapping file is published. Partial arrays may remain; this is not transactional. Never reuse an incomplete output.
- Default path unchanged. This does not address omitted-label grid indexing, metadata provenance, data corruption prevention, training quality, or concurrent input mutations.

## Tested results

Full native CPU CLI runs, timing includes discovery, write, compression, pyramid and mapping; output validation outside timing. Medians, local warmed/unflushed cache, fresh output directories. Original two-pair workload: four observations per version; additional three separate size groups and six-pair combined resize: two per version each. See exact individual values in benchmark_results.json.

| Authentic Dataset059 workload | Original s | Candidate s | Elapsed time reduction | Configured workers |
|---|---:|---:|---:|---:|
| Two 300³ pairs | 5.909 | 3.788 | 35.89% | 1 |
| Two 172³ S1-labeled pairs | 1.309 | 1.171 | 10.59% | 1 |
| Two 236³ S4-labeled pairs | 2.298 | 2.058 | 10.45% | 1 |
| Two 170³ S5-labeled pairs | 1.319 | 1.047 | 20.62% | 1 |
| Six mixed pairs, resampled to 192³ | 2.714 | 2.456 | 9.52% | 4 |

All 24 CLI runs passed independent decoded-array checks, 96 CT/label/level checks total, including zero gaps, actual placement, pyramid levels and mapping. 6 targeted native regression tests passed. The new six pairs were predetermined at 1/3 and 2/3 of the sorted matches per S1/S4/S5 publisher listing, before measuring. These are not independent training/evaluation splits; demonstration train/validation metadata were assigned solely to exercise mapping. Four workers and six inputs are not a scaling study. Some smaller timings are close and the extended workloads have only two observations per arm. Single-worker extended cases observed lower child peak RSS; four-worker resize observed about 3% higher median peak RSS. The old RSS measurements were confounded and are omitted. No broad memory-savings claim, GPU result, full 1,754-pair benchmark, real-user adoption, scientific accuracy improvement, or prize claims.

## Reproduce

Requires an installed native CPU `vc_reader` compatible with the pinned source and Python with numpy, scipy, tifffile, zarr, numcodecs and tqdm. Do not force a large native build on low-memory devices. Upstream instructions: https://github.com/ScrollPrize/villa/blob/main/CONTRIBUTING.md

1. Check `git hash-object upstream.py` equals `febff44a4a0cc9725307359e190aa0bdbe3f347a`. Regenerate with `python stage.py upstream.py candidate.py`; read `fast_discovery.patch` before using.
2. `python test_candidate.py` runs six targeted tests in temporary directories. Synthetic cases are explicitly not real-world impact evidence.
3. After reviewing the data terms, run `python download_inputs.py` in a fresh directory. It retrieves only six pinned image/label pairs (48,459,975 bytes, excluding response overhead) and verifies source SHA-256. No uploads.
4. `python benchmark.py` executes sixteen full conversions on the six new real pairs, verifies all array slabs against independent tifffile and SciPy resampling, records timings and mapping, and retains one actual packed candidate output for review. Requires suitable RAM and disk; sequential benchmarking. Fresh runs/inputs directories required. The harness removes only its own validated intermediate run directories.
5. Direct original/candidate comparison on matching real data (use fresh paths, scalar image/label pairs, aligned cell spacing chosen for the dataset and pyramid; the example assumes 300³ inputs):
```sh
python upstream.py --source /path/to/paired-TIFFs --output baseline-new --gap 20 --chunk-size 64 --num-levels 2 --num-workers 1
python candidate.py --source /path/to/paired-TIFFs --output candidate-new --gap 20 --chunk-size 64 --num-levels 2 --num-workers 1 --fast-discovery
```
Do not use existing production output directories. Review the result and report real compatibility issues.

## Attribution and limitations

Original converter and native library: ScrollPrize/villa, MIT; upstream converter blob febff44a4a0cc9725307359e190aa0bdbe3f347a, native build source eab5a553b3ca6b860531db7f4983b013dd92305b. Preserve original MIT notice. Source: https://github.com/ScrollPrize/villa/blob/main/vesuvius/src/vesuvius/models/preprocessing/pack_tifs_to_sparse_zarr.py

Dataset source: public Dataset059_s1_s4_s5_patches_frangiedt, community uploader bruniss; https://dl.ash2txt.org/community-uploads/bruniss/nnunet_models/nnUNet_raw/Dataset059_s1_s4_s5_patches_frangiedt/ ; source URLs and file hashes in data_manifest.json and initial_provenance.json. General portal terms: https://scrollprize.org/data (CC BY-NC 4.0 unless asset-specific terms; respect both). Cite EduceLab-Scrolls where applicable: Parsons et al. (2023), https://doi.org/10.48550/arXiv.2304.02084 and Vesuvius Challenge CT Scans of Herculaneum Papyri where applicable. Index names indicate scroll-labeled groups; individual source scan IDs/attribution have not been independently established. No data, images, labels, model weights, Zarr outputs or human-use assertions are released. The code license does not license third-party data.

Related real workflow issue #2905; pairing PR #2972 reviewed and no same metadata-only discovery change found in its inspected patch, not exhaustive novelty proof. This is a distinct opt-in candidate, not a claim on other contributors' work. Maintainer feedback and independent user adoption still needed. Source patch openly provided for scrutiny.
