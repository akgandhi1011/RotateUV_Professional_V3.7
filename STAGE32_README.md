# RotateUV Stage 3.2 — Experimental Feature-Graph A/B (NOT a production fix)

## Reason for this development

The user reported that Stage 3.1 made formerly acceptable chamfered-box seam previews look like the unwanted 8-segment pattern. The six-chart region count alone was an insufficient acceptance test. The uploaded 3- and 6-segment OBJs also contain identical geometry, so those two archive members cannot prove a segment-dependent difference. No 3ds Max runtime is available for validating the exact viewport result.

To avoid another unverified EXE replacement, Stage 3.2 produces TWO Windows binaries from the same checked source. The baseline retains Stage 3.1 routing byte-for-byte on recognized rounded boxes. The optional candidate uses a whole-feature adjacency graph and a conservative four-chart layout. **Do not assume the candidate matches the artist's preferred reference.**

## New experimental algorithm

1. Use the Stage 2 six-planar-core recognition and the Stage 3.1 six-chart disk net as a validated starting point.
2. Group the full seam network into 12 contiguous, unbranched fillet-boundary curves, each connecting a pair of primary surface regions. Each group is one edge in the SIX-node region adjacency graph, not a collection of independent local cuts.
3. Score pairs of complete boundaries by *3-D arc length*. Select two boundaries that touch four distinct primary regions (avoids a three-region chain), maximizing the length saved. Quantize length comparisons and break ties using intrinsic region order for rotation/scaling consistency.
4. Keep these two **entire** boundaries uncut. All other seams remain unchanged. Reject the candidate if any arc is fragmented, any seam graph has loose endpoints, or the result is not exactly four connected disk charts.
5. Fall back transactionally to the unchanged Stage 3.1 six-chart network if any validation fails. No other primitive or geometry-processing path is modified.

This is **global feature-level cut selection**, not a completed UV distortion optimizer. It intentionally trades higher potential UV stretch for fewer seams. Surface-visibility weights and actual Unfold3D feedback are not implemented. It cannot directly address a possible MAXScript geometric-index correspondence issue.

## Exact GitHub update list (based on Stage 3.1)

REPLACE:
- `src/autoseam_worker.cpp`
- `.github/workflows/build-windows.yml`
- `tests/run_regression.py`
- `tests/test_stage3_seams.py`
- `README.md`
- `CHANGES.md`
- `VALIDATION.md`

ADD:
- `src/rounded_box_feature_net.h`
- `tests/test_stage32_feature_graph.py`
- `tests/test_stage32_private_obj.py` (optional offline test; contains no user meshes)
- `STAGE32_README.md`

UNCHANGED: `src/rounded_box_seams.h`, `src/surface_recognition.h`, all `.ms`, `.mcr`, `.mse`, icons and textures, and all other tests. Do not change or reinstall your existing Unfold UV UI.

## GitHub Actions and safe A/B use

Keep the Linux source staging -> Windows MSVC compilation workaround. GitHub Actions outputs two binaries in `RotateUV-Professional-Stage32-AB-Windows`:

- **`RotateUV_AutoSeam.exe`** — regression-equivalent Stage 3.1 baseline, labeled `3.8.4-stage3.2-baseline`.
- **`RotateUV_AutoSeam_Stage32_Candidate.exe`** — experimental four-chart graph strategy, labeled `3.8.4-stage3.2-candidate`.

Do **not** replace the active EXE until the build tests pass and you have backed it up. For testing only, keep both files in a separate test folder, close 3ds Max, temporarily copy the candidate to the exact active location AS `RotateUV_AutoSeam.exe` (after backing up the original first), and run on duplicate scenes. To roll back, restore the original from backup. Do not install the `.ms` from this experimental repository, and avoid mixing the standalone Rotate UV macro with the encrypted Unfold UV release.

The built-in worker also accepts `--stage32-feature-net` or `--stage32-baseline` to override routing in command-line tests without changing the MAXScript-to-worker protocol (`RUVSEAM 1`).

## Offline regression findings — actually executed

- Existing 10 primitive/protocol/malformed-input tests passed on baseline.
- Existing 80 segment/pose/triangulation Stage 3 seam tests passed unchanged on baseline.
- New 80 experimental variants passed: four disk charts, zero dangling cuts, deterministic output, reduced seam length, no base-fixture LSCM flips. Bidirectional sampled 3-D seam-curve consistency was checked against the 32-segment reference (95th percentile drift at most 5% of box width for N>=2; N=1 allowed 10% because no mid-fillet edge exists).
- Private OBJ test ZIP (1,3,6,8,10,16 segments) passed in a local-only evaluator. The private OBJ files are **NOT included** in this public ZIP.

| User OBJ | Baseline charts | Candidate charts | Cut edges (before -> after) | Physical seam length (before -> after) | Offline max LSCM stretch (before -> after) |
|---|---:|---:|---:|---:|---:|
| 1 | 6 | 4 | 20 -> 16 | 272.03 -> 205.82 | 1.302 -> 1.396 |
| 3 / 6 (identical OBJ geometry) | 6 | 4 | 84 -> 70 | 281.31 -> 216.59 | 1.150 -> 1.362 |
| 8 | 6 | 4 | 116 -> 94 | 286.12 -> 219.25 | 1.165 -> 1.417 |
| 10 | 6 | 4 | 140 -> 114 | 285.06 -> 218.64 | 1.184 -> 1.421 |
| 16 | 6 | 4 | 212 -> 174 | 284.32 -> 218.37 | 1.223 -> 1.482 |

**Tradeoff**: roughly 23% shorter seams in these user samples but HIGHER stretch in the offline two-pin LSCM proxy. This is not proven to improve the observed 3ds Max visual result. A better-looking seam layout must be approved visually before treating Stage 3.2 as a replacement for the working version.

## Remaining gaps / acceptance gate

1. Real 3ds Max 2026 Unfold UV preview with a *genuine working reference* for 4,6,10 segments and failing 3,8,16; current uploaded `3.obj` and `6.obj` are identical.
2. Actual Max `snapshotAsMesh` -> Unwrap UVW edge correspondence (C++ OBJ data alone cannot resolve this).
3. Unfold3D distortion and overlap after Apply/Unfold, not just LSCM proxy.
4. Production models with unequal/nonuniform fillets, openings, non-manifold components, irregular triangulation.

**Release policy:** This is an A/B candidate branch, NOT a finished Stage 3.2 fix. Do not delete the Stage 3.1 backup. The next release requires artist-approved physical seam routing on both previously correct and incorrect models.
