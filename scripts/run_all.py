"""Generate, run, extract and compare the paper's cases. Finished cases are skipped.

    python scripts/run_all.py --cells 50 --velocity 1000 --lsdyna ls-dyna --abaqus abaqus
    python scripts/run_all.py --dry-run          # list all cases
Give only --lsdyna or only --abaqus to run one solver.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path
import config as c
import generate_decks as g
import materials as mat

ROOT = g.ROOT
SCRIPTS = ROOT / "scripts"


def run(cmd, cwd):
    exe = shutil.which(cmd[0]) or cmd[0]          # resolves abaqus.bat on Windows
    r = subprocess.run([exe] + cmd[1:], cwd=cwd, capture_output=True, text=True,
                       errors="replace")
    (cwd / "console.log").write_text(r.stdout + r.stderr, errors="replace")
    return r


def solve(solver, exe, name, ncpu):
    d = ROOT / "runs" / solver / name
    out = ROOT / "results" / f"{solver}_{name}.csv"
    if solver == "lsdyna":
        r = run([exe, "i=model.k", f"ncpu={ncpu}"], d)
        if "N o r m a l" not in r.stdout + r.stderr:
            return False
        cmd = [sys.executable, str(SCRIPTS / "extract_lsdyna.py"), str(d), str(out)]
    else:
        run([exe, "job=model", "double=both", f"cpus={ncpu}", "interactive",
             "ask_delete=OFF"], d)
        sta = d / "model.sta"
        if not sta.exists() or "COMPLETED SUCCESSFULLY" not in sta.read_text(errors="replace"):
            return False
        cmd = [exe, "python", str(SCRIPTS / "extract_abaqus.py"), "model.odb", str(out)]
    run(cmd, d)
    return out.exists()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--lsdyna", help="LS-DYNA executable")
    p.add_argument("--abaqus", help="Abaqus command")
    p.add_argument("--cells", type=int, choices=c.CELLS)
    p.add_argument("--velocity", type=int, choices=c.VELOCITIES)
    p.add_argument("--ncpu", type=int, default=4)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    cases = [(n, v) for n, v in c.MATRIX
             if a.cells in (None, n) and a.velocity in (None, v)]
    if a.dry_run:
        for n, v in cases:
            for model in mat.MODELS:
                print(g.case_name(model, v, n))
        print(len(cases) * len(mat.MODELS), "cases per solver")
        return
    solvers = [(s, e) for s, e in (("lsdyna", a.lsdyna), ("abaqus", a.abaqus)) if e]
    if not solvers:
        p.error("give --lsdyna and/or --abaqus")
    failed = []
    for n, v in cases:
        data = g.model_data(n)
        for model in mat.MODELS:
            name = g.case_name(model, v, n)
            g.write_case(data, model, v, n)
            for solver, exe in solvers:
                if (ROOT / "results" / f"{solver}_{name}.csv").exists():
                    continue
                print("running", solver, name, flush=True)
                if not solve(solver, exe, name, a.ncpu):
                    failed.append(f"{solver} {name}")
                    print("  FAILED: see runs/" + solver + "/" + name + "/console.log")
        run([sys.executable, str(SCRIPTS / "report.py")], ROOT / "results")
    print("done;", len(failed), "failed", failed)


if __name__ == "__main__":
    main()
