#!/usr/bin/env python3
"""Arm C: ATS input for C3 (V2b loam trench, amputated) with the trench meshed.

Run inside the ATS container:  python3 make_case.py <name> <feature 0|1> [max_dt_s] [nx_mode]
Writes <name>/<name>.exo and <name>/<name>.xml from the 1.6 regression input ref_hillslope_inf.xml.

Geometry (a real surface; ParFlow's slope strips are not a potential field and cannot be copied):
  z_s(x, y) = 1 + 0.05 |x - 1.5| - 0.02 min(y, 4.2) - 0.10 max(y - 4.2, 0)
  box 3 m x 4.8 m, 1 m of soil under the surface everywhere, 16 layers of 0.0625 m.
  Trench: cells with centre in x [1.35, 1.65], y [0, 4.2], full depth (the reference's center-in-box rule).
"""
import os
import sys
import xml.etree.ElementTree as ET

import numpy as np

sys.path.append(os.path.join(os.environ["AMANZI_TPLS_DIR"], "SEACAS", "lib"))
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import meshing_ats  # noqa: E402

name = sys.argv[1]
feature = sys.argv[2] == "1"
max_dt = float(sys.argv[3]) if len(sys.argv) > 3 else 600.0
mode = sys.argv[4] if len(sys.argv) > 4 else "uniform"

RHO, G, MU, PATM = 997.0, 9.80665, 8.9e-4, 101325.0
RHOG = RHO * G
DAY = 86400.0
L, W, H, NZ = 3.0, 4.8, 1.0, 16
Y_T = 4.2                                  # trench end = start of the pad
LOAM = dict(tr=0.078, ts=0.43, alpha=3.6, n=1.56, Ks=0.25)
FILL = dict(tr=0.045, ts=0.43, alpha=14.5, n=2.68, Ks=864.0)
RAIN, T_RAIN, T_END = 0.5, 0.6, 0.9        # m/d, d, d
Z_WT = 0.35                                # water table height above the base
N_MAN = 0.05
SS = 1.0e-6                                # specific storage [1/m]


def zs(x, y):
    return H + 0.05 * np.abs(x - 1.5) - 0.02 * np.minimum(y, Y_T) - 0.10 * np.maximum(y - Y_T, 0.0)


if mode == "uniform":
    xe = np.linspace(0.0, L, 49)
elif mode == "graded":
    # 0.0625 m in and beside the trench, growing outward; faces on the trench walls 1.375/1.625 and on x = 1.5
    half = [0.0, 0.0625, 0.125, 0.1875, 0.25, 0.3125, 0.4375, 0.625, 0.875, 1.1875, 1.5]
    xe = np.array(sorted(set([1.5 - h for h in half] + [1.5 + h for h in half])))
else:
    raise SystemExit("mode uniform|graded")
ye = np.linspace(0.0, W, 25)
nxc, nyc = len(xe) - 1, len(ye) - 1
X, Y = np.meshgrid(xe, ye)                  # (ny+1, nx+1)
coords = np.array([X.ravel(), Y.ravel(), zs(X.ravel(), Y.ravel())]).T
conn = []
for j in range(nyc):
    for i in range(nxc):
        a = j * (nxc + 1) + i
        conn.append([a, a + 1, a + nxc + 2, a + nxc + 1])
m2 = meshing_ats.Mesh2D(coords, conn)

xc = 0.5 * (xe[:-1] + xe[1:])
yc = 0.5 * (ye[:-1] + ye[1:])
XC, YC = np.meshgrid(xc, yc)
in_tr = ((XC >= 1.35) & (XC <= 1.65) & (YC <= Y_T)).ravel()
mat = np.full((NZ, nxc * nyc), 10000, dtype=int)
if feature:
    mat[:, in_tr] = 20000
m3 = meshing_ats.Mesh3D.extruded_Mesh2D(m2, ["constant"] * NZ, [H / NZ] * NZ, [1] * NZ, mat)
os.makedirs(name, exist_ok=True)
exo = os.path.join(name, name + ".exo")
if os.path.exists(exo):
    os.remove(exo)
m3.write_exodus(exo)
print("mesh:", nxc, "x", nyc, "x", NZ, "=", nxc * nyc * NZ, "cells; trench columns", int(in_tr.sum()) if feature else 0)

# ------------------------------------------------------------------ XML
tree = ET.parse(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref_hillslope_inf.xml"))
root = tree.getroot()


def find(node, *names):
    for n in names:
        nxt = [c for c in node if c.get("name") == n]
        if not nxt:
            raise KeyError(n)
        node = nxt[0]
    return node


def plist(parent, nm):
    return ET.SubElement(parent, "ParameterList", name=nm, type="ParameterList")


def par(parent, nm, typ, val):
    for c in list(parent):
        if c.tag == "Parameter" and c.get("name") == nm:
            parent.remove(c)
    return ET.SubElement(parent, "Parameter", name=nm, type=typ, value=str(val))


def clear(node):
    for c in list(node):
        node.remove(c)


def const_fn(parent, label, region, value, components=None):
    e = plist(parent, label)
    par(e, "region", "string", region)
    if components:
        par(e, "components", "Array(string)", components)
    else:
        par(e, "component", "string", "cell")
    f = plist(plist(e, "function"), "function-constant")
    par(f, "value", "double", repr(float(value)))


exo_file = name + ".exo"
par(find(root, "mesh", "domain", "read mesh file parameters"), "file", "string", exo_file)
regs = find(root, "regions")
par(find(regs, "surface", "region: labeled set"), "file", "string", exo_file)
box = find(regs, "surface outlet", "region: box")
par(box, "low coordinate", "Array(double)", "{0.0, %r}" % W)
par(box, "high coordinate", "Array(double)", "{%r, %r}" % (L, W))
mats = [("soil", 10000, LOAM)] + ([("fill", 20000, FILL)] if feature else [])
for rn, lab, _ in mats:
    r = plist(plist(regs, rn), "region: labeled set")
    par(r, "label", "string", lab)
    par(r, "file", "string", exo_file)
    par(r, "format", "string", "Exodus II")
    par(r, "entity", "string", "cell")

cd = find(root, "cycle driver")
par(cd, "end time", "double", float(os.environ.get("ATS_TEND_D", T_END)) * DAY)
clear(find(cd, "timestep manager"))

mpc = find(root, "PKs", "Top level MPC")
PC = os.environ.get("ATS_PC", "block ilu")
NLTOL = float(os.environ.get("ATS_NLTOL", "1e-6"))
inv = find(mpc, "inverse")
par(inv, "preconditioning method", "string", PC)
gm = find(inv, "gmres parameters")
clear(gm)
par(gm, "preconditioning strategy", "string", "left")
par(gm, "error tolerance", "double", 1e-6)
par(gm, "convergence criteria", "Array(string)", "{relative residual, make one iteration}")
par(gm, "maximum number of iterations", "int", 30)
if PC == "boomer amg":
    b = plist(inv, "boomer amg parameters")
    par(b, "tolerance", "double", 0.0)
    par(b, "cycle applications", "int", 2)
    par(b, "smoother sweeps", "int", 2)
    par(b, "strong threshold", "double", 0.5)
nk = find(mpc, "time integrator", "nka_bt_ats parameters")
par(nk, "nonlinear tolerance", "double", NLTOL)
par(nk, "limit iterations", "int", 40)
par(nk, "backtrack tolerance", "double", 0.01)
ts = find(mpc, "time integrator", "timestep controller smarter parameters")
par(ts, "min iterations", "int", 7)
par(ts, "max timestep", "double", max_dt)
par(ts, "initial timestep [s]", "double", 1.0)
for path in (("PKs", "Top level MPC"), ("PKs", "Top level MPC", "water delegate"),
             ("PKs", "Top level MPC", "time integrator", "nka_bt_ats parameters"),
             ("PKs", "subsurface flow"), ("PKs", "surface flow")):
    par(find(root, *path, "verbose object"), "verbosity level", "string", "low")

ic = find(root, "PKs", "subsurface flow", "initial conditions", "function", "initial pressure cells", "function")
clear(ic)
f = plist(ic, "function-exprtk")
par(f, "number of arguments", "int", 4)
par(f, "formula", "string",
    "%r + %r*(%r + 0.05*abs(x-1.5) - 0.02*min(y,%r) - 0.10*max(y-%r,0.0) - %r - z)"
    % (PATM, RHOG, H, Y_T, Y_T, H - Z_WT))

sbc = find(root, "PKs", "surface flow", "boundary conditions")
clear(sbc)
par(plist(plist(sbc, "zero gradient"), "outlet"), "regions", "Array(string)", "{surface outlet}")

ev = find(root, "state", "evaluators")
tab = find(ev, "surface-water_source", "function", "domain", "function", "function-tabular")
par(tab, "x values", "Array(double)", "{0.0, %r}" % (T_RAIN * DAY))
par(tab, "y values", "Array(double)", "{%r, 0.0}" % (RAIN / DAY))
par(find(ev, "surface-manning_coefficient", "function", "surface", "function", "function-constant"),
    "value", "double", N_MAN)

fn = find(ev, "base_porosity", "function"); clear(fn)
for rn, _, s in mats:
    const_fn(fn, rn, rn, s["ts"])
fn = find(ev, "permeability", "function"); clear(fn)
for rn, _, s in mats:
    const_fn(fn, rn, rn, s["Ks"] / DAY * MU / RHOG)
par(find(ev, "porosity", "compressible porosity model parameters", "rest domain"),
    "pore compressibility [Pa^-1]", "double", SS / RHOG)
wrm = find(root, "state", "model parameters", "WRM parameters"); clear(wrm)
for rn, _, s in mats:
    e = plist(wrm, rn)
    par(e, "region", "string", rn)
    par(e, "wrm type", "string", "van Genuchten")
    par(e, "van Genuchten alpha [Pa^-1]", "double", s["alpha"] / RHOG)
    par(e, "van Genuchten n [-]", "double", s["n"])
    par(e, "residual saturation [-]", "double", s["tr"] / s["ts"])
    par(e, "smoothing interval width [saturation]", "double", 0.0)

for c in list(root):
    if c.get("name") in ("checkpoint", "observations", "visualization"):
        root.remove(c)
obs = plist(root, "observations")
for label, var, region, loc, fname, flux in (
        ("outlet", "surface-water_flux", "surface outlet", "face", "obs_outlet.dat", True),
        ("sub water", "water_content", "computational domain", "cell", "obs_wc.dat", False),
        ("surf water", "surface-water_content", "surface domain", "cell", "obs_swc.dat", False)):
    o = plist(obs, label)
    par(o, "variable", "string", var)
    if flux:
        par(o, "direction normalized flux", "bool", "true")
    par(o, "region", "string", region)
    par(o, "functional", "string", "extensive integral")
    par(o, "delimiter", "string", " ")
    par(o, "location name", "string", loc)
    par(o, "write interval", "int", 20)
    par(o, "observation output filename", "string", fname)
    par(o, "cycles start period stop", "Array(int)", "{0, 1, -1}")
vis = plist(root, "visualization")
times = "{0.0, %r, %r}" % (T_RAIN * DAY, T_END * DAY)
par(plist(vis, "domain"), "times", "Array(double)", times)
par(plist(vis, "surface"), "times", "Array(double)", times)
ck = ET.SubElement(root, "ParameterList", name="checkpoint")
par(ck, "times", "Array(double)", "{%r}" % (T_END * DAY))

ET.indent(tree, space="  ")
tree.write(os.path.join(name, name + ".xml"))
print("wrote", os.path.join(name, name + ".xml"), "max_dt", max_dt)
