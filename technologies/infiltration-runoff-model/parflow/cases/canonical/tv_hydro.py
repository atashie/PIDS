"""Reproduce the canonical tilted-V outflow hydrograph from ParFlow output.
Surface storage S(t) = sum(max(press_top,0))*cell_area; Manning outlet flux at the low boundary.
Verifies (a) rise->peak->recession and (b) OverlandFlow ~ OverlandKinematic (the deck's own claim)."""
import numpy as np
from parflow.tools.io import read_pfb

DX = DY = 10.0
N = 3.0e-6          # Mannings
runs = ["TiltedV_Overland", "TiltedV_OverlandKin"]
base = "/data/test_output"

def series(run):
    d = f"{base}/{run}"
    S, Q = [], []
    hfields = []
    for i in range(11):
        ts = str(i).rjust(5, "0")
        p = read_pfb(f"{d}/{run}.out.press.{ts}.pfb")  # (nz, ny, nx)
        top = p[-1]                                      # surface layer
        h = np.clip(top, 0.0, None)                      # ponding depth [m]
        S.append(float(h.sum() * DX * DY))
        # down-valley outflow across the low boundary row (slope_y = 0.01), Manning KWE
        # convention-agnostic: take whichever y-edge row carries the ponding
        row0, rowN = h[0, :], h[-1, :]
        outrow = row0 if row0.sum() >= rowN.sum() else rowN
        q = (np.sqrt(0.01) / N) * DX * np.power(outrow, 5.0 / 3.0)
        Q.append(float(q.sum()))
        hfields.append(h)
    return np.array(S), np.array(Q), hfields

out = {}
for run in runs:
    S, Q, hf = series(run)
    out[run] = (S, Q, hf)
    print(f"=== {run} ===")
    print("  storage S(t) [m^3]:", np.array2string(S, precision=4, suppress_small=True))
    print("  outflow Q(t) [m^3/h]:", np.array2string(Q, precision=3, suppress_small=True))
    print(f"  S peak {S.max():.4f} @ step {S.argmax()};  Q peak {Q.max():.3f} @ step {Q.argmax()}")

# formulation agreement (the deck's stated verification)
So, Qo, _ = out["TiltedV_Overland"]
Sk, Qk, _ = out["TiltedV_OverlandKin"]
den = np.maximum(np.abs(So), 1e-9)
print("=== formulation agreement (Overland vs OverlandKin) ===")
print(f"  max |dS|/S = {np.max(np.abs(Sk - So) / den) * 100:.3f}%   max |Q_kin - Q_orig| = {np.max(np.abs(Qk - Qo)):.4f} m^3/h")

# V-shape sanity: at S peak, the central channel column (x=20-30 -> ix 2) should hold the ridge of water
_, _, hf = out["TiltedV_OverlandKin"]
hpk = hf[int(Sk.argmax())]
print("=== ponding field at peak (rows=y, cols=x), OverlandKin ===")
print(np.array2string(hpk, precision=4, suppress_small=True))
print("  column sums over y (x-profile):", np.array2string(hpk.sum(axis=0), precision=4))
