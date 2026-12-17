"""(a) C1 timeline: reference vs arm A baseline at the reference frames. R, the deep soil gain (z < 2 m, below any rain or trench
wetting front), the edge outflow, feature storage; arm A's capture, channel and drywell exchange, spill. Read-only."""
import sys, os, json
import numpy as np
sys.path.insert(0, "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases")
sys.path.insert(0, "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/monolithic"); import conftest  # noqa
from parflow.tools.io import read_pfb
import w4b2
from pids_network.sidecar import parflow_host as ph
psi, cfg, S_eff, kw = w4b2.v4_kw("clay", "dry", "rc", "L1")
mask = w4b2.v4_soil_mask(cfg, "rc"); por = ph.vg_of(cfg).theta_s
vol = cfg.dx * cfg.dy * np.asarray(cfg.thick_k(), float)[:, None, None] * np.ones((cfg.nz, cfg.ny, cfg.nx))
p0 = ph.initial_pressure_field(cfg, ("const", psi)); s0 = ph.saturation_of_pressure(cfg, p0)
RUN = os.path.expanduser("~/parflow-runs/armA_baseline/C1")
z = np.load(f"{RUN}/coupled.npz", allow_pickle=True); ta = np.asarray(z["times"], float); rows = json.loads(str(z["rows"])); dt = np.diff(ta)
sw, sd = np.asarray(z["seg_wet"], float), np.asarray(z["seg_dry"], float); cap = np.asarray(z["seg_capture"], float)
ref = np.load(os.path.expanduser("~/parflow-runs/trench_v1/summaries/trench_clay_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd0.6_h3_g48x20x48.npz"))
R = np.load("/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/reference_series/rc_clay_dry_ref.npz")
x, y, zc, th = ref["x"], ref["y"], ref["z"], ref["theta"]
rsoil = np.ones(th.shape[1:], bool)
for b in (ref["feat_box"], ref["well_box"]):
    ix = (x >= b[0] - 1e-12) & (x <= b[1] + 1e-12); iy = (y >= b[2] - 1e-12) & (y <= b[3] + 1e-12); iz = (zc >= b[4] - 1e-12) & (zc <= b[5] + 1e-12)
    rsoil &= ~(iz[:, None, None] & iy[None, :, None] & ix[None, None, :])
fvol = float(ref["dx"] * ref["dy"] * ref["dz"]); KD = 32      # layers k < 32: z < 2.0 m
print(" t_ref  | R_ref  R_A    dR[L] | deep_ref deep_A ddeep[L] | edge_ref edge_A dedge[L] | vesV_ref V_A | cap_A  Ech_A  Edw_A  spill_A")
for it, T in enumerate(ref["times"]):
    if it % 2 and T < 0.6 or (T > 0.6 and it % 4): continue
    g = np.where(rsoil, (th[it] - th[0]) * fvol, 0.0); Rr, Dr = g.sum(), g[:KD].sum()
    i = int(np.argmin(abs(ta - T)))
    if i == 0:
        RA = DA = 0.0
    else:
        P = np.asarray(read_pfb(f"{RUN}/{rows[i-1]['name']}.out.press.00001.pfb")); S = ph.saturation_of_pressure(cfg, P)
        gA = np.where(mask, (S - s0) * por * vol + ph.SS * (S * P - s0 * p0) * vol, 0.0); RA, DA = gA.sum(), gA[:KD].sum()
    E = ((sw[1:i+1] + sd[1:i+1]) * dt[:i, None]).sum(axis=0) if i else np.zeros(21)
    print(f"{T:.3f}/{ta[i]:.4f} | {Rr:.4f} {RA:.4f} {1000*(RA-Rr):+6.1f} | {Dr:.4f} {DA:.4f} {1000*(DA-Dr):+6.1f} | {R['edge_cum'][it]:.4f} {float(z['lane_all'][1][i]):.4f} {1000*(float(z['lane_all'][1][i])-R['edge_cum'][it]):+6.1f} | {R['vessel_V'][it]:.4f} {np.asarray(z['V_seg'])[i].sum():.4f} | {cap[1:i+1].sum():.4f} {E[:20].sum():.4f} {E[20]:.4f} {float(np.asarray(z['spill'])[:i+1].sum()):.4f}")
