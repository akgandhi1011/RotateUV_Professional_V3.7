# RotateUV AutoSeam Stage 3.1 — controlled correction

## Findings

1. Actual OBJ models from `10.zip` were fed to the unmodified Stage 3 worker after fan-triangulation. It generated six connected charts for each, and **all** seam pairs corresponded to an actual edge in the original polygon loops. This does **not** establish that `snapshotAsMesh` has identical numbering to Unwrap UVW.
2. The actual `3.obj` and `6.obj` contain the same ordered vertex and polygon data, so their worker seam layouts must be identical.
3. A further procedural test at **four** true fillet intervals reproduced a C++ fault: `CORNER_REGION_COMPONENTS` became 32 despite there being only eight spatial corners. This forced Stage 3's fallback (`sphere-meridian`). The new feature recognizer treats the disconnected *normal-label mask* as diagnostic and relies on its 12 coherent fillet bands, eight signed corner sectors, six primary planar cores, **and the transactional six-disk topology gate in the planner**. It does not change curvature thresholds.
4. The Unfold UV MAXScript sampled UV edge endpoints through repeated edge-to-vertex selection conversions without explicitly clearing vertex selection or restoring the correct subobject mode before every sample. This can lead to incomplete edge mapping. The Stage 3.1 test script isolates and resets selection state each iteration, reports geometric-vs-UV coverage and refuses to apply an incomplete seam network.

## Files to update in GitHub

Replace: `src/autoseam_worker.cpp`, `src/surface_recognition.h`, `Rotate_UV_PRO_NATIVE_UNFOLD_V2.ms`, `.github/workflows/build-windows.yml`, `tests/run_regression.py`, `tests/test_surface_recognition.py`, `tests/test_stage3_seams.py`.

Add: `tests/test_stage31_mapping_contract.py`, `STAGE31_README.md`.

Documentation: `README.md`, `CHANGES.md`, `VALIDATION.md`, `tests/README.md` updated in full package.

**Do not upload private user OBJ files** into a public repository. The local `--obj-zip` option is for private offline reproduction only.

## Build and test

This is a **C++ source change**, so rebuild `RotateUV_AutoSeam.exe` with the Stage3.1 workflow. Back up the previously working EXE. The new executable reports `RotateUV_AutoSeam 3.8.3-stage3.1`.

The full Unfold UV test MAXScript is provided **separately** and should NOT be uploaded to a public GitHub repository; it contains the user's complete editable tool source. To test without modifying the installed tool, place `Unfold_UV_Stage3_1_SINGLE_TEST.ms` beside your existing Unfold UV assets, then run via Scripting > Run Script in 3ds Max 2026. It opens its own testing UI. The old installed `.mse` remains untouched.

The standalone `Rotate_UV_PRO_NATIVE_UNFOLD_V2.ms` in GitHub is also patched, but it is **not** automatically loaded by your existing encrypted Unfold UV package.

Test Auto Seam -> Analyze -> Preview on known good 6/10 and problematic 8/16 chamfer boxes. Apply on a COPY of the scene after confirming full mapping. If an incomplete mapping warning appears, do not force or apply the partial seam network.

## Testing limitations

Local GCC tests validate the C++ worker and simulated UV polygon-edge correspondence, **not** 3ds Max's Unwrap UVW APIs. True UI binding correctness, compiled Windows MSVC behavior and actual Unfold3D UV quality remain unverified until testing in 3ds Max 2026. This is a candidate correction, not a claimed production-certified fix.
