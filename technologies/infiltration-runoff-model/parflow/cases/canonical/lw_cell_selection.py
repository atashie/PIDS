"""Lock the PRE-REGISTERED LW convergence-cell selection (plan section 10): the interior ponded
cells nearest the 50th and 90th percentiles of contributing area. Reports cell, contributing area,
and W_eff (the incoming flow width) for the H1 runon handoff. Selection is topographic (from the
var_dz run) -> stable; Q_head magnitude comes later from the LW-storm run."""
import glob
import numpy as np
from parflow.tools.io import read_pfb

d = "/data/test_output/LW_var_dz"; run = "LW_var_dz"
DX = DY = 1000.0; CELL_A = DX * DY
sx = read_pfb(f"{d}/lw.1km.slope_x.10x.pfb")[0]
sy = read_pfb(f"{d}/lw.1km.slope_y.10x.pfb")[0]
ny, nx = sx.shape
pond = np.clip(read_pfb(sorted(glob.glob(f"{d}/{run}.out.press.*.pfb"))[-1])[-1], 0, None)

# flow-accumulation (validated convention sign=-1, corr 0.76 vs ponding)
def accumulate(sign=-1):
    recv = -np.ones((ny, nx, 2), int)
    n_into = np.zeros((ny, nx), int)                 # count of cells draining directly IN (for W_eff)
    for j in range(ny):
        for i in range(nx):
            gx, gy = sx[j, i], sy[j, i]
            di, dj = ((int(np.sign(gx)) * sign, 0) if abs(gx) >= abs(gy)
                      else (0, int(np.sign(gy)) * sign))
            ni, nj = i + di, j + dj
            if 0 <= ni < nx and 0 <= nj < ny and (di or dj):
                recv[j, i] = (nj, ni)
    acc = np.ones((ny, nx))
    for _ in range(nx + ny):
        new = np.ones((ny, nx))
        for j in range(ny):
            for i in range(nx):
                rj, ri = recv[j, i]
                if rj >= 0:
                    new[rj, ri] += acc[j, i]
        if np.allclose(new, acc):
            break
        acc = new
    for j in range(ny):
        for i in range(nx):
            rj, ri = recv[j, i]
            if rj >= 0:
                n_into[rj, ri] += 1
    return acc, n_into

acc, n_into = accumulate()
interior = np.zeros_like(pond, bool); interior[1:-1, 1:-1] = True
mask = interior & (pond > 0.05)                       # ponded interior convergence cells
vals = acc[mask]
print(f"ponded interior convergence cells: {mask.sum()}   contributing-area cells: "
      f"min {vals.min():.0f}, median {np.median(vals):.0f}, 90th {np.percentile(vals,90):.0f}, max {vals.max():.0f}")

for q in (50, 90):
    target = np.percentile(vals, q)
    # the ponded interior cell whose contributing area is nearest the q-th percentile
    cand = np.where(mask, np.abs(acc - target), np.inf)
    jy, ix = np.unravel_index(np.argmin(cand), cand.shape)
    A = acc[jy, ix]
    W_eff = max(n_into[jy, ix], 1) * DX               # incoming flow width ~ (#cells draining in) x DX
    print(f"  q{q}: cell (y={jy}, x={ix})  A_contrib = {A:.0f} cells = {A*CELL_A/1e6:.1f} km^2  "
          f"ponding {pond[jy,ix]:.2f} m  cells_draining_in {n_into[jy,ix]}  W_eff ~ {W_eff:.0f} m")
print("\nPRE-REGISTERED LW cells locked (plan section 10). Q_head(t) magnitude from the LW-storm run next.")
