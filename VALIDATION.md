# Stage 3.2 experimental A/B validation — NOT production approved

Local GCC C++17 build of baseline and candidate completed. Existing 10 primitive and 80 segment Stage 3 tests passed unchanged on the baseline. 80 candidate segment/pose/triangulation tests passed (4 disk charts, no dangling cuts, deterministic output). Local-only offline tests on six user OBJ exports passed (no flips/non-disk charts). **Important quality trade-off:** candidate reduces total physical seam length ~23% while increasing offline LSCM max stretch. Native Autodesk Unfold3D and MAXScript seam preview have NOT been tested. See STAGE32_README.md.

# Stage 3 validation — 3.8.2-stage3 (2026-12-23)

**Platform actually tested:** Linux, GCC 14.2, Python NumPy 2.3.5 / SciPy 1.17.0. **Not tested:** Windows MSVC build (workflow provided, must be run on GitHub), native MaxScript launch, actual Autodesk 3ds Max Unfold3D UV output.

## Measured segment-count regression

Seven independently generated closed triangle meshes of the same 10-unit rounded box (one through 32 chords per quarter-fillet), with radius 1.2. Each has six planar faces, twelve coherent edge transitions and eight corner patches.

| Fillet N | Stage 2 seams | Stage 2 charts | Stage 3 seams | Stage 3 charts | Stage 3 max LSCM stretch | Stage 3 flipped triangles |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 26 | 4 | 20 | 6 | 1.2916 | 0 |
| 2 | 50 | 4 | 28 | 6 | 1.0694 | 0 |
| 3 | 24 | 2 | 36 | 6 | 1.1601 | 0 |
| 5 | 12 | 1 | 52 | 6 | 1.1480 | 0 |
| 8 | 18 | 1 | 76 | 6 | 1.1579 | 0 |
| 16 | 34 | 1 | 140 | 6 | 1.2008 | 0 |
| 32 | 66 | 1 | 268 | 6 | 1.2671 | 0 |

**Results:** 56/56 Stage 3 generated fixtures passed topology, continuous seam-network, pose/transform invariance and spatial consistency checks; all tested six-island charts had Euler chi=1 with one boundary component; zero flipped triangles in the offline two-pin LSCM proxy. On the Stage 2 N=32 source mesh, its old one-island meridian produced max LSCM stretch approximately 181,873 and 1,022 flipped triangles; the Stage 3 layout gave approximately 1.267 and zero flips.

Geometric comparison uses 95th-percentile bidirectional nearest distance between physical cut-curve samples, normalized by the box's 10-unit width. Relative to N=32, N=2..16 are within 3.85%; N=1 is 9.19% because there is no interior edge at the mid-fillet location. The **normalized total seam length** varies by <10% from N=1 to N=32, despite the increasing count of tessellated mesh edges.

Invariance: seam edge IDs match exactly for a particular model after rotation+translation, uniform scale (0.1 and 10), mirrored coordinates with corrected winding, alternate triangulation and shuffled triangle order. A rectangular 12 x 8 x 6 rounded box also passed the six-chart disk and zero-flip tests for the selected fillet counts.

**Original behavior protected:** 10/10 original procedural regressions including the planar chamfered box, 35/35 Stage 2 recognition checks, 10 malformed-OBJ rejections + negative-index acceptance, the V3.8 conical-cap improvement and the UV distortion math tests passed unchanged. `--no-rounded-box-seams` reproduced byte-identical Stage 2 cut outputs for N=1,2,3,5,8,16,32 on the tested models. The worker input/output protocol is unchanged.

**Strict interpretation:** UV distortion here is calculated from a two-pin least-squares conformal mapping performed by Python, not the 3ds Max Unfold3D solver. Actual native stretching, island packing, overlap and artist-facing visual quality remain unverified. Also not yet verified on meshes with arbitrary holes, internal mechanical details, high-resolution fillets of other topologies, non-manifold components or proprietary models. Stage 3 does not claim universal seam optimization.

---

# V3.8 validation results (offline — NOT 3ds Max)

The local GCC x64 build passed all ten geometric fixtures and invalid-input
regressions. The nine pre-existing fixtures produce byte-identical `SEAM`
outputs between V3.8 and V3.7. The tenth, `conical_cap`, passes a numerical
A/B test of measured offline two-pin LSCM stretch.

| Test | With curvature relief disabled (V3.7 equivalent) | With V3.8 relief |
|---|---:|---:|
| Synthetic conical cap seam edges | 0 | 2 |
| Cone charts / non-disk charts | 1 / 0 | 1 / 0 |
| Cone max LSCM stretch | 2.0998 | 1.0000 |
| Earlier sample seam edges | 532 | 572 |
| Earlier sample charts / non-disk | 41 / 0 | 41 / 0 |
| Earlier sample max LSCM stretch | 120.0561 | 13.2864 |
| Earlier sample mean LSCM stretch | 1.2854 | 1.1899 |
| Earlier sample LSCM flips | 66 | 4 |

The comparison sample is not in this ZIP. Its original OBJ used quads/ngons;
we triangulated it by fan for the benchmark only. The production `.max`
scene's final native Unfold3D result is **not verified**. The reference
result's own measured UVs are a separate target and not used by the planner.

## Re-run on your triangulated private model

```text
python -I tests/fixtures.py
python -I tests/run_regression.py RotateUV_AutoSeam.exe --asset private_tri.obj
python -I tests/compare_curvature.py RotateUV_AutoSeam.exe private_tri.obj
```

Only the `tests/assets` fixtures that you deliberately commit are available in
public CI. An empty directory generates a warning, not fake coverage.

---

## Earlier V3.7 historical validation

# Validation report — RotateUV Professional V3.6.0

This report documents checks executable in a Linux evaluation container using **GCC 14.2**, `numpy 2.3.5`, and `scipy 1.17.0`. It is **not** a claim that the binary has already compiled under Microsoft Visual C++ or passed interactive 3ds Max testing. The GitHub Actions workflow will do the MSVC build and its own offline regression checks.

## Confirmed unchanged V3.5 seam plans

Comparison using the supplied V3.5 repository and the V3.6 source, both compiled locally:

| Model | V3.5 seams | V3.6 seams | Identical `.seams` output |
|---|---:|---:|---|
| Cube | 10 | 10 | Yes |
| Cylinder | 49 | 49 | Yes |
| Hollow tube | 100 | 100 | Yes |
| Torus | 36 | 36 | Yes |
| Sphere | 12 | 12 | Yes |
| Lathe | 104 | 104 | Yes |
| Chamfer box | 7 | 7 | Yes |
| Supplied current-result production geometry (triangulated) | 532 | 532 | Yes |
| Supplied desired-result production geometry (triangulated) | 531 | 531 | Yes |

The V3.6 changes here are versioning, OBJ preflight validation, documentation and CI/test reliability. The planner's heuristics and V3.5 repair algorithm are unchanged.

## Offline quality checks on the V3.6 build

| Fixture | Seams | Charts | Non-disk | LSCM flips | Maximum LSCM stretch |
|---|---:|---:|---:|---:|---:|
| Cube | 10 | 4 | 0 | 0 | 1.0000 |
| Cylinder | 49 | 3 | 0 | 0 | 1.0000 |
| Hollow tube | 100 | 4 | 0 | 0 | 1.0000 |
| Torus | 36 | 1 | 0 | 0 | 2.6585 |
| Sphere | 12 | 1 | 0 | 0 | 6.4153 |
| Lathe | 104 | 6 | 0 | 0 | 1.0000 |
| Chamfer box | 7 | 1 | 0 | 0 | 1.0000 |
| Synthetic annulus | 1 | 1 | 0 | 0 | 1.0000 |
| Synthetic compound asset | 96 | 9 | 0 | 0 | 2.6585 |
| Current-result private production geometry | 532 | 41 | 0 | 66 | **120.0561** |

10 malformed OBJ cases were rejected without output, and valid relative-negative vertex indices were accepted. The regression test verifies the worker's deterministic file output and validates all seam records against actual triangulated geometry edges.

### Interpretation

The **private production asset remains badly distorted in the LSCM offline proxy**; no claim is made of higher UV quality than V3.5. It also has 66 LSCM orientation flips, while the procedural fixtures have none. Max Unfold3D performance must be measured separately using actual UV output. This conservative release is a safe reproducible baseline for the next distortion-aware development phase.


## Stage 2 diagnostics (3.8.1-stage2; local Linux tests)

- C++17 build succeeded; legacy `tests/run_regression.py`: 10/10 primitive cases, 10 invalid OBJ cases.
- New `tests/test_surface_recognition.py`: 35/35 rounded-box cases (7 exact segment counts x 5 variants); correct six planar regions, 12 connected fillet bands and eight connected spherical corner patches; 1 canonical planar bevel box and 4 negative controls.
- Same `RUVSEAM 1` seam output as V3.8 on the 35 tested meshes, verified byte-for-byte using optional `--baseline-worker` test.
- Curvature benchmark and distortion unit tests passed unchanged.
- Stage 2 intentionally **does not yet repair the sphere-meridian misrouting**. It supplies stable geometric labels for Stage 3.
- GitHub MSVC and actual Max application tests not run here.


### Stage 3.1 validation scope
- Added exact quarter-fillet counts 4, 6 and 10 to the procedural geometry gates (10 counts total).
- Preserved primitive/negative-control regression requirements.
- Added a topology-to-UV-edge contract check against synthetic fixtures; real user OBJ cases may be tested privately with `--obj-zip` and are NOT included in distribution.
- MAXScript test code requires real 3ds Max runtime verification; no claims about Unfold3D or native UV edge selection until that is done.
