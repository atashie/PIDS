"""Physical reproduction check for LW_var_dz: confirm a sensible Little Washita drainage state."""
import glob, os
import numpy as np
from parflow.tools.io import read_pfb

d = "/data/test_output/LW_var_dz"
run = "LW_var_dz"
DX = DY = 1000.0
POR = 0.25
dz = np.array([2., 2., 2., 2., 2., 0.1])          # bottom->top, var-dz (scale*DZ)
cellvol = (DX * DY * dz)[:, None, None]            # (nz,1,1)

press_files = sorted(glob.glob(f"{d}/{run}.out.press.*.pfb"))
satur_files = sorted(glob.glob(f"{d}/{run}.out.satur.*.pfb"))
print(f"press dumps: {len(press_files)}   satur dumps: {len(satur_files)}")

# slopes -> outlet location (steepest descent sink); read the distributed slope pfb
sx = read_pfb(f"{d}/lw.1km.slope_x.10x.pfb")[0]
sy = read_pfb(f"{d}/lw.1km.slope_y.10x.pfb")[0]
print(f"slope_x range [{sx.min():.4f},{sx.max():.4f}]  slope_y range [{sy.min():.4f},{sy.max():.4f}]  grid={sx.shape}")

def storage(sat):
    return float((sat * POR * cellvol).sum())    # subsurface water volume [m^3]

print(f"{'step':>6} {'sub_stor_m3':>14} {'surf_pond_m3':>14} {'sat_top_max':>12} {'p_top_max_m':>12}")
for pf, sf in zip(press_files, satur_files):
    ts = pf.split(".")[-2]
    p = read_pfb(pf)            # (nz,ny,nx)
    s = read_pfb(sf)
    ptop = p[-1]               # surface skin layer
    pond = np.clip(ptop, 0, None)
    print(f"{ts:>6} {storage(s):>14.1f} {float(pond.sum()*DX*DY):>14.1f} {float(s[-1].max()):>12.4f} {float(ptop.max()):>12.4f}")

# final-state vertical structure at the wettest surface column (a stream/outlet cell)
slast = read_pfb(satur_files[-1])
plast = read_pfb(press_files[-1])
jy, ix = np.unravel_index(np.argmax(plast[-1]), plast[-1].shape)
print(f"\nwettest surface cell (y={jy},x={ix}) final vertical profile (bottom->top):")
print("  saturation:", np.array2string(slast[:, jy, ix], precision=3))
print("  pressure  :", np.array2string(plast[:, jy, ix], precision=3))
print(f"\ndomain saturation final: min {slast.min():.3f}  max {slast.max():.3f}  mean {slast.mean():.3f}")
print(f"cells at/near saturation (sat>0.99): {(slast > 0.99).sum()} / {slast.size}")
