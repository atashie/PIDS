"""The ATS 1.6 input of the sloped strip: the 1.6 regression input ref_hillslope_inf.xml (vendor/) with arm C's numerical
settings and the strip's regions, start, rain, materials, outlet and observations. build(spec) returns the tree."""
import os
import xml.etree.ElementTree as ET

import spec as sp

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "vendor", "ref_hillslope_inf.xml")
EXO = "case.exo"
RHOG = sp.RHO * sp.G


def find(node, *names):
    for n in names:
        nxt = [c for c in node if c.get("name") == n]
        if len(nxt) != 1:
            raise KeyError(f"{n}: {len(nxt)} entries")
        node = nxt[0]
    return node


def plist(parent, name):
    return ET.SubElement(parent, "ParameterList", name=name, type="ParameterList")


def par(parent, name, type_, value):
    for c in list(parent):
        if c.tag == "Parameter" and c.get("name") == name:
            parent.remove(c)
    return ET.SubElement(parent, "Parameter", name=name, type=type_, value=str(value))


def num(parent, name, value):
    return par(parent, name, "double", repr(float(value)))


def arr(parent, name, values):
    return par(parent, name, "Array(double)", "{%s}" % ", ".join(repr(float(v)) for v in values))


def clear(node):
    for c in list(node):
        node.remove(c)
    return node


def _labeled(regions, name, label, entity):
    r = plist(plist(regions, name), "region: labeled set")
    par(r, "label", "string", label)
    par(r, "file", "string", EXO)
    par(r, "format", "string", "Exodus II")
    par(r, "entity", "string", entity)


def _regions(s, root):
    regs = find(root, "regions")
    par(find(regs, "surface", "region: labeled set"), "file", "string", EXO)
    for k in range(s.n_units):
        _labeled(regs, f"soil_{k}", 10000 + k, "cell")
        if s.features:
            _labeled(regs, f"fill_{k}", 20000 + k, "cell")
            _labeled(regs, f"walls_{k}", 100 + k, "face")
            _labeled(regs, f"base_{k}", 200 + k, "face")
    boxes = sp.surface_boxes(s)
    boxes.update(sp.psi_boxes(s))
    for name, (low, high) in boxes.items():
        box = find(regs, name, "region: box") if name == "surface outlet" else plist(plist(regs, name), "region: box")
        arr(box, "low coordinate", low)
        arr(box, "high coordinate", high)


def _solver(s, root):
    mpc = find(root, "PKs", "Top level MPC")
    inv = find(mpc, "inverse")
    par(inv, "preconditioning method", "string", s.precon)
    gm = clear(find(inv, "gmres parameters"))
    par(gm, "preconditioning strategy", "string", "left")
    num(gm, "error tolerance", 1e-6)
    par(gm, "convergence criteria", "Array(string)", "{relative residual, make one iteration}")
    par(gm, "maximum number of iterations", "int", 30)
    nk = find(mpc, "time integrator", "nka_bt_ats parameters")
    num(nk, "nonlinear tolerance", s.nltol)
    par(nk, "limit iterations", "int", 40)
    num(nk, "backtrack tolerance", 0.01)
    ts = find(mpc, "time integrator", "timestep controller smarter parameters")
    par(ts, "min iterations", "int", s.min_its)
    num(ts, "max timestep", s.max_dt)
    num(ts, "initial timestep [s]", 1.0)
    for path in (("PKs", "Top level MPC"), ("PKs", "Top level MPC", "water delegate"),
                 ("PKs", "Top level MPC", "time integrator", "nka_bt_ats parameters"),
                 ("PKs", "subsurface flow"), ("PKs", "surface flow")):
        par(find(root, *path, "verbose object"), "verbosity level", "string", "low")
    par(find(root, "PKs", "subsurface flow"), "relative permeability method", "string", s.kr)


def _conditions(s, root):
    ic = find(root, "PKs", "subsurface flow", "initial conditions", "function", "initial pressure cells", "function")
    f = plist(clear(ic), "function-linear")
    arr(f, "x0", [0.0, 0.0, 0.0, 0.0])
    num(f, "y0", sp.pressure(s, 0.0))
    arr(f, "gradient", [0.0, 0.0, 0.0, -RHOG])
    sbc = clear(find(root, "PKs", "surface flow", "boundary conditions"))
    par(plist(plist(sbc, "zero gradient"), "outlet"), "regions", "Array(string)", "{surface outlet}")
    tab = find(root, "state", "evaluators", "surface-water_source", "function", "domain", "function",
               "function-tabular")
    x, y = sp.rain_table(s)
    arr(tab, "x values", x)
    arr(tab, "y values", y)


def _per_region(parent, values):
    """A constant per region, the function lists of an independent variable."""
    clear(parent)
    for name, value in values:
        e = plist(parent, name)
        par(e, "region", "string", name)
        par(e, "component", "string", "cell")
        num(plist(plist(e, "function"), "function-constant"), "value", value)


def _materials(s, root):
    mats = [(f"soil_{k}", sp.SOILS[s.soil]) for k in range(s.n_units)]
    if s.features:
        mats += [(f"fill_{k}", sp.FILL) for k in range(s.n_units)]
    ev = find(root, "state", "evaluators")
    num(find(ev, "surface-manning_coefficient", "function", "surface", "function", "function-constant"), "value",
        sp.N_MAN)
    _per_region(find(ev, "base_porosity", "function"), [(n, m["theta_s"]) for n, m in mats])
    _per_region(find(ev, "permeability", "function"), [(n, m["Ks"] / 86400.0 * sp.MU / RHOG) for n, m in mats])
    por = find(ev, "porosity", "compressible porosity model parameters", "rest domain")
    num(por, "pore compressibility [Pa^-1]", sp.SS / RHOG)
    num(por, "pore compressibility inflection point [Pa]", 0.0)    # the default, 1000 Pa, moves the storage's onset
    wrm = clear(find(root, "state", "model parameters", "WRM parameters"))
    for name, m in mats:
        e = plist(wrm, name)
        par(e, "region", "string", name)
        par(e, "wrm type", "string", "van Genuchten")
        num(e, "van Genuchten alpha [Pa^-1]", m["alpha"] / RHOG)
        num(e, "van Genuchten n [-]", m["n"])
        num(e, "residual saturation [-]", m["theta_r"] / m["theta_s"])
        num(e, "smoothing interval width [saturation]", s.kr_smooth)


def _outputs(s, root):
    for c in list(root):
        if c.get("name") in ("checkpoint", "observations", "visualization"):
            root.remove(c)
    o = plist(plist(root, "observations"), "readings")
    par(o, "observation output filename", "string", "obs.dat")
    par(o, "delimiter", "string", " ")
    par(o, "cycles start period stop", "Array(int)", "{0, 1, -1}")
    quantities = plist(o, "observed quantities")
    for q in sp.observables(s):
        e = plist(quantities, q["name"])
        par(e, "variable", "string", q["variable"])
        par(e, "region", "string", q["region"])
        par(e, "reduction", "string", q["reduction"])
        par(e, "location name", "string", q["location"])
        if q["integrated"]:
            par(e, "time integrated", "bool", "true")
        if q["norm"] is not None:
            par(e, "direction normalized flux", "bool", "true")
            if q["norm"] != "outward":
                par(e, "direction normalized flux relative to region", "string", q["norm"])
        if q["modifier"] is not None:
            f = plist(plist(e, "modifier"), "function-exprtk")
            par(f, "number of arguments", "int", 1)
            par(f, "formula", "string", q["modifier"])
    vis = plist(root, "visualization")
    for domain in ("domain", "surface"):
        arr(plist(vis, domain), "times", [0.0, sp.T_STORM, sp.T_END])       # the run steps onto these times
    arr(plist(root, "checkpoint"), "times", [sp.T_END])


def build(s):
    tree = ET.parse(REF)
    root = tree.getroot()
    par(find(root, "mesh", "domain", "read mesh file parameters"), "file", "string", EXO)
    par(find(root, "mesh", "domain"), "build columns", "bool", "false")     # ATS assumes vertical columns; these tilt
    if s.partitioner:
        par(find(root, "mesh", "domain"), "partitioner", "string", s.partitioner)
    cd = find(root, "cycle driver")
    num(cd, "end time", sp.T_END)
    clear(find(cd, "timestep manager"))
    _regions(s, root)
    _solver(s, root)
    _conditions(s, root)
    _materials(s, root)
    _outputs(s, root)
    ET.indent(tree, space="  ")
    return tree
