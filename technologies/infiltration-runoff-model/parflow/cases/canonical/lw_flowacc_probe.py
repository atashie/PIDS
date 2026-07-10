"""Extract contributing area by flow-accumulation on the real LW slopes -> sets the reach's
upslope-inflow magnitude physically. Convention self-calibrated against LW's own ponding network."""
import glob
import numpy as np
from parflow.tools.io import read_pfb

d = "/data/test_output/LW_var_dz"; run = "LW_var_dz"
DX = DY = 1000.0; CELL_A = DX * DY
sx = read_pfb(f"{d}/lw.1km.slope_x.10x.pfb")[0]   # (ny,nx)
sy = read_pfb(f"{d}/lw.1km.slope_y.10x.pfb")[0]
ny, nx = sx.shape
p = read_pfb(sorted(glob.glob(f"{d}/{run}.out.press.*.pfb"))[-1])
pond = np.clip(p[-1], 0, None)                     # LW's own convergence network (ground truth)

def accumulate(sign):
    # receiver = downhill neighbor (D4): larger |slope| axis wins; sign flips the convention
    recv = -np.ones((ny, nx, 2), int)
    for j in range(ny):
        for i in range(nx):
            gx, gy = sx[j, i], sy[j, i]
            if abs(gx) >= abs(gy):
                di, dj = (int(np.sign(gx)) * sign, 0)
            else:
                di, dj = (0, int(np.sign(gy)) * sign)
            ni, nj = i + di, j + dj
            if 0 <= ni < nx and 0 <= nj < ny and (di or dj):
                recv[j, i] = (nj, ni)
    acc = np.ones((ny, nx))
    for _ in range(nx + ny):                        # relax accumulation downstream
        new = np.ones((ny, nx))
        for j in range(ny):
            for i in range(nx):
                rj, ri = recv[j, i]
                if rj >= 0:
                    new[rj, ri] += acc[j, i]
        if np.allclose(new, acc):
            break
        acc = new
    return acc

# pick the sign convention whose high-accumulation cells best match LW's ponding network
best = None
for sign in (+1, -1):
    acc = accumulate(sign)
    corr = np.corrcoef(np.log1p(acc).ravel(), pond.ravel())[0, 1]
    print(f"convention sign={sign:+d}: corr(log-accum, ponding) = {corr:.3f}  max_accum={acc.max():.0f} cells")
    if best is None or corr > best[0]:
        best = (corr, sign, acc)
corr, sign, acc = best
print(f"\nchosen convention sign={sign:+d} (corr {corr:.3f})")

# convergence cell = the interior ponded cell with the largest contributing area
interior = np.zeros_like(pond, bool); interior[1:-1, 1:-1] = True
score = np.where(interior & (pond > 0.05), acc, 0)
jy, ix = np.unravel_index(np.argmax(score), score.shape)
A_cells = acc[jy, ix]
print(f"representative convergence cell (y={jy}, x={ix}): contributing area ~ {A_cells:.0f} cells "
      f"= {A_cells*CELL_A/1e6:.1f} km^2  (ponding {pond[jy,ix]:.2f} m)")
print(f"accumulation percentiles [50,90,99,max]: "
      f"{np.percentile(acc,50):.0f}, {np.percentile(acc,90):.0f}, {np.percentile(acc,99):.0f}, {acc.max():.0f}")
print("\nCONTRIBUTING AREA extractable -> physical upslope-inflow magnitude for the reach.")
