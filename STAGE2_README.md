# RotateUV AutoSeam — Stage 2, geometric recognition diagnostic

Version: **3.8.1-stage2** (development build, not an improved seam planner).

## What this build adds

- A new geometric recognition pass for high-confidence rounded boxes. It identifies six dominant planar primary surfaces using **connected coplanar regions fitted to fixed seed planes**, weighted by physical surface area. Unlike transitive edge-angle flood fills, a 90-degree fillet cannot become one plane simply by subdividing it. The canonical planar-bevel box is reported separately as `CHAMFERED_BOX`.
- Identifies **12 connected edge-fillet bands** and **8 connected corner transition patches** from surface normals in an intrinsic three-axis frame; no world-axis bounding-box assumption.
- `--diagnose-surfaces` emits a machine-readable one-line report per mesh component on stderr, leaving the `RUVSEAM 1` output file unchanged.
- True **1, 2, 3, 5, 8, 16, 32** quarter-fillet interval tests, plus alternative triangulations, rotations/translations and uniform scales.
- **No changes to seam selection, source MAXScript, MCR, UV coordinates or installed Unfold UV tool.** In particular, the old planner can still misroute high-segment rounded boxes to the sphere planner. That is precisely the Stage 3 task.

## Build on GitHub

Create a new branch first (suggested name: `stage2-surface-recognition`). Upload the changed files under their exact paths, then run **Actions > Build RotateUV Stage 2 (Surface Recognition) > Run workflow**. Linux staging is deliberately retained because the existing repository was previously affected by a Windows-invalid filename.

The Windows artifact is `RotateUV-Professional-Stage2-Windows`. It contains `RotateUV_AutoSeam.exe`, which should report `RotateUV_AutoSeam 3.8.1-stage2` for `--version`.

Do **not** overwrite the installed production V3.8 executable to evaluate Stage 2. Keep this EXE in a separate test folder and run its diagnostics against triangular OBJ exports.

## Windows command prompt: inspect a triangulated OBJ

From a command prompt in the downloaded artifact folder (adjust the OBJ path):

```cmd
RotateUV_AutoSeam.exe --version
RotateUV_AutoSeam.exe "C:\Meshes\rounded_box_16.obj" "C:\Meshes\rounded_box_16.stage2.seams" --diagnose-surfaces
```

Expected example in the **console** for a suitable closed rounded box:

```text
SURFACE_COMPONENT 0 CLASS ROUNDED_BOX PRIMARY_PLANES 6 FILLET_BANDS 12 FILLET_REGION_COMPONENTS 12 CORNER_PATCHES 8 CORNER_REGION_COMPONENTS 8 ...
```

For more details, add `--verbose`; it will also identify the existing seam-planner route (`path=sphere-meridian` may still occur). **A successful geometry classification is not a claim that the generated seams are improved.**

## Reproduce Stage 2 regression tests

After compiling a worker with a C++17 toolchain:

```cmd
python -I tests\fixtures.py
python -I tests\run_regression.py path\to\RotateUV_AutoSeam.exe
python -I tests\test_surface_recognition.py path\to\RotateUV_AutoSeam.exe
```

`run_regression.py` requires NumPy and SciPy for its existing offline LSCM evaluator. `test_surface_recognition.py` uses Python's standard library only.

## Engineering limits

1. **This stage deliberately does not change seam routing or segmentation costs**; the legacy V3.8 `RUVSEAM 1` seam files are byte-identical in the tested cases.
2. Only high-confidence rounded-box geometry is classified. The diagnostic uses `UNCLASSIFIED` rather than guessing on spheres, cylinders, tori and more complex mechanical assemblies.
3. This is not yet a complete conic/sphere/organic classifier or a full curvature-integrating global seam optimizer. Stage 3 will use the reliable six/12/eight regional structure to construct candidate seam networks and validate island quality.
4. Test meshes are procedural welded manifolds, not a substitute for inspecting real Max-exported Editable Poly/Mesh objects.
5. Linux C++17 compilation and offline regression are not equivalent to the MSVC build or a 3ds Max 2026 plugin-integration test.
