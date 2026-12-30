"""Build results table and plots from results/<solver>_<model>_v<vel>_h<h>.csv.
CSV values are for the quarter model; forces and energies are multiplied by 4 here.
"""
import re
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import config as c

ROOT = Path(__file__).resolve().parents[1]
START, END = "<!-- RESULTS:START -->", "<!-- RESULTS:END -->"


def paper_values():
    lines = (ROOT / "reference" / "paper_values.csv").read_text().splitlines()
    rows = [x.split(",") for x in lines if x.startswith("mat")]
    return {(m, int(n)): float(v) for m, n, v in rows}


def main():
    runs = {}
    for f in sorted((ROOT / "results").glob("*.csv")):
        m = re.match(r"(lsdyna|abaqus)_(mat\d+)_v(\d+)_n(\d+)$", f.stem)
        if m:
            solver, model, vel, cells = m.groups()
            data = np.genfromtxt(f, delimiter=",", names=True)
            runs.setdefault((int(vel), int(cells), model), {})[solver] = data
    if not runs:
        print("no result files yet")
        return
    paper = paper_values()
    table = ["| V0 [m/s] | Cells | Model | LS-DYNA Lk/d0 | Abaqus Lk/d0 | Diff [%] | Paper Lk/d0 |",
             "|---|---|---|---|---|---|---|"]
    for (vel, cells, model), r in sorted(runs.items()):
        depth = {s: (np.max(d["disp"]) - c.GAP) / c.D for s, d in r.items()}
        ls, ab = depth.get("lsdyna"), depth.get("abaqus")
        diff = f"{100 * (ab - ls) / ls:+.1f}" if ls and ab else "-"
        ref = paper.get((model, cells)) if vel == 1000 else None
        fmt = lambda v: f"{v:.3f}" if v is not None else "-"
        table.append(f"| {vel} | {cells} | {model} | {fmt(ls)} | {fmt(ab)} | {diff} | {fmt(ref)} |")
        fig, axes = plt.subplots(1, 2, figsize=(11, 4))
        for solver, d in r.items():
            t = d["time"] * 1e6
            axes[0].plot(t, (d["disp"] - c.GAP) / c.D, label=solver)
            axes[1].plot(t, 4 * d["force"] / 1e3, label=solver)     # quarter model
        axes[0].set(xlabel="time [µs]", ylabel="Lk/d0")
        axes[1].set(xlabel="time [µs]", ylabel="contact force [kN]")
        for ax in axes:
            ax.legend()
            ax.grid(alpha=0.3)
        name = f"{model}_v{vel}_n{cells}"
        fig.suptitle(name)
        fig.tight_layout()
        fig.savefig(ROOT / "docs" / f"{name}.png", dpi=130)
        plt.close(fig)
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    head, rest = text.split(START)
    readme.write_text(head + START + "\n" + "\n".join(table) + "\n" + END + rest.split(END)[1],
                      encoding="utf-8")
    print(f"{len(runs)} cases added to README")

if __name__ == "__main__":
    main()
