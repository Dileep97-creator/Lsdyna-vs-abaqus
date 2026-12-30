"""Small models for student licences: 30 mm target cube, 2.5 mm elements (< 1000 nodes).

Both solvers get the same mesh. Output goes to runs_compact/.
NOTE: the paper uses a 100 mm cube; boundary effects are much stronger here.
"""
from pathlib import Path
import numpy as np
import config as c
c.BLOCK, c.FINE_H = 30.0, 2.5
import generate_decks as g
import materials as mat
import mesh

OUT = g.ROOT / "runs_compact"
_sphere = mesh.sphere


def sphere_with_true_volume(_h):
    """Coarse sphere, scaled about its centre so its mass matches a real sphere."""
    p, e = _sphere(1.0)
    tets = [(0, 1, 3, 4), (1, 2, 3, 6), (1, 3, 4, 6), (3, 4, 6, 7), (1, 4, 5, 6)]
    vol = sum(abs(np.linalg.det(p[el][list(t[1:])] - p[el][t[0]])) / 6 for el in e for t in tets)
    scale = (np.pi * c.D**3 / 24 / vol) ** (1 / 3)
    centre = np.array([0.0, 0.0, c.D / 2 + c.GAP])
    p = (p - centre) * scale + centre
    p[:, 2] += c.GAP - p[:, 2].min()          # keep the initial gap
    return p, e


def lsdyna_fixed(m, model, vel):
    """Sphere gets its own material without erosion; stiffness hourglass control."""
    fail, c.FAIL_STRAIN = c.FAIL_STRAIN, 0.0
    ball = g.k_material(model)
    c.FAIL_STRAIN = fail
    if "*DEFINE_CURVE" in ball:
        ball = ball[:ball.index("*DEFINE_CURVE")]
    ball[1] = g.card(2) + ball[1][10:]
    lines = _lsdyna(m, model, vel).split("\n")
    lines[lines.index("*HOURGLASS") + 1] = g.card(1, 6, 0.1)
    i = lines.index("sphere quarter") + 1
    lines[i] = g.card(2, 1, 2, 0, 1)
    i = lines.index("*NODE")
    lines[i:i] = ball
    # segment-based contact (SOFT=2): the default penalty contact let the sphere pass through
    i = lines.index("*CONTACT_ERODING_SURFACE_TO_SURFACE") + 5
    lines.insert(i, g.card(2, 0.1, 0, 1.025, 3, 5))
    return "\n".join(lines)


def abaqus_fixed(m, model, vel):
    lines = _abaqus(m, model, vel).split("\n")
    a = lines.index("*Material, name=STEEL")
    b = lines.index("*Damage Initiation, criterion=DUCTILE")
    ball = ["*Material, name=BALL"] + lines[a + 1:b]
    lines[a:a] = ball
    i = lines.index("*Solid Section, elset=E_SPHERE, material=STEEL")
    lines[i] = "*Solid Section, elset=E_SPHERE, material=BALL"
    return "\n".join(lines)


_lsdyna, _abaqus = g.lsdyna, g.abaqus
mesh.sphere = sphere_with_true_volume
ABQ = r'call "C:\SIMULIA\Commands\abq2025le.bat"'
DYNA = (r'"C:\Program Files\LS-DYNA Suite R16.1 Student\lsdyna'
        r'\ls-dyna_smp_d_R16.1_180-gd50332dbe5_winx64_ifort190_sse2_studentversion.exe"')


def bat(path, lines):
    path.write_bytes(("\r\n".join(["@echo off"] + lines + ["pause"]) + "\r\n").encode())


def main():
    cells = round(c.BLOCK / c.FINE_H)
    m = g.model_data(cells)
    nodes = len(m["tn"]) + len(m["sn"])
    assert nodes <= 1000, nodes
    names = []
    for vel in c.VELOCITIES:
        for model in mat.MODELS:
            name = g.case_name(model, vel, cells)
            names.append(name)
            for solver, ext, fn in (("lsdyna", "k", lsdyna_fixed), ("abaqus", "inp", abaqus_fixed)):
                d = OUT / solver / name
                d.mkdir(parents=True, exist_ok=True)
                (d / f"model.{ext}").write_text(fn(m, model, vel))
    first = f"mat024_v1000_n{cells}"
    dyna = [f"{DYNA} i=model.k ncpu=2 memory=100m"]
    abq = [f"{ABQ} job=model double=both interactive ask_delete=OFF",
           f'{ABQ} python "%~dp0..\\..\\..\\scripts\\extract_abaqus.py" model.odb '
           f'"%~dp0..\\..\\..\\results\\abaqus_%NAME%.csv"']
    for solver, cmds in (("lsdyna", dyna), ("abaqus", abq)):
        for label, todo in (("run_first", [first]), ("run_all", names)):
            lines = []
            for n in todo:
                lines += [f"set NAME={n}", f'cd /d "%~dp0{n}"'] + cmds
            # each command sits in the case folder, so script paths go via %CD%
            text = [x.replace("%~dp0..\\..\\..", "%CD%\\..\\..\\..") for x in lines]
            bat(OUT / solver / f"{label}_{solver}.bat", text)
    print(len(names), "cases per solver;", nodes, "nodes,", len(m["te"]) + len(m["se"]), "elements")


if __name__ == "__main__":
    main()
