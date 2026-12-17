"""(c) The spill hypothesis, from the per-piece drain records (m49_pieces) of G4 (W4b-3e A3) and the G3-flag baseline. Read-only.
Per piece and sump cell: W_start_m (pond at the piece start), request_m_d (the capped request), drain_m_d, spill_m_d; area 0.05 m^2."""
import os, json, sys
import numpy as np
AREA = 0.25 * 0.2
def load(d):
    z = np.load(os.path.expanduser(f"~/parflow-runs/{d}/coupled.npz"), allow_pickle=True)
    t = np.asarray(z["times"], float); P = json.loads(str(z["m49_pieces"])); f = np.asarray(z["fb_flag"]); sp = np.asarray(z["spill"], float)
    return t, P, f, sp
def piece_table(d, t0, t1, show=True):
    t, P, f, sp = load(d)
    tot = dict(W=0.0, spill=0.0, drain=0.0, capped=0, pieces=0, spill_uncapped_prev=0.0)
    for c, rec in enumerate(P):
        te = t[c + 1]
        if not (t0 < te <= t1): continue
        cap = np.asarray(rec["cap_m_d"], float); line = []
        chunk_spill = 0.0
        for pc in rec["pieces"]:
            dd = pc["d"]; W = np.asarray(pc["W_start_m"], float); req = np.asarray(pc["request_m_d"], float)
            dr = np.asarray(pc["drain_m_d"], float); spl = np.asarray(pc["spill_m_d"], float)
            capped = (req * dd < W * (1 - 1e-9))
            v_spill = float((spl * dd).sum() * AREA); chunk_spill += v_spill
            tot["W"] += float(W.sum() * AREA); tot["spill"] += v_spill; tot["drain"] += float((dr * dd).sum() * AREA)
            tot["capped"] += int(capped.sum()); tot["pieces"] += 1
            line.append(f"d {dd:.6f} W {1000*W.sum()*AREA:6.2f}L capped {int(capped.sum()):2d}/19 spill {1000*v_spill:5.2f}L drain {1000*(dr*dd).sum()*AREA:5.2f}L")
        if show:
            print(f"  chunk end {te:.5f} len {(te - t[c]):.6f} flag {int(f[c+1])} archived spill {1000*sp[c+1]:5.2f}L | " + " || ".join(line))
    return tot
for name, d in (("G4", "w4b3e/A3"), ("G3b", "armA_baseline/C1")):
    print("==", name, "chunks ending in (0.295, 0.3125]")
    piece_table(d, 0.295, 0.3125)
for name, d in (("G4", "w4b3e/A3"), ("G3b", "armA_baseline/C1")):
    tt = piece_table(d, 0.30, 0.4377, show=False)
    print(f"== {name} (0.30, 0.4377]: pieces {tt['pieces']}, capped cell-pieces {tt['capped']}, sum W_start {tt['W']:.4f} m3, drain {tt['drain']:.4f}, spill {tt['spill']:.4f}")

# the transitions: pieces that follow a piece at least 1.9 times longer, and the spill in them
for name, d in (("G4", "w4b3e/A3"), ("G3b", "armA_baseline/C1")):
    t, P, f, sp = load(d)
    prev = None; s_after = s_other = 0.0; n = 0; capped = []
    for c, rec in enumerate(P):
        te = t[c + 1]
        for pc in rec["pieces"]:
            dd = pc["d"]; v = float((np.asarray(pc["spill_m_d"], float) * dd).sum() * AREA)
            if 0.30 < te <= 0.4377:
                if prev is not None and prev > 1.9 * dd:
                    s_after += v; n += 1
                    capped.append(int((np.asarray(pc["request_m_d"], float) * dd < np.asarray(pc["W_start_m"], float) * (1 - 1e-9)).sum()))
                else:
                    s_other += v
            prev = dd
    print(f"{name}: transitions {n}, spill in them {1000*s_after:.1f} L, capped cells in them min {min(capped) if capped else None} max {max(capped) if capped else None}; other pieces {1000*s_other:.1f} L")

# the earlier note (G4 against the baseline): cumulative spill and edge outflow on a common grid, and the spill by chunk length
A = np.load(os.path.expanduser("~/parflow-runs/w4b3e/A3/coupled.npz"), allow_pickle=True); B = np.load(os.path.expanduser("~/parflow-runs/armA_baseline/C1/coupled.npz"), allow_pickle=True)
ta, tb = np.asarray(A["times"], float), np.asarray(B["times"], float)
ca, cb = np.cumsum(np.asarray(A["spill"], float)), np.cumsum(np.asarray(B["spill"], float))
ea, eb = np.asarray(A["lane_all"][1], float), np.asarray(B["lane_all"][1], float)
for T in (0.11, 0.20, 0.30, 0.31, 0.32, 0.35, 0.40, 0.437363):
    print(f"t {T:.4f}: spill G4 {np.interp(T, ta, ca):.4f} baseline {np.interp(T, tb, cb):.4f} diff {1000*(np.interp(T, ta, ca) - np.interp(T, tb, cb)):+.2f} L | "
          f"edge diff {1000*(np.interp(T, ta, ea) - np.interp(T, tb, eb)):+.2f} L")
for name, z in (("G4", A), ("baseline", B)):
    t = np.asarray(z["times"], float); s_ = np.asarray(z["spill"], float); fl = np.asarray(z["fb_flag"]); dt = np.diff(t)
    m = (t[1:] > 0.30) & (t[1:] <= 0.4377); L = np.round(dt[m] / 0.0029630, 2); sp_ = s_[1:][m]
    groups = {"quarter": (L < 0.3), "half": (L >= 0.3) & (L < 0.7), "full": (L >= 0.7)}
    print(f"{name}: chunks {int(m.sum())}, flagged {int(fl[1:][m].sum())}, spill {1000*sp_.sum():.1f} L;",
          {k: (int(g.sum()), round(1000 * sp_[g].sum(), 1)) for k, g in groups.items()})
