"""Post hoc, not registered: the start-up outflow of ATS runs (record §4). Reads obs.dat only; ATS against ATS."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import read_case as rc  # noqa: E402

W = os.path.expanduser("~/parflow-runs/ats_strip")
T = 0.02  # [d]


def read(name):
    o = rc.load_obs(os.path.join(W, name, "obs.dat"))
    t = o["time"] / 86400.0
    cum = np.cumsum(np.r_[0.0, o["outlet"][1:]]) / rc.sp.NM * 1000.0
    rate = o["qrate_out"] / rc.sp.NM * 1000.0 * 86400.0
    return t, cum, rate


print("run | Q by 0.02 d [L] | Q at end [L] | largest rate [L/d] | at [d] | rate > 3000 from [d] | to [d]")
for n in ("L1_loam_F1_N9_S0.1", "L2_loam_F1_N9_S0.1_control", "L7_loam_F1_N9_S0.1_am", "L8_loam_F1_N9_S0.1_am_control"):
    t, cum, rate = read(n)
    early = (t <= 0.05) & (rate > 3000.0)
    span = f"{t[early][0]:.4f} | {t[early][-1]:.4f}" if early.any() else "- | -"
    i = int(np.argmax(rate))
    print(f"{n} | {np.interp(T, t, cum):.2f} | {cum[-1]:.2f} | {rate[i]:.0f} | {t[i]:.4f} | {span}"
          f" | any later > 3000: {bool(((t > 0.05) & (rate > 3000.0)).any())}")

print("\none-unit pair | extra Q, arithmetic mean minus upstream [L] | of it by 0.02 d [L]")
for soil, up, am in (("loam, with a fill", "s1", "am1"), ("loam, no fill", "s1c", "am1c"), ("clay, with a fill", "s2", "am1")):
    s = soil.split(",")[0]
    a, b = read(f"smoke_{s}_F1_N1_{am}"), read(f"smoke_{s}_F1_N1_{up}")
    print(f"{soil} | {a[1][-1] - b[1][-1]:.2f} | {np.interp(T, a[0], a[1]) - np.interp(T, b[0], b[1]):.2f}")
