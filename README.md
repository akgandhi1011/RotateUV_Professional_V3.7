> **Stage 3.2 A/B is experimental.** The current production default remains the verified Stage 3.1 six-chart route. See [STAGE32_README.md](STAGE32_README.md) for the optional feature-graph candidate, independent testing, and rollback.

# RotateUV Professional — Stage 3 seam-network development build

**Current worker:** `RotateUV_AutoSeam 3.8.2-stage3`  
**Goal:** Seam placement that stays geometrically consistent as rounded-box fillet segments increase from 1 through 32.  
**Compatibility:** Existing triangulated OBJ input, `RUVSEAM 1` seam output, existing Unfold UV MAXScript interface. No new runtime libraries.

## What Stage 3 changes

Unlike Stage 2 (diagnostics only), Stage 3 changes actual seam placement for high-confidence rounded boxes:

1. Identify six large planar cores, twelve fillet bands and eight corner patches using the Stage 2 connected-surface classifier.
2. Use the intrinsic primary-face directions instead of world XYZ and independently selected edge-angle thresholds.
3. Assign each triangle to one signed primary-surface region and propose region-boundary cut edges. The resulting seam graph follows twelve coherent transition paths connecting eight corner junctions, not every small fillet edge.
4. Require six connected disk-topology charts, rejecting the candidate and retaining the old planner if this is not achieved.
5. Preserve existing specialized primitive paths (cylinder, tube, sphere, torus, etc.) and the legacy curvature-relief pass for other objects. For accepted rounded boxes no extra relief slits are added.

This is a deliberately **narrow and testable milestone**, not an arbitrary-feature classifier, general global optimization solver, or a change to Max's native Unfold3D solver. Exact mesh-edge counts increase with tessellation; the **physical seam-network structure** remains the same. One-segment chamfers cannot represent an internal mid-fillet seam geometrically.

## Offline results (test fixtures, not Max)

| Rounded fillet segments | Before (Stage 2) charts | Stage 3 charts | Stage 3 seam edges | Stage 3 maximum LSCM stretch | Stage 3 flips |
|---:|---:|---:|---:|---:|---:|
| 1 | 4 | 6 | 20 | 1.2916 | 0 |
| 2 | 4 | 6 | 28 | 1.0694 | 0 |
| 3 | 2 | 6 | 36 | 1.1601 | 0 |
| 5 | 1 | 6 | 52 | 1.1480 | 0 |
| 8 | 1 | 6 | 76 | 1.1579 | 0 |
| 16 | 1 | 6 | 140 | 1.2008 | 0 |
| 32 | 1 | 6 | 268 | 1.2671 | 0 |

All 56 generated rounded-box variants passed the six-disk-chart, connected-network, geometric-path and transform/triangulation invariance checks. The ten existing primitive regressions, Stage 2 recognition checks, malformed-OBJ tests, V3.8 cone regression and distortion math tests passed locally using GCC 14.2, NumPy 2.3.5 and SciPy 1.17.0. The **offline two-pin LSCM proxy does not reproduce 3ds Max Unfold3D**; native UV behavior still needs a separate in-app test.

## Build using GitHub Actions

You can update an existing Stage 2 GitHub repository with **the changed-files-only ZIP**. The precise nine REPLACE and three ADD paths are listed in [STAGE3_README.md](STAGE3_README.md).

- Workflow: `.github/workflows/build-windows.yml`
- Action: **Build RotateUV Stage 3 (Resolution-Independent Seams)**
- Artifact: **`RotateUV-Professional-Stage3-Windows`**
- Expected version: `RotateUV_AutoSeam 3.8.2-stage3`

The workflow checks out on **Linux**, stages only supported source files, transfers them as a clean artifact, and builds with MSVC on **Windows**. This prevents the previous Windows checkout failure caused by an invalid filename committed elsewhere in the GitHub repository. It runs 10 primitive quality gates, all 56 Stage 3 meshes, Stage 2 recognition, curvature relief and distortion checks **before** uploading the Windows executable.

## Install/test in 3ds Max

Keep your current working EXE as a backup. After GitHub Actions succeeds and the resulting executable is approved for your environment, replace **only** `RotateUV_AutoSeam.exe` in the *actual folder used by Unfold UV*. No `.ms`, `.mse`, `.mcr`, icons, MZP or other 3ds Max files need changing. Restart Max; create comparable rounded boxes with chamfer segment counts 1, 2, 3, 5, 8, 16, 32; run **Auto Seam > Analyze > Preview > Apply** on copies.

For local A/B diagnostics:

```text
RotateUV_AutoSeam.exe --version
RotateUV_AutoSeam.exe sample.obj new.seams --verbose --diagnose-surfaces
RotateUV_AutoSeam.exe sample.obj old.seams --no-rounded-box-seams
```

On a recognized rounded box, verbose stderr should include `path=rounded-box-region-net`; in the same run the diagnostic output should classify it as `CLASS ROUNDED_BOX` with `PRIMARY_PLANES 6`, `FILLET_BANDS 12`, `CORNER_PATCHES 8`. The explicit `--no-rounded-box-seams` comparison flag gives the original Stage 2 planner without requiring a second worker.

## Contents and limitations

| File | Role |
|---|---|
| `src/autoseam_worker.cpp` | Worker, Stage 3 dispatch and original primitive planners |
| `src/surface_recognition.h` | Stage 2 coherent-region recognition with stable intrinsic axis ordering |
| `src/rounded_box_seams.h` | New Stage 3 six-region seam-network planner and topology gate |
| `tests/test_stage3_seams.py` | 56-mesh seam-network, transform, topology, geometry and LSCM quality regression |
| `tests/rounded_box_stage2.py` | Expanded deterministic generator (round/rectangular, mirrored, rotated) |
| `.github/workflows/build-windows.yml` | Linux-to-Windows source staging, MSVC compilation and gated artifact upload |
| `STAGE3_README.md`, `VALIDATION.md` | GitHub replacement checklist and evidence |

**Known limits:** not tested interactively in 3ds Max; the GitHub MSVC build is for the user to execute; this stage intentionally does not cover every fillet topology, holes, irregular organic surfaces or high-confidence classification on arbitrary production meshes. The worker requires triangulated OBJ input. An internally generated development Linux executable is not a Windows EXE.


### Stage 3.1 test build
See `STAGE31_README.md` for the Stage 3.1 GitHub file update list, the separate single-file 3ds Max test script, and unverified integration limitations.
