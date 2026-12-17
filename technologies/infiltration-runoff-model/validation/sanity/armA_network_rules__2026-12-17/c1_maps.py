"""(a) C1: where arm A's baseline R exceeds the reference's. Per-cell storage gain, arm A (G3-flag baseline, 12x20x48) against the
reference (48x20x48 aggregated by 4 in x). Read-only on archives. Output: c1_maps.npz and a printed summary."""
import sys, os, json
import numpy as np
sys.path.insert(0, "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases")
sys.path.insert(0, "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/monolithic"); import conftest  # noqa
from parflow.tools.io import read_pfb
import w4b2
from pids_network.sidecar import parflow_host as ph
psi, cfg, S_eff, kw = w4b2.v4_kw("clay", "dry", "rc", "L1")
mask = w4b2.v4_soil_mask(cfg, "rc")
vg = ph.vg_of(cfg); por = vg.theta_s
vol = cfg.dx * cfg.dy * np.asarray(cfg.thick_k(), float)[:, None, None] * np.ones((cfg.nz, cfg.ny, cfg.nx))
p0 = ph.initial_pressure_field(cfg, ("const", psi)); s0 = ph.saturation_of_pressure(cfg, p0)
RUN = os.path.expanduser("~/parflow-runs/armA_baseline/C1")
z = np.load(f"{RUN}/coupled.npz", allow_pickle=True); ta = np.asarray(z["times"], float); rows = json.loads(str(z["rows"]))
ref = np.load(os.path.expanduser("~/parflow-runs/trench_v1/summaries/trench_clay_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd0.6_h3_g48x20x48.npz"))
x, y, zc, th = ref["x"], ref["y"], ref["z"], ref["theta"]
rsoil = np.ones(th.shape[1:], bool)
for b in (ref["feat_box"], ref["well_box"]):
    ix = (x >= b[0] - 1e-12) & (x <= b[1] + 1e-12); iy = (y >= b[2] - 1e-12) & (y <= b[3] + 1e-12); iz = (zc >= b[4] - 1e-12) & (zc <= b[5] + 1e-12)
    rsoil &= ~(iz[:, None, None] & iy[None, :, None] & ix[None, None, :])
fvol = float(ref["dx"] * ref["dy"] * ref["dz"])
print("ref shape", th.shape, "fine vol", fvol, "ref soil cells", rsoil.sum(), "z0", zc[0], "zN", zc[-1])
def ref_gain(it):
    g = np.where(rsoil, (th[it] - th[0]) * fvol, 0.0)
    return g.reshape(g.shape[0], g.shape[1], 12, 4).sum(axis=3)          # (nz, ny, 12)
def armA_gain(T):
    i = int(np.argmin(abs(ta - T))); nm = rows[i - 1]["name"]
    P = np.asarray(read_pfb(f"{RUN}/{nm}.out.press.00001.pfb")); S = ph.saturation_of_pressure(cfg, P)
    g_th = np.where(mask, (S - s0) * por * vol, 0.0)
    g_ss = np.where(mask, ph.SS * (S * P - s0 * p0) * vol, 0.0)
    return ta[i], g_th, g_ss, P
out = {}
for T in (0.24, 0.30, 0.60, 0.90):
    it = int(np.argmin(abs(ref["times"] - T)))
    gr = ref_gain(it); tA, ga, gss, P = armA_gain(T)
    out[f"ref_{T}"] = gr; out[f"A_{T}"] = ga; out[f"Ass_{T}"] = gss
    d = ga - gr
    print(f"== T {T}: ref t {ref['times'][it]:.4f} R_ref {gr.sum():.4f} | arm A t {tA:.6f} R_A(theta) {ga.sum():.4f} + ss {gss.sum():+.5f} = {ga.sum()+gss.sum():.4f} | A - ref {d.sum():+.4f}")
    print("   by x column (i 0..11) [L]:", np.round(1000 * d.sum(axis=(0, 1)), 1).tolist())
    print("   by y row (j 0..19) [L]:", np.round(1000 * d.sum(axis=(0, 2)), 1).tolist())
    kb = [(0, 16), (16, 32), (32, 40), (40, 44), (44, 48)]
    print("   by depth band (layers; z from bottom) [L]:", [(f"k{a}-{b-1}", round(1000 * d[a:b].sum(), 1)) for a, b in kb])
OUT = os.environ.get("Q65_OUT") or os.getcwd()
np.savez(os.path.join(OUT, "c1_maps.npz"), **out)
# the region table of the record (0.9 d; theta terms)
r9, a9 = out["ref_0.9"], out["A_0.9"]
def reg(m, j0, j1, k0, k1): return 1000 * m[k0:k1, j0:j1].sum()
for lab, j0, j1, k0, k1 in (("rows 16-19, z 0-1 m", 16, 20, 0, 16), ("rows 16-19, z 1-2 m", 16, 20, 16, 32), ("rows 16-19, z 2-2.5 m", 16, 20, 32, 40),
                            ("rows 16-19, z 2.5-3 m", 16, 20, 40, 48), ("rows 0-12, z 2-2.5 m", 0, 13, 32, 40), ("rows 13-15, all", 13, 16, 0, 48), ("all", 0, 20, 0, 48)):
    print(f"region {lab:22s} ref {reg(r9, j0, j1, k0, k1):7.1f} L  A {reg(a9, j0, j1, k0, k1):7.1f} L  diff {reg(a9, j0, j1, k0, k1) - reg(r9, j0, j1, k0, k1):+6.1f} L")
ro = reg(r9, 0, 13, 0, 48) - reg(r9, 0, 13, 32, 40); ao = reg(a9, 0, 13, 0, 48) - reg(a9, 0, 13, 32, 40)
print(f"region rows 0-12, other depths   ref {ro:7.1f} L  A {ao:7.1f} L  diff {ao - ro:+6.1f} L")
print("per-row gain in column 6, rows 0-11 [L]: ref", round(1000 * r9[:, 0:12, 6].sum() / 12, 2), "A", round(1000 * a9[:, 0:12, 6].sum() / 12, 2))
g = np.where(rsoil, (th[40] - th[0]) * fvol, 0.0)
print("reference, rows 0-11, under the trench (fine columns 22-25, layers k < 43), per row [L]:", round(1000 * g[:43, 0:12, 22:26].sum() / 12, 2))
