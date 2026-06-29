"""Diagnostic for Q2: does the infiltration tunnel interact with ALL vertical layers it passes through
(disperse where the soil is dry, drain where saturated, conveyance redistributing H_f)? Prints H_f vs
soil psi along the tunnel depth at a few times for loam/large/tunnel."""
import sys

import numpy as np

sys.path.insert(0, "scratch")
from seq_feature_matrix import build, STORMS, XC, LY, LZ  # noqa: E402

prob, msh, feats = build("loam", "single")     # single central channel+tunnel (tunnel = tn4 at x=Xc)
prob._ensure_built()
tn = feats["tn4"]
gco = tn.V.tabulate_dof_coordinates()[tn._gamma_dofs]
order = np.argsort(-gco[:, 2])                       # top-down
gdofs = tn._gamma_dofs[order]
gz = gco[order, 2]
Vp = prob._rp.V
pc = Vp.tabulate_dof_coordinates()
# host psi dof co-located at each tunnel node (x=XC, y=LY/2, z)
host_dofs = []
for zz in gz:
    hd = np.where((np.abs(pc[:, 0] - XC) < 1e-6) & (np.abs(pc[:, 1] - LY / 2) < 1e-6)
                  & (np.abs(pc[:, 2] - zz) < 1e-6))[0]
    host_dofs.append(int(hd[0]) if hd.size else -1)

storm = STORMS["large"]; rain, dur = storm["rain"], storm["dur"]; t_end = dur + 0.45
rain_c = prob._rain_c
t, dt = 0.0, dur / 40.0
marks = [dur, dur + 0.1, t_end]; mi = 0
print(f"tunnel spans depth {(LZ-gz.max())*1000:.0f}-{(LZ-gz.min())*1000:.0f} mm; water table ~ depth "
      f"{(LZ-0.8)*1000:.0f} mm (psi=0)")
while t < t_end - 1e-12 and mi < len(marks):
    h = min(dt, t_end - t)
    if t < dur - 1e-12 and t + h > dur:
        h = dur - t
    if t + h > marks[mi]:
        h = marks[mi] - t
    rain_c.value = rain if t < dur - 1e-12 else 0.0
    conv, it = prob.step(h)
    if not conv:
        dt *= 0.5
        continue
    t += h
    if t >= marks[mi] - 1e-12:
        Hf = tn.Hf.x.array[gdofs]
        psi = np.array([prob.psi.x.array[d] if d >= 0 else np.nan for d in host_dofs])
        print(f"\n=== t={t:.3f} d  (feed so far {prob.cum_feature_feed:.3f} m3) ===")
        print("  depth[mm]   H_f      psi    H_f-psi   -> exchange")
        for j in range(len(gz)):
            dpsi = Hf[j] - psi[j]
            print(f"  {(LZ-gz[j])*1000:8.1f}  {Hf[j]:+.3f}  {psi[j]:+.3f}   {dpsi:+.3f}    "
                  f"{'DISPERSE (->soil)' if dpsi > 0 else 'drain (<-soil)'}")
        mi += 1
    dt = min(dt * 1.4, t_end / 30.0) if it <= 4 else (dt * 0.7 if it >= 12 else dt)

R_in = rain * prob._top_area * dur
print(f"\nfinal: routed/R={prob.cum_outflow/R_in:.3f}  feed={prob.cum_feature_feed:.3f}  "
      f"net_to_soil={prob.cum_feature_feed - tn.stored_water():.3f}  |bal|={abs(prob.balance()):.1e}")
