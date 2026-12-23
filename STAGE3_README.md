# RotateUV AutoSeam — Stage 3: segment-independent rounded-box seam networks

**Build identifier:** `RotateUV_AutoSeam 3.8.2-stage3` (development build).

**Scope:** This release changes actual seam placement for **high-confidence rounded boxes**. It retains the previous algorithms on all other geometry and continues emitting the original `RUVSEAM 1` protocol. It is NOT a complete global UV optimizer, and the 3ds Max Unfold3D step is unchanged.

## What changes in the C++ engine

Stage 2 classifies a connected component by **six dominant planar cores**, **twelve coherent rounded transitions** and **eight corner patches**. Stage 3 uses those six primary surface directions as an intrinsic, object-oriented frame. Each triangle is assigned to the closest primary normal direction (signed), rather than receiving a seam based on its *individual edge dihedral angle*. The boundaries between six coherent face regions become candidates for a connected seam network.

The planner accepts the network **only** if it generates exactly six face-connected charts, each with a single boundary and Euler characteristic 1. It does not cut every intermediate fillet edge. Rejected proposals fall back to the existing planners. A stable vertex-identity tie-break prevents perfectly symmetrical boxes from selecting different equivalent axes when rotated, uniformly scaled, mirrored or reordered by face.

For this recognized shape, the previous curvature-relief pass is deliberately skipped: the six-region chart topology is already validated, and additional local slits would add fragmentation. Other geometry retains the original curvature-relief behavior and disk repair.

**Geometric limitation:** A one-segment bevel has no interior mesh edge on which to place a mid-fillet seam; it cannot have precisely the same seam curve as a highly subdivided rounded fillet. The six-region semantic layout nevertheless remains the same.

## Exact GitHub update checklist (from the Stage 2 repo)

**REPLACE these 9 files:**

1. `src/autoseam_worker.cpp`
2. `src/surface_recognition.h`
3. `.github/workflows/build-windows.yml`
4. `tests/rounded_box_stage2.py`
5. `tests/run_regression.py`
6. `README.md`
7. `CHANGES.md`
8. `VALIDATION.md`
9. `tests/README.md`

**ADD these 3 files:**

1. `src/rounded_box_seams.h`
2. `tests/test_stage3_seams.py`
3. `STAGE3_README.md`

**UNCHANGED:** all `.ms`, `.mse`, `.mcr`, icons, `UnfoldUV_Distortion.ms`, `tests/test_surface_recognition.py`, `tests/fixtures.py`, `STAGE2_README.md`, `.gitignore`, other tests.

Upload the **contents** of the changed-files ZIP to the repository root, retaining the nested directory structure. Never upload the ZIP as an extra parent directory. Keep a backup of the Stage 2 and production V3.8 files. The Windows GitHub workflow still uses **Linux source staging followed by Windows MSVC compilation**, because an older GitHub repository had a Windows-invalid tracked pathname.

**Compile:** GitHub > Actions > **Build RotateUV Stage 3 (Resolution-Independent Seams)** > Run workflow. A successful run should end with `RotateUV-Professional-Stage3-Windows`, containing `RotateUV_AutoSeam.exe`. The artifact is uploaded *only after* regression tests pass.

**Install for test:** close 3ds Max, back up the previous active EXE and replace **only `RotateUV_AutoSeam.exe`** in the exact location used by Unfold UV. Do not replace the MAXScript UI or reinstall an MZP. If the EXE cannot be matched to source/approved by your IT process, do not run it.

**Verify:**

```
RotateUV_AutoSeam.exe --version
# RotateUV_AutoSeam 3.8.2-stage3

RotateUV_AutoSeam.exe "C:\Tests\rounded_box_16.obj" "C:\Tests\rounded_box_16.seams" --verbose --diagnose-surfaces
# stderr: CLASS ROUNDED_BOX ... path=rounded-box-region-net ...

RotateUV_AutoSeam.exe "C:\Tests\rounded_box_16.obj" "C:\Tests\rounded_box_16_old.seams" --no-rounded-box-seams
# For comparison, restores the Stage-2 seam-planning route.
```

The `.seams` text output is used by the existing MAXScript: do not open it as an OBJ. For visual testing use Unfold UV > Auto Seam > Analyze > Preview > Apply on copies of rounded-box models with **1, 2, 3, 5, 8, 16 and 32** fillet segments. Compare coherent physical seam paths, not the total number of selected edges. In particular, verify no unexpected seams through planar faces or around every small fillet edge.

## Offline regression results (GCC, two-pin LSCM proxy)

| Quarter-fillet segments | Stage 2 charts | Stage 3 charts | Stage 3 seam edges | Stage 3 max stretch | Stage 3 flips |
|---:|---:|---:|---:|---:|---:|
| 1 | 4 | 6 | 20 | 1.2916 | 0 |
| 2 | 4 | 6 | 28 | 1.0694 | 0 |
| 3 | 2 | 6 | 36 | 1.1601 | 0 |
| 5 | 1 | 6 | 52 | 1.1480 | 0 |
| 8 | 1 | 6 | 76 | 1.1579 | 0 |
| 16 | 1 | 6 | 140 | 1.2008 | 0 |
| 32 | 1 | 6 | 268 | 1.2671 | 0 |

The count of selected *mesh edges* increases with tessellation, but the **physical seam network stays at twelve connected fillet curves and eight three-way corner junctions**; it is not cutting every new intermediate fillet ring. All six Stage 3 charts are topological disks in the supplied fixtures. For the N=32 cube, the previous one-chart meridian layout gave offline max stretch ~181,873 and 1,022 inverted triangles; the Stage 3 six-chart layout gave ~1.267 and zero inverted triangles. A bad two-pin LSCM layout can exaggerate the magnitude of this comparison; do not extrapolate the numerical ratio to Autodesk Unfold3D.

Additional checks: 56 round-box variations (7 segment counts x base, rotation, alternate triangulation, scaling 0.1 and 10, reflection, rectangular dimensions and face-order shuffle), 10 unchanged primitive regressions, invalid OBJ tests, curvature-relief benchmark, Stage 2 geometry diagnostics, distortion regression. The pose-equivalent variants have exactly equal seam-edge sets by vertex identity; semantic seam paths persist across segment counts. The N=1 seam is furthest from the ideal centerline because of missing interior edges.

**Not yet verified:** MSVC compilation on your GitHub run; interactive 3ds Max 2026/2027 seam-preview/Unfold3D behavior; arbitrary fillets, holes, non-manifold components and production assets. These require future stages and additional real-object tests.
