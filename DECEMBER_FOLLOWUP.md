# December 18, 2026 — V Swarm Progress Prize supplement

Two independently scoped AI-assisted tooling improvements supplement the previously released TIFF fast-discovery contribution. Evaluate as a single December tooling bundle, not a duplicate of the first submission.

## 2. Correct partial-annotation packing
- [Technical notes](PARTIAL_PACKING.md), [standalone dense-index patch](dense_index_upstream.patch), [patch on the prior fast-discovery candidate](dense_index_on_fast.patch), [full numerical evidence](partial_packing_results.json).
- [Complete reproducibility package](V_Swarm_Partial_Packing.zip) (contains source, combined candidate, native CLI checks, exact hashes and historical regression evidence; unzip then run commands in partial_packing/README.md).
- Verified 24 authentic-data native CLI invocations, controlled omissions and complete-pair controls across three groups. All six corrected partial runs recovered exact retained CT/annotation data. Upstream produced zero native read voxels for the retained pair in each partial group, despite reporting completion. No naturally missing annotations demonstrated.

## 3. Bounded CPU surface geometry reuse
- [Technical notes](GEOMETRY_REUSE.md), [candidate patch](v_swarm_geometry_cache.patch), [bounded-cache follow-up](large_geometry_cap.patch), [numerical comparison](official_ct_render_comparison.json).
- [Complete reproducibility package](V_Swarm_Geometry_Reuse.zip) (contains patch, source provenance, exact benchmark scripts and all individual ABBA measurements; unzip for geometry_reuse/README.md).
- Full credit to Ryan Campbell (@campbelltron1) for original #2971 draft and suggestion to share geometry. Our separately implemented bounded cache is not the original fix and is not endorsed or accepted upstream. Official CT and tifxyz only, PHerc0841 and PHerc0139; conventional contrast channels; 21.45–38.14% less median render time, 18.75–30.77% less median render-to-PNG time, exact output hashes in four configurations. No CUDA, actual ink detection, full-pipeline or RAM-savings claim.

Code and patches MIT, upstream notice retained. Public archives contain text code, documentation, manifests, numerical evidence only. No scans, annotations, model weights, derived images, binaries, or credentials. Official data license and attribution in individual notes. The initial release remains unchanged.
