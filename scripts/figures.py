"""Figures that need no solver: mesh section and material curves."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
import materials as mat
import mesh

DOCS = Path(__file__).resolve().parents[1] / "docs"

fig, ax = plt.subplots(figsize=(6, 6))
for builder, color in ((mesh.target, "0.45"), (lambda h: mesh.sphere(h / 2), "tab:blue")):
    nodes, elems = builder(1.0)          # 100 cells per edge
    segs = set()
    for e in elems:
        face = [i for i in e if abs(nodes[i, 1]) < 1e-6]
        if len(face) == 4:
            p = nodes[face][:, [0, 2]]
            ang = np.arctan2(*(p - p.mean(0)).T[::-1])
            p = p[np.argsort(ang)]
            for a, b in zip(p, np.roll(p, -1, axis=0)):
                segs.add(tuple(sorted((tuple(a.round(5)), tuple(b.round(5))))))
    ax.add_collection(LineCollection(list(segs), colors=color, linewidths=0.6))
ax.set(xlim=(0, 16), ylim=(-12, 11), aspect="equal", xlabel="x [mm]", ylabel="z [mm]",
       title="Symmetry-plane mesh at the impact zone (h = 1 mm)")
fig.tight_layout()
fig.savefig(DOCS / "mesh.png", dpi=150)

fig, ax = plt.subplots(figsize=(7, 4))
for model in mat.MODELS:
    s, e = zip(*mat.table(model))
    ax.plot(e, s, label=model + (" (+ rate term)" if model == "mat098" else ""),
            ls="--" if model == "mat098" else "-")
ax.set(xlabel="plastic strain", ylabel="true stress [MPa]", title="Quasi-static hardening input")
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(DOCS / "materials.png", dpi=150)
