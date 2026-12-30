"""Write matched LS-DYNA and Abaqus decks.

    python scripts/generate_decks.py                        # 1000 m/s, 50 cells
    python scripts/generate_decks.py --velocity 500 --cells 100
"""
import argparse
from pathlib import Path
import numpy as np
import config as c
import materials as mat
import mesh

ROOT = Path(__file__).resolve().parents[1]
S_OFF = 10_000_000                      # id offset for the sphere
REF = 99_999_999


def card(*v):
    out = ""
    for x in v:
        s = f"{x:.4g}" if isinstance(x, float) else str(x)
        if len(s) > 10:
            s = f"{x:.3e}"
        out += s.rjust(10)
    return out


def model_data(cells, rigid=False):
    h = c.BLOCK / cells
    tn, te = mesh.target(h)
    sn, se = mesh.sphere(min(h / 2, 0.5))     # at least 0.5 mm, to keep the sphere mass right
    base = np.flatnonzero(np.isclose(tn[:, 2], -c.BLOCK)) + 1
    interior = ~np.isclose(tn[:, 2], -c.BLOCK)
    symx = np.flatnonzero(np.isclose(tn[:, 0], 0) & interior) + 1
    symy = np.flatnonzero(np.isclose(tn[:, 1], 0) & interior) + 1
    # leading point of the sphere: the node on the impact axis with the lowest z
    axis = np.flatnonzero(np.isclose(sn[:, 0], 0) & np.isclose(sn[:, 1], 0))
    tip = S_OFF + 1 + int(axis[np.argmin(sn[axis, 2])])
    sphere_ids = S_OFF + 1 + np.arange(len(sn))
    if not rigid:                              # deformable sphere needs symmetry too
        symx = np.concatenate([symx, sphere_ids[np.isclose(sn[:, 0], 0)]])
        symy = np.concatenate([symy, sphere_ids[np.isclose(sn[:, 1], 0)]])
    return dict(tn=tn, te=te + 1, sn=sn, se=se + 1 + S_OFF, base=base,
                symx=symx, symy=symy, tip=tip, rigid=rigid)


def k_material(model):
    head = (1, c.RHO, c.E, c.NU)
    if model == "mat003":
        y, _, etan = mat.bilinear()
        return ["*MAT_PLASTIC_KINEMATIC", card(*head, y, etan, 1.0),
                card(0.0, 0.0, c.FAIL_STRAIN, 0)]
    if model == "mat018":
        k, n = mat.power_law()
        return ["*MAT_POWER_LAW_PLASTICITY", card(*head, k, n, 0.0, 0.0),
                card(0.0, 0.0, c.FAIL_STRAIN)]
    if model == "mat024":
        pts = [f"{e:20.6f}{s:20.4f}" for s, e in mat.table(model)]
        return ["*MAT_PIECEWISE_LINEAR_PLASTICITY", card(*head, c.A, 0.0, c.FAIL_STRAIN),
                card(0.0, 0.0, 1, 0, 0.0), "", "", "*DEFINE_CURVE", card(1)] + pts
    return ["*MAT_SIMPLIFIED_JOHNSON_COOK", card(*head, 0.0),
            card(c.A, c.B, c.N, c.C, c.FAIL_STRAIN, "", "", c.EPS0)]


def lsdyna(m, model, vel):
    L = ["*KEYWORD", "*TITLE", f"Sphere impact {model} {vel} m/s (mm, t, s, N, MPa)",
         "*CONTROL_TERMINATION", card(c.T_END),
         "*CONTROL_TIMESTEP", card(0.0, 0.6, 0, 0.0, 0.0, 0, 1),
         "*CONTROL_ENERGY", card(2, 2, 2, 1),
         "*DATABASE_BINARY_D3PLOT", card(c.DT_FIELD)]
    for db in ("GLSTAT", "RCFORC", "NODOUT"):
        L += [f"*DATABASE_{db}", card(c.DT_HIST, 1)]
    L += ["*DATABASE_HISTORY_NODE", card(m["tip"]),
          "*PART", "target", card(1, 1, 1, 0, 1),
          "*PART", "sphere quarter", card(2, 1, 2 if m["rigid"] else 1, 0, 1),
          "*SECTION_SOLID", card(1, 1),
          "*HOURGLASS", card(1, 4, 0.05)]
    L += k_material(model)
    if m["rigid"]:
        L += ["*MAT_RIGID", card(2, c.RHO, c.E, c.NU), card(1.0, 4, 7), ""]
    L.append("*NODE")
    for off, nodes in ((0, m["tn"]), (S_OFF, m["sn"])):
        L += [f"{off+i:8d}{x:16.8f}{y:16.8f}{z:16.8f}" for i, (x, y, z) in enumerate(nodes, 1)]
    L.append("*ELEMENT_SOLID")
    for pid, off, elems in ((1, 0, m["te"]), (2, S_OFF, m["se"])):
        L += [f"{off+i:8d}{pid:8d}" + "".join(f"{n:8d}" for n in e) for i, e in enumerate(elems, 1)]
    for sid, key, dof in ((1, "base", (1, 1, 1)), (2, "symx", (1, 0, 0)), (3, "symy", (0, 1, 0))):
        ids = [int(v) for v in m[key]]
        L += ["*SET_NODE_LIST", card(sid)]
        L += [card(*ids[i:i+8]) for i in range(0, len(ids), 8)]
        L += ["*BOUNDARY_SPC_SET", card(sid, 0, *dof, 0, 0, 0)]
    L += ["*CONTACT_ERODING_SURFACE_TO_SURFACE", card(2, 1, 3, 3),
          card(c.FRICTION, c.FRICTION), "", card(1, 1, 1),
          ]
    if m["rigid"]:
        L += ["*INITIAL_VELOCITY_RIGID_BODY", card(2, 0.0, 0.0, -vel * 1000.0)]
    else:
        L += ["*INITIAL_VELOCITY_GENERATION", card(2, 2, 0.0, 0.0, 0.0, -vel * 1000.0),
              card(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0, 0)]
    L.append("*END")
    return "\n".join(L) + "\n"


def rows(ids, per=12):
    ids = [str(int(i)) for i in ids]
    return [", ".join(ids[i:i+per]) for i in range(0, len(ids), per)]


def abaqus(m, model, vel):
    L = ["*Heading", f"Sphere impact {model} {vel} m/s (mm, t, s, N, MPa)", "*Node"]
    for off, nodes in ((0, m["tn"]), (S_OFF, m["sn"])):
        L += [f"{off+i}, {x:.8f}, {y:.8f}, {z:.8f}" for i, (x, y, z) in enumerate(nodes, 1)]
    rigid = m["rigid"]
    hist = REF if rigid else m["tip"]
    if rigid:
        L.append(f"{REF}, 0., 0., {c.D/2 + c.GAP}")
    for name, off, elems in (("E_TARGET", 0, m["te"]), ("E_SPHERE", S_OFF, m["se"])):
        L.append(f"*Element, type=C3D8R, elset={name}")
        L += [f"{off+i}, " + ", ".join(str(int(n)) for n in e) for i, e in enumerate(elems, 1)]
    for name, key in (("BASE", "base"), ("SYMX", "symx"), ("SYMY", "symy")):
        L += [f"*Nset, nset={name}"] + rows(m[key])
    L += ["*Nset, nset=HIST", str(hist),
          "*Nset, nset=SPHERE, elset=E_SPHERE",
          "*Surface, type=ELEMENT, name=S_TARGET", "E_TARGET,", "E_TARGET, INTERIOR",
          "*Surface, type=ELEMENT, name=S_SPHERE", "E_SPHERE,"]
    if not rigid:
        L.append("E_SPHERE, INTERIOR")
    L += [
          "*Solid Section, elset=E_TARGET, material=STEEL", ",",
          f"*Solid Section, elset=E_SPHERE, material={'BALL' if rigid else 'STEEL'}", ",",
          "*Material, name=STEEL", "*Density", f"{c.RHO},", "*Elastic", f"{c.E}, {c.NU}"]
    if rigid:       # inserted ahead of STEEL so plasticity still attaches to STEEL
        k = L.index("*Material, name=STEEL")
        L[k:k] = [f"*Rigid Body, ref node={REF}, elset=E_SPHERE",
                  "*Material, name=BALL", "*Density", f"{c.RHO},", "*Elastic", f"{c.E}, {c.NU}"]
    if model == "mat098":
        L += ["*Plastic, hardening=JOHNSON COOK", f"{c.A}, {c.B}, {c.N}, 1.46, 1793., 293.",
              "*Rate Dependent, type=JOHNSON COOK", f"{c.C}, {c.EPS0}"]
    else:
        L += ["*Plastic"] + [f"{s:.4f}, {e}" for s, e in mat.table(model)]
    L += ["*Damage Initiation, criterion=DUCTILE", f"{c.FAIL_STRAIN}, 0.333, 0.",
          "*Damage Evolution, type=DISPLACEMENT", "1e-4,",
          "*Surface Interaction, name=INT", "*Friction", f"{c.FRICTION},",
          "*Boundary", "BASE, 1, 3", "SYMX, 1, 1", "SYMY, 2, 2"]
    if rigid:
        L += ["HIST, 1, 2", "HIST, 4, 6"]
    L += ["*Initial Conditions, type=VELOCITY", f"{'HIST' if rigid else 'SPHERE'}, 3, {-vel*1000.0}",
          "*Step, name=IMPACT, nlgeom=YES", "*Dynamic, Explicit", f", {c.T_END}",
          "*Contact", "*Contact Inclusions", "S_SPHERE, S_TARGET",
          "*Contact Property Assignment", ", , INT",
          f"*Output, field, number interval={round(c.T_END/c.DT_FIELD)}",
          "*Node Output", "U, V", "*Element Output", "S, PEEQ, STATUS",
          f"*Output, history, time interval={c.DT_HIST}",
          "*Node Output, nset=HIST", "U3, V3",
          "*Contact Output, surface=S_SPHERE", "CFN",
          "*Energy Output", "ALLKE, ALLIE, ALLAE",
          "*End Step"]
    return "\n".join(L) + "\n"


def case_name(model, vel, cells):
    return f"{model}_v{vel}_n{cells}"


def write_case(m, model, vel, cells):
    name = case_name(model, vel, cells)
    for solver, ext, fn in (("lsdyna", "k", lsdyna), ("abaqus", "inp", abaqus)):
        d = ROOT / "runs" / solver / name
        d.mkdir(parents=True, exist_ok=True)
        (d / f"model.{ext}").write_text(fn(m, model, vel))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--velocity", type=int, default=1000)
    p.add_argument("--cells", type=int, default=50)
    p.add_argument("--rigid-sphere", action="store_true")
    a = p.parse_args()
    m = model_data(a.cells, a.rigid_sphere)
    for model in mat.MODELS:
        write_case(m, model, a.velocity, a.cells)
    print(f"{len(m['te'])} target + {len(m['se'])} sphere elements (quarter model)")


if __name__ == "__main__":
    main()
