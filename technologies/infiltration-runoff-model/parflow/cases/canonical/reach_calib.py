"""Disambiguate the injected runon volume (calibrate r) from the reach npz balance."""
import numpy as np

S = "/data/summaries/"
base = np.load(S + "trench_clay_base_sy0.05_h10_g20x30x16.npz")          # rain-only
ro = np.load(S + "trench_clay_base_sy0.05_h10_ro40_g20x30x16.npz")       # + runon (PF_RUNON=40)

def bal(z, label):
    dx, dy = float(z["dx"]), float(z["dy"]); dz = float(z["dz"])
    dzs = z["dz_scale"]; th = z["theta"]; pr = z["press"]
    area = dx * dy
    Wsoil = (th.sum(axis=(2, 3)) * dzs[None, :]).sum(axis=1) * (area * dz)
    pond = np.clip(pr[:, -1, :, :], 0, None).sum(axis=(1, 2)) * area
    dSoil = Wsoil[-1] - Wsoil[0]; dPond = pond[-1] - pond[0]
    # rain volume
    L = float(z["L"]); W = float(z["W"]); top_area = L * W
    rain = 0.0
    for t0, t1, rr in z["rain_schedule"]:
        rain += rr * top_area * (t1 - t0)
    # overland outflow (overlandsum = per-cell cumulative overland outflow [m^3])
    osum = z["overlandsum"]
    os_last = float(np.asarray(osum[-1]).sum()); os_first = float(np.asarray(osum[0]).sum())
    print(f"{label}: rain={rain:.1f}  dSoil={dSoil:.1f}  dPond={dPond:.2f}  "
          f"overlandsum[last].sum={os_last:.1f} (first={os_first:.1f})  runon_meta={float(z['runon']) if 'runon' in z else 'n/a'}")
    return rain, dSoil, dPond

bal(base, "rain-only ")
r_ro, dS_ro, dP_ro = bal(ro, "base+runon")

# analytical injected: PF_RUNON * V_inlet * storm_dur, V_inlet = inlet cells' volume
z = ro
dx, dy, dz = float(z["dx"]), float(z["dy"]), float(z["dz"])
dzs = z["dz_scale"]; NZ, NY, NX = z["theta"].shape[1:]
zc = np.cumsum(dzs * dz) - dzs * dz / 2.0
ib = z["inlet_box"]; RUNON = float(z["runon"]); storm_dur = float(z["storm_dur"])
izc = np.flatnonzero((zc >= ib[4] - 1e-9) & (zc <= ib[5] + 1e-9))
n_yrows = int(round((ib[3] - ib[2]) / dy))
V_inlet = len(izc) * n_yrows * NX * (dx * dy * dz)   # bulk cell volume in the inlet box
inj_analytic = RUNON * V_inlet * storm_dur
print(f"\ninlet: z-cells {list(izc)}  y-rows {n_yrows}  x-cells {NX}  V_inlet={V_inlet:.2f} m^3")
print(f"analytical injected (RUNON*V_inlet*storm_dur) = {RUNON}*{V_inlet:.1f}*{storm_dur} = {inj_analytic:.1f} m^3")
# balance-implied injected = dSoil + dPond + overland_out - rain
osum = np.asarray(z["overlandsum"]); ovl_out = float(osum[-1].sum())
inj_balance = dS_ro + dP_ro + ovl_out - r_ro
print(f"balance-implied injected (dSoil+dPond+overland_out - rain) = {dS_ro:.1f}+{dP_ro:.2f}+{ovl_out:.1f}-{r_ro:.1f} = {inj_balance:.1f} m^3")
print(f"\n=> injected ~ {inj_analytic:.0f} m^3 (analytic) ; r = injected/rain = {inj_analytic/r_ro:.2f}x reach rain")
print(f"   for target r=5 -> PF_RUNON = {40 * 5 * r_ro / inj_analytic:.0f}  (scales linearly)")
