"""(b) C2: where S_eq(0.50) = 0.956 falls short of 0.98. Arm A baseline C2 (G4-flag) per segment at 0.5 d against V_max, the open
top cells' storage, and the reference fill's saturation by row. Read-only."""
import sys, os, json
import numpy as np
sys.path.insert(0, "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases")
sys.path.insert(0, "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/monolithic"); import conftest  # noqa
import w4b3, w4b2 as w2, w4b_ladder as w
sp = w4b3.case_spec("v8_open"); cfg = sp["cfg"]
print("S_drain", sp["S_drain"], "S_eff", sp["S_eff"], "C_top", sp["C_top"], "P_box", w2.P_BOX["open"], "kind", sp["kind"])
out = w.chain(cfg, sp["kind"], sp["S_eff"])
net = out[0]
segs = net.segments
Vmax = np.array([s.V_max for s in segs])
print("segments", len(segs), "sum V_max", Vmax.sum())
for k, s in enumerate(segs):
    print(f"  seg {k:2d} sid {s.sid} V_max {s.V_max:.5f} z_bed {getattr(s, 'z_bed', float('nan')):.4f} D {getattr(s, 'D', float('nan')):.4f} L {getattr(s, 'length', getattr(s, 'L', float('nan')))}")
print("links", [(l if not hasattr(l, '__dict__') else vars(l)) for l in list(getattr(net, 'links', []))[:3]], "...")
print("seg_sump", out[1])
RUN = os.path.expanduser("~/parflow-runs/armA_baseline/C2")
z = np.load(f"{RUN}/coupled.npz", allow_pickle=True); t = np.asarray(z["times"], float); V = np.asarray(z["V_seg"], float)
i5 = int(np.flatnonzero(np.abs(t - 0.5) < 1e-9)[0])
print("t[i5]", t[i5], "V_net(0.5)", V[i5].sum())
print("V/Vmax at 0.5 per segment:", np.round(V[i5] / Vmax, 4).tolist())
print("Vmax - V at 0.5 per segment [L]:", np.round(1000 * (Vmax - V[i5]), 2).tolist())
cks = w4b3._ck_files(RUN)
c0, c5 = None, None
for p_ in cks:
    ck = w4b3._ck_load(p_); tt = float(ck["t"])
    if abs(tt) < 1e-12: c0 = ck
    if abs(tt - 0.5) < 1e-9: c5 = ck; break
cells = sp["top_cells"]
def top_cells_storage(ck):
    h = ck["host"]; return np.array([w.top_storage(cfg, h["press"], h.get("satur"), (c,)) for c in cells])
T0, T5 = top_cells_storage(c0), top_cells_storage(c5)
print("dS_top at 0.5 total", (T5 - T0).sum(), "per top cell [L]:", np.round(1000 * (T5 - T0), 2).tolist())
Vt = V[i5].sum() + (T5 - T0).sum()
print("V_tot(0.5)", Vt, "S_eq", w2.s_eq(Vt, sp["S_drain"], w2.P_BOX["open"]))
# the reference's fill at 0.5 d: deficit by row, saturation by layer, water table, and the level split
r = np.load(os.path.expanduser("~/parflow-runs/trench_v1/summaries/trench_clay_feat_w0.3_sb1_pad_ps0.1_2storm_g48x24x16.npz"), allow_pickle=True)
th, prs, x, yy, zc, tr = r["theta"], r["press"], r["x"], r["y"], r["z"], r["times"]
b = r["feat_box"]; phi = float(r["feat_porosity"]); cv = float(r["dx"] * r["dy"] * r["dz"])
ix = np.flatnonzero((x >= b[0] - 1e-12) & (x <= b[1] + 1e-12)); iy = np.flatnonzero((yy >= b[2] - 1e-12) & (yy <= b[3] + 1e-12)); iz = np.flatnonzero((zc >= b[4] - 1e-12) & (zc <= b[5] + 1e-12))
j5 = int(np.argmin(abs(tr - 0.5))); F5 = th[j5][np.ix_(iz, iy, ix)]
d5 = ((phi - F5) * cv).sum(axis=(0, 2))
print("reference fill: mean S at 0.5 d %.4f; deficit per row [L]:" % (F5 / phi).mean(), np.round(1000 * d5, 2).tolist(), "total %.2f" % (1000 * d5.sum()))
for j in (0, 11, 22):
    print("  reference fill S by layer (bottom -> top), row", j, np.round((F5 / phi)[:, j, :].mean(axis=1), 3).tolist())
pc = prs[j5][np.ix_(iz, iy, ix)].mean(axis=2)
print("reference fill-top pressure per row [m]:", np.round(pc[-1], 3).tolist())
zb = np.array([s.z_bed for s in segs]); Dd = np.array([s.D for s in segs]); h = zb + V[i5] / Vmax * Dd
print("arm A level per segment z_bed + (V/V_max) D [m]:", np.round(h, 4).tolist())
seg_of_row = list(range(18)) + [18, 18, 18, 19, 20]
top_row = np.array([zb[k] + Dd[k] for k in seg_of_row])
wt = top_row + pc[-1] - 0.5 * float(r["dz"])              # hydrostatic from the top-cell centre
Sy = np.array([sg.n_f for sg in segs])
print("drainable porosity n_f per segment:", np.round(Sy, 4).tolist())
print("reference water table per row [m]:", np.round(wt, 4).tolist())
alt = sum(min(max(top_row[j] - wt[j], 0.0), Dd[seg_of_row[j]]) * Sy[seg_of_row[j]] * 0.2 * 0.25 for j in range(23))
print(f"arm A's law at the reference's level: deficit {1000*alt:.2f} L (own level {1000*(Vmax - V[i5]).sum():.2f} L; reference {1000*d5.sum():.2f} L)")
