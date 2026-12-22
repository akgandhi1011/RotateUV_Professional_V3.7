# Offline seam-quality and worker regression tests

The tested component is **C++ seam planning only**, not 3ds Max's UV solver.

```powershell
python -m pip install numpy scipy
python -I tests/fixtures.py
python -I tests/test_distortion.py
python -I tests/run_regression.py dist/RotateUV_AutoSeam.exe
python -I tests/run_regression.py dist/RotateUV_AutoSeam.exe --asset C:/local/private_tri.obj
python -I tests/sweep.py C:/local/v35_worker.exe dist/RotateUV_AutoSeam.exe
python -I tests/diagnose.py tests/fx/torus.obj tests/fx/torus.seams
```

**Fixture set**: cube, cylinder, hollow tube, torus, sphere, lathe, chamfer box (V3.5 baseline), plus synthetic annulus and compound mesh. Generated OBJ files go into the ignored `tests/fx` directory. A private OBJ is never copied into the public repository or CI.

**Quality checks:** seam count, face-connected UV chart count, disk topology (Euler χ=1 and one boundary component), LSCM inversion/flip count and scale-invariant stretch; worker protocol, seam-edge validity, no redundant open-boundary seam output, repeat-run determinism, malformed input rejection.

**Important limitations:** The LSCM evaluator uses two pins and is not native Unfold3D. It can report strong distortion or a different flip count even when Unfold3D subsequently improves the layout. The `non_disk` check is topological and assumes an ordinary manifold mesh. Treat the score as an offline regression metric, **not** a replacement for visual verification in 3ds Max. The `run_regression.py` command enforces flip=0 on the **nine procedural fixtures only**, not on optional production assets.

`tests/measure_uv.py` reads an OBJ that already has UVs for offline comparison; it does not run Max's solver. `tests/diagnose.py` and `tests/sweep.py` have no hardcoded author paths.
