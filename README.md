# Steel sphere impact: LS-DYNA vs Abaqus/Explicit

How much do the predicted penetration depths depend on the **material model**, the **mesh**
and the **solver**? A 10 mm steel sphere hits a 100 mm steel cube at 250 to 1000 m/s, based on
[Bakulina & Buzyurkin (2019)](https://www.epj-conferences.org/articles/epjconf/pdf/2019/26/epjconf_epps2018_01007.pdf),
which compared four LS-DYNA material models. This project adds the same study in Abaqus/Explicit.

> **Status:** a coarse, small-target version has been run in both solvers (see Results at the end).
> The full paper-size model has not been run.

![mesh](docs/mesh.png)

## What this shows

- Parametric generation of matched LS-DYNA and Abaqus decks from one Python config
- Butterfly (O-grid) hex meshing of a sphere, uniform target mesh, quarter symmetry
- Translating material and erosion definitions between solvers
- Automated post-processing and unit-tested model checks

## Model

| Item | Value | Source |
|---|---|---|
| Sphere / target | 10 mm / 100 mm cube, steel, 7850 kg/m³ | paper |
| Velocities | 250, 500, 750, 1000 m/s | paper |
| Target mesh | uniform, 50 / 100 / 200 cells per edge | paper |
| Sphere mesh | butterfly hex, 0.5 mm (0.25 mm at 200 cells) | adapted |
| Johnson-Cook A, B, n, C | 333, 737 MPa, 0.15, 0.008 | J. Eng. Sci. 5(2), 2018 |
| Failure plastic strain | 0.8 | **assumption** |
| Sphere | deformable, same steel and model as target (`--rigid-sphere` for rigid) | **assumption** |
| Friction | 0 | **assumption** |
| Base | fixed | **assumption** |

| Material | LS-DYNA | Abaqus |
|---|---|---|
| Bilinear | MAT_003 | tabulated `*Plastic` |
| Power law | MAT_018 | tabulated `*Plastic` |
| Piecewise linear | MAT_024 | tabulated `*Plastic` |
| Simplified Johnson-Cook | MAT_098 | Johnson-Cook hardening and rate term |
| Erosion | eroding contact, failure strain | ductile damage, element deletion |

![materials](docs/materials.png)

## Run

```bash
pip install -r requirements.txt
python -m unittest discover -s tests
python scripts/run_all.py --dry-run       # 36 cases per solver, as in the paper's Table 2

# start small: one mesh, one velocity, all four materials, both solvers
python scripts/run_all.py --cells 50 --velocity 1000 --lsdyna ls-dyna --abaqus abaqus
```

Replace `ls-dyna` with your executable. Drop `--cells` and `--velocity` to run everything.
The 200 mesh has about 2 million elements in the quarter model, so it needs a full licence.
`examples/` holds one deck pair; `run_all.py` writes the rest to `runs/`.

`Lk` is taken as the largest travel of the sphere's leading node. With a deforming or
eroding sphere, check it against the crater depth in d3plot / ODB.

## Results

Full-size model: not run. See the compact study below.

Published values at 1000 m/s are in `reference/paper_values.csv`.

## Notes on the reference paper

- At 1000 m/s, H1 in Table 2 matches rho0*V0^2/H1 in Table 1 for the 200 mesh, but not for
  the 50 and 100 meshes (e.g. MAT_003, mesh 100: 7850/241.49 = 32.5, Table 1 gives 28).
- Depth is not clearly mesh-converged: from mesh 100 to 200, MAT_003 changes by 15 % and
  MAT_018 by 11 %, while MAT_024 changes by about 1 %.
- Mesh 200 is reported only at 1000 m/s.
- Figs. 2 and 3 show deleted elements away from the crater (MAT_098 at mesh 50, all models
  at mesh 100). Check whether your runs show the same.

## Limits of the comparison

- This is **not an exact replication**: the paper does not list its material constants,
  failure criterion or boundary conditions. Agreement or disagreement with it is indicative.
- The paper's dynamic hardness H1 is not reproduced because its formula could not be recovered.
- Thermal softening is left out; it matters at these velocities.
- No experimental validation of this model.

## Results: compact study (student licences)

30 mm target cube, 2.5 mm elements, 781 nodes, quarter symmetry. All 16 cases ran in both solvers.

![depth](docs/depth_vs_velocity.png)

| Model | V0 [m/s] | LS-DYNA Lk/d | Abaqus Lk/d | Abaqus vs LS-DYNA |
|---|---|---|---|---|
| mat003 | 250 | 0.071 | 0.089 | +26 % |
| mat003 | 500 | 0.193 | 0.215 | +12 % |
| mat003 | 750 | 0.322 | 0.356 | +11 % |
| mat003 | 1000 | 0.498 | 0.563 | +13 % |
| mat018 | 250 | 0.043 | 0.063 | +48 % |
| mat018 | 500 | 0.138 | 0.180 | +30 % |
| mat018 | 750 | 0.283 | 0.404 | +43 % |
| mat018 | 1000 | 0.530 | 0.714 | +35 % |
| mat024 | 250 | 0.046 | 0.065 | +42 % |
| mat024 | 500 | 0.128 | 0.187 | +46 % |
| mat024 | 750 | 0.289 | 0.401 | +39 % |
| mat024 | 1000 | 0.531 | 0.703 | +33 % |
| mat098 | 250 | 0.043 | 0.062 | +45 % |
| mat098 | 500 | 0.123 | 0.170 | +38 % |
| mat098 | 750 | 0.272 | 0.373 | +37 % |
| mat098 | 1000 | 0.485 | 0.644 | +33 % |

`Lk` is the largest travel of the sphere's leading node, so it includes elastic rebound and
sphere flattening; it is not the permanent crater depth.

**Observations**
- Abaqus gives the larger travel in all 16 cases (about 11 to 47 %). The cause is not yet isolated.
- MAT_018 and MAT_024 equivalents nearly coincide, as their hardening curves are close.
- At 1000 m/s the rate-dependent MAT_098 gives less depth than MAT_024.

**Debugging notes**
- A sphere with element erosion lost its tip node, which made the depth meaningless.
  The sphere now has no failure criterion.
- Default LS-DYNA eroding contact let the sphere pass into the target; `SOFT=2` fixed it.

**Limits**
- Coarse mesh, no convergence study; hourglass / artificial energy is 4 to 10 % of internal energy.
- Small target, so boundaries affect the result. Not comparable with the paper's values.
- Contact force is excluded: the Abaqus output is inconsistent with the momentum change.
- The solvers still differ in contact algorithm, hourglass control and erosion rule.

**Reproduce:** `python scripts/compact.py`, run the `.bat` files in `runs_compact/`,
extract each LS-DYNA case with `scripts/extract_lsdyna.py`, then `python scripts/compare_compact.py`.
