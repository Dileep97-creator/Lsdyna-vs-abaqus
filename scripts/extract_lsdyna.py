"""Read ASCII rcforc, nodout, glstat from a run folder and write history.csv.
Usage: python extract_lsdyna.py <run_folder> <out.csv>
"""
import re
import sys
from pathlib import Path
import numpy as np

NUM = r"([-+]?\d*\.\d+(?:[Ee][-+]?\d+)?)"


def read_rcforc(path):
    """z contact force magnitude, taken from the first interface side listed."""
    pat = re.compile(rf"^\s*(\S+)\s+(\d+)\s+time\s+{NUM}\s+x\s+{NUM}\s+y\s+{NUM}\s+z\s+{NUM}")
    side, t, f = None, [], []
    for line in Path(path).read_text().splitlines():
        m = pat.match(line)
        if not m:
            continue
        key = (m[1], m[2])
        side = side or key
        if key == side:
            t.append(float(m[3]))
            f.append(abs(float(m[6])))
    if not t:
        raise ValueError(f"no contact data found in {path}")
    return np.array(t), np.array(f)


def read_nodout(path):
    """z-displacement of the first history node. Fixed width: I10 + 12-char fields."""
    t, u, time, in_block = [], [], None, False
    for line in Path(path).read_text().splitlines():
        m = re.search(rf"at time\s+{NUM}", line)
        if m:
            time = float(m[1])
        elif line.lstrip().startswith("nodal point"):
            in_block = "x-disp" in line
        elif in_block and line[:10].strip().isdigit():
            t.append(time)
            u.append(float(line[34:46]))      # 3rd field = z-disp
            in_block = False
    if not t:
        raise ValueError(f"no displacement data found in {path}")
    return np.array(t), np.array(u)


def read_glstat(path):
    keys = {"time": "t", "kinetic energy": "ke", "internal energy": "ie",
            "hourglass energy": "hg"}
    data = {v: [] for v in keys.values()}
    for line in Path(path).read_text().splitlines():
        m = re.match(rf"^\s*([a-z ]+?)\.{{2,}}\s*{NUM}\s*$", line)
        if m and m[1].strip() in keys:
            data[keys[m[1].strip()]].append(float(m[2]))
    return {k: np.array(v) for k, v in data.items()}


def main(run, out):
    run = Path(run)
    t, f = read_rcforc(run / "rcforc")
    tu, u = read_nodout(run / "nodout")
    g = read_glstat(run / "glstat")
    cols = [t, -np.interp(t, tu, u), f]
    cols += [np.interp(t, g["t"], g[k]) for k in ("ke", "ie", "hg")]
    np.savetxt(out, np.column_stack(cols), delimiter=",", comments="",
               header="time,disp,force,ke,ie,hg")
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
