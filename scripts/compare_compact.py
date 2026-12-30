"""Table and plot for the compact (student licence) study; updates README.md."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
MODELS, VELS = ("mat003", "mat018", "mat024", "mat098"), (250, 500, 750, 1000)


def depth(solver, m, v):
    d = np.genfromtxt(ROOT / "results" / f"{solver}_{m}_v{v}_n12.csv", delimiter=",", names=True)
    return d["disp"].max() / 10.0


rows = ["| Model | V0 [m/s] | LS-DYNA Lk/d | Abaqus Lk/d | Abaqus vs LS-DYNA |",
        "|---|---|---|---|---|"]
fig, axes = plt.subplots(1, 4, figsize=(13, 3.6), sharey=True)
for ax, m in zip(axes, MODELS):
    ls = [depth("lsdyna", m, v) for v in VELS]
    ab = [depth("abaqus", m, v) for v in VELS]
    rows += [f"| {m} | {v} | {a:.3f} | {b:.3f} | {100*(b-a)/a:+.0f} % |" for v, a, b in zip(VELS, ls, ab)]
    ax.plot(VELS, ls, "o-", label="LS-DYNA")
    ax.plot(VELS, ab, "s--", label="Abaqus/Explicit")
    ax.set(title=m, xlabel="V0 [m/s]")
    ax.grid(alpha=0.3)
axes[0].set_ylabel("max. sphere tip travel / diameter")
axes[0].legend()
fig.tight_layout()
fig.savefig(ROOT / "docs" / "depth_vs_velocity.png", dpi=140)

section = """## Results: compact study (student licences)

30 mm target cube, 2.5 mm elements, 781 nodes, quarter symmetry. All 16 cases ran in both solvers.

![depth](docs/depth_vs_velocity.png)

""" + "\n".join(rows) + """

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
"""
readme = ROOT / "README.md"
text = readme.read_text(encoding="utf-8")
mark = "## Results: compact study"
if mark in text:
    text = text[:text.index(mark)].rstrip() + "\n"
a, b = text.find("> **Status:**"), text.find("![mesh]")
if 0 <= a < b:
    text = text[:a] + ("> **Status:** a coarse, small-target version has been run in both solvers "
                       "(see Results at the end).\n> The full paper-size model has not been run.\n\n") + text[b:]
start, end = "<!-- RESULTS:START -->", "<!-- RESULTS:END -->"
if start in text:
    head, rest = text.split(start)
    text = head + "Full-size model: not run. See the compact study below." + rest.split(end)[1]
readme.write_text(text.rstrip() + "\n\n" + section, encoding="utf-8")
print("\n".join(rows))
