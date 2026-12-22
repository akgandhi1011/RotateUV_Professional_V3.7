# RotateUV Professional V3.7.0 — GitHub source repository (corrected build package)

**Status:** GitHub-ready Windows x64 source package from Claude V3.7 with corrections to build packaging, regression gate and experimental distortion analyzer. The seam-generation C++ source is unchanged.

## What it does

- **One Windows EXE:** `RotateUV_AutoSeam.exe` analyzes a *triangulated* OBJ and proposes geometry-edge seam cuts.
- **One unchanged seam policy:** `PROFESSIONAL_MINIMAL_SEAMS` (structural seams, rotational forms, hard surfaces, fallback and V3.5 disk-topology repair).
- **Native 3ds Max Unfold3D:** MAXScript calls `Unfold3DSolve()` / `Unfold3DOptimize()` for the actual UV solve. The C++ EXE **does not** perform UV flattening, packing or distortion rendering.
- **Protocol unchanged:** `RUVSEAM 1` seam output with `COMPONENTS`, `FAILED_COMPONENTS`, `UNMATCHED_TRIANGLES`, `POLICY`, `SEAMS`, `SEAM` and `END` records.
- Target environment: **3ds Max 2026/2027** (native Unfold3D requires 2022.2+).

The existing Generate → Preview → Apply → Unfold workflow is preserved. Apply rebuilds seams on clean UV mapping inside 3ds Max and should be used with Undo/backups for valuable assets.

## Included improvements from V3.5 through V3.7

1. The worker rejects malformed or dangerous OBJ input (invalid indices, nonfinite vertex/UV coordinates, repeated face indices, collinear/zero-area triangles) instead of dereferencing invalid mesh data.
2. The version, GitHub Actions job and artifact name are consistently **V3.7.0**.
3. Python test utilities use portable repository-relative paths.
4. Automated regression checks test **nine procedural shapes** (seven baseline primitives, annulus and multi-part assembly); verify counts, topological disk charts, LSCM flip count, protocol, geometric-edge validity, determinism and invalid-input handling.
5. The CI workflow **tests before publishing** its Windows artifact; users may opt in to committing production assets (do not do so in a public repository).
6. The legacy Rotate UV MAXScript main tool is unchanged. The new distortion tool is a separate optional MAXScript. The MaxScript's UV logic, buttons and geometry processing remain unchanged.

The **V3.5 disk-topology repair and seam layout are deliberately preserved**. Improvements in UV stretching, texel density, packing, pinning or integration into the main Unfold UV interface are **not** claimed for V3.7.

## What V3.7 adds

- `UnfoldUV_Distortion.ms`: separate experimental distortion report, worst-face selection and viewport preview; not wired into the main Unfold UV application. See `DISTORTION.md`.
- GitHub Actions packages that script and its guide; tests the worker's protocol, 9 regression meshes, invalid OBJ rejection, and distortion math *before* uploading an artifact.
- Corrected V3.7 regression version check. The worker's V3.7 seam logic is unchanged by this packaging fix.
- UV collapse in offline distortion math is treated as very high distortion, not silently skipped; negative orientation is labelled as reversed, not necessarily overlap.

**Important:** The new distortion MAXScript still requires testing inside 3ds Max 2026/2027; its experimental viewport preview is not a prerequisite for using the C++ worker. Keep your old working EXE as backup.

## Build V3.7 Windows EXE using GitHub Actions

1. Create an empty GitHub repository, or use a **new branch** in your current repo to keep V3.5 available.
2. Extract this ZIP, then upload its **contents** to the repository root. The `.github/workflows/build-windows.yml` file must retain its directory path.
3. Commit the changes.
4. Open **Actions → Build RotateUV Professional V3.7 → Run workflow** (workflow dispatch).
5. After a **successful** run, download the artifact **`RotateUV-Professional-V3.7-Windows`**.
6. Extract it to obtain `RotateUV_AutoSeam.exe`, `.ms`, `.mcr` and `UnfoldUV_Distortion.ms`.

The GitHub Actions workflow uses **MSVC x64**, not MinGW. The repo does not contain a prebuilt EXE; your existing working EXE is not modified. The GitHub artifact includes `UnfoldUV_Distortion.ms` separately.

## Install in 3ds Max

Keep together:

- `RotateUV_AutoSeam.exe`
- `Rotate_UV_PRO_NATIVE_UNFOLD_V2.ms`
- `Rotate_UV_PRO_NATIVE_UNFOLD_V2.mcr`

The script also searches `<userScripts>\RotateUVAtlas\` and `<scripts>\RotateUVAtlas\` for the worker EXE. Put the `.mcr` in the user macros folder and the `.ms` somewhere on the script path, or run the `.ms` from **Scripting → Run Script** once. In **Customize User Interface**, the existing macro category remains `TEST` to avoid breaking previous toolbar configuration.

**Do not replace the V3.5 worker in production until the GitHub-generated V3.7 EXE has been exercised in 3ds Max** on representative production models. This environment cannot run 3ds Max.

## Command line and protocol

```
RotateUV_AutoSeam.exe --version
RotateUV_AutoSeam.exe "path/to/triangulated mesh.obj" "path/to/cuts.seams"
RotateUV_AutoSeam.exe "input.obj" "output.seams" --verbose
```

The EXE reads OBJ *triangles only*, and writes seam edges using 1-based OBJ vertex indices. For malformed geometry it prints a clear error and exits with a nonzero status; it will not write a seam file.

## Local testing (optional; Windows or Linux)

Use Python 3.12+, `numpy` and `scipy` for the **offline test tools only**:

```
python -m pip install numpy scipy
python -I tests/fixtures.py
python -I tests/run_regression.py "path/to/RotateUV_AutoSeam.exe"
python -I tests/run_regression.py "path/to/RotateUV_AutoSeam.exe" --asset "path/to/private_tri.obj"
python -I tests/sweep.py "path/to/v35_worker" "path/to/v36_worker"
python -I tests/diagnose.py "path/to/mesh.obj" "path/to/seams.seams"
```

The custom OBJ path is **not stored or uploaded**. Do not commit production/customer models to a public repository. The synthetic fixtures are generated locally in `tests/fx/`, which is gitignored.

## Limitations and next development priorities

- The Python `evaluate.py` uses an **LSCM proxy**, not native Max Unfold3D. Its stretch numbers are **not the final 3ds Max UV quality**. A zero non-disk count means all charts satisfy the chosen disk-topology criterion on manifold meshes; it does not guarantee zero overlap, low distortion or ideal seams.
- Disk topology is a conservative prerequisite for this workflow, **not a universal rule**: UV islands with holes can be valid in other workflows.
- The current planner still has high LSCM stretch on the supplied production asset, and V3.7 does **not** fix it. See `VALIDATION.md` for measurements.
- Next engine work should use measured before/after comparisons for curvature-aware cut placement and stretch reduction, without sacrificing the seven stable primitives or changing the seam protocol.

See `CHANGES.md`, `VALIDATION.md`, `tests/README.md`, and historical `MAYA_PARITY.md` for context. Historical comparison documents contain hypotheses and should not be mistaken for features implemented in V3.7.
