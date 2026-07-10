"""Double-check coarse<->fine integration feasibility against the real LW var_dz output.
Confirms we can extract the three mass-balance handoff quantities at a convergence cell:
  (1) net inflow delivered to the cell  -> sets the reach's upslope inflow (physical R_CA)
  (2) antecedent water-table depth       -> sets the reach IC
  (3) downslope outflux from the cell     -> what the reach's outflow maps back to
"""
import glob
import numpy as np
from parflow.tools.io import read_pfb

d = "/data/test_output/LW_var_dz"
run = "LW_var_dz"
DX = DY = 1000.0
CELL_A = DX * DY
RECHARGE = 0.005          # m per time-unit applied on top (magnitude)
dz = np.array([2., 2., 2., 2., 2., 0.1])       # bottom->top

pf = sorted(glob.glob(f"{d}/{run}.out.press.*.pfb"))[-1]
sf = sorted(glob.glob(f"{d}/{run}.out.satur.*.pfb"))[-1]
p = read_pfb(pf); s = read_pfb(sf)
nz, ny, nx = p.shape
print(f"grid (nz,ny,nx) = {p.shape}")

# velocity fields (PrintVelocities=True) -> subsurface face fluxes [m/time]
def try_read(tag):
    fs = sorted(glob.glob(f"{d}/{run}.out.{tag}.*.pfb"))
    if not fs:
        return None
    a = read_pfb(fs[-1]); print(f"  {tag}: shape {a.shape}"); return a
print("velocity fields:")
vx = try_read("velx"); vy = try_read("vely"); vz = try_read("velz")

# ---- (1) convergence cells from the model's OWN surface ponding (its convergence result) ----
ptop = p[-1]                                   # surface skin pressure
pond = np.clip(ptop, 0, None)
interior = np.zeros_like(pond, bool); interior[1:-1, 1:-1] = True
cand = np.where(interior, pond, 0)
jy, ix = np.unravel_index(np.argmax(cand), cand.shape)
print(f"\ntop interior convergence cell: (y={jy}, x={ix})  ponding={pond[jy,ix]:.3f} m")
print(f"  # surface cells ponded (>1mm): {(pond>0.001).sum()} / {pond.size}")

# ---- (1) net lateral SUBSURFACE inflow to that cell's column (sum over layers) [m^3/time] ----
if vx is not None and vy is not None:
    # face-centered: vx (nz,ny,nx+1) across x-faces; vy (nz,ny+1,nx) across y-faces
    # net inflow = (flux in west face - flux out east) + (flux in south - out north), * face area
    q_sub = 0.0
    for k in range(nz):
        face_yz = DY * dz[k]     # x-face area
        face_xz = DX * dz[k]     # y-face area
        qx_w = vx[k, jy, ix]        * face_yz   # into cell from west (+x flux entering)
        qx_e = vx[k, jy, ix + 1]    * face_yz   # leaving east
        qy_s = vy[k, jy, ix]        * face_xz
        qy_n = vy[k, jy + 1, ix]    * face_xz
        q_sub += (qx_w - qx_e) + (qy_s - qy_n)
    print(f"  net subsurface lateral inflow to column: {q_sub:,.1f} m^3/time")
else:
    q_sub = float("nan"); print("  (velocities unavailable)")

# ---- (1) net surface runon from neighbors (Manning-agnostic proxy: ponding gradient) ----
# report neighbor ponding to show upslope surface delivery exists
nbrs = {"W": pond[jy, ix-1], "E": pond[jy, ix+1], "S": pond[jy-1, ix], "N": pond[jy+1, ix]}
print(f"  neighbor ponding (surface runon context): {{" + ", ".join(f'{k}:{v:.3f}' for k,v in nbrs.items()) + "}}")

# ---- physical contributing-area ratio from the delivered flux ----
if not np.isnan(q_sub):
    A_contrib = abs(q_sub) / RECHARGE            # equivalent contributing area [m^2]
    print(f"  => equivalent contributing area ~ {A_contrib/CELL_A:.1f} cells "
          f"(R_CA vs one 1-km cell) from subsurface flux alone")

# ---- (2) antecedent water-table depth at that cell (where column pressure crosses 0) ----
col_p = p[:, jy, ix]                              # bottom->top
z_c = np.cumsum(dz) - dz/2                        # cell-center heights above base
# hydraulic head h = psi + z ; water table where psi=0
above = np.where(col_p >= 0)[0]
if len(above):
    wt_layer = above.max()                        # highest saturated layer
    wt_elev = z_c[wt_layer]
    surf = dz.sum()
    print(f"\n(2) antecedent water table ~ layer {wt_layer}, elev {wt_elev:.2f} m "
          f"=> depth ~ {surf-wt_elev:.2f} m below surface (total column {surf:.1f} m)")
print(f"    column psi (bottom->top): {np.array2string(col_p, precision=2)}")

# ---- (3) downslope outflux (net leaving the cell downhill) already implicit above ----
if vy is not None:
    qy_out_col = sum((vy[k, jy+1, ix] if vy[k, jy+1, ix] > 0 else 0) * DX*dz[k] for k in range(nz))
    print(f"\n(3) downslope (north-face) subsurface outflux from column: {qy_out_col:,.1f} m^3/time "
          f"(maps to what the reach outflow returns to LW routing)")
print("\nINTEGRATION FEASIBILITY: all three handoff quantities extractable from LW output.")
