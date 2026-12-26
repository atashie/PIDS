"""Made-up ATS outputs in the layout ATS 1.6 writes (UnstructuredObservations::InitFile_, Write_)."""
import json
import os

import numpy as np

import spec as sp

TIMES = [0.0, 25920.0, 51840.0, 77760.0]


def write_obs(path, columns, times=TIMES):
    names = list(columns)
    with open(path, "w") as f:
        f.write("# Observation File: obs.dat column names:\n# -----\n# Observation Name: time [s]\n")
        for n in names:
            f.write(f"# -----\n# Observation Name: {n}\n# Modifier:\n#   \n# Number of Vectors: 1\n")
        f.write("# =====\n")
        f.write(" ".join(['"time [s]"'] + [f'"{n}"' for n in names]) + "\n")
        for i, t in enumerate(times):
            f.write(" ".join("%.12e" % v for v in [t] + [columns[n][i] for n in names]) + "\n")


def columns(s, n=len(TIMES)):
    """Every observable of the spec, zero but for the counts, which are right."""
    out = {o["name"]: np.zeros(n) for o in sp.observables(s)}
    for name, v in sp.expected_counts(s).items():
        out[name][:] = v
    return out


def closed_books(s, start_m3, q_mol=(0.0, 1000.0, 2000.0, 500.0)):
    """Columns whose gates all pass: the rain of the storm, an outflow, and storage that takes the rest."""
    c = columns(s)
    rain = sp.rain_total_m3(s)
    c["rain"][:] = [0.0, rain / 2, rain / 2, 0.0]
    c["outlet"][:] = q_mol
    q = np.cumsum(c["outlet"]) / sp.NM
    c["wc_total"][:] = (start_m3 + np.cumsum(c["rain"]) - q) * sp.NM
    c["area_surf"][:] = sp.C * s.n_units
    for k in ("slope_mean", "slope_min", "slope_max"):
        c[k][:] = sp.S / sp.C
    h = np.array([0.0, 2e-3, 4e-3, 1e-3])
    c["h_out"][:] = h
    c["qrate_out"][:] = np.sqrt(sp.S / sp.C) * h ** (5.0 / 3.0) / sp.N_MAN * sp.NM
    return c


def write_run(d, s, cols, times=TIMES, rc=0, capped=False, log=None, done=True):
    os.makedirs(d)
    write_obs(os.path.join(d, "obs.dat"), cols, times)
    json.dump(s.to_dict(), open(os.path.join(d, "spec.json"), "w"))
    if done:
        json.dump(dict(wall_s=12.0, rc=rc, capped=capped, kind="smoke"), open(os.path.join(d, "done.json"), "w"))
    with open(os.path.join(d, "run.log"), "w") as f:
        f.write(log if log is not None else
                "Solver::NKA_BT_ATS |  Solve failed 41 iterations (max), error = 0.3\n"
                "Solver::NKA_BT_ATS |  Solution iterate is not admissible, FAIL.\n"
                "4a: advance step            5.8 (5)         5.8 (5)\n")
    return d
