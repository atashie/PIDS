# Arm B: the tight-tolerance featureless dry-clay RC control to 0.9 d (2026-12-15)

**Registration:** `docs/plans/2026-12-14-architecture-comparison-registration.md` §6.1. The reviewer accepted one run on
2026-12-15, with four conditions. **Driver:** `prototype/monolithic/clay_control.py` (`fb8fde4`; the `xcheck` mode `163e8ce`).
**Archive:** `~/parflow-runs/armB/clay_ctl_09/` (keep until the final record).

## 1. Result

| Item | Value |
|---|---|
| `ctl/control.npz` sha256 | `11970c899a7bb63216c4960f7e0663a680f69fa5e028acf1b6f13cc612ae337d` |
| Wall time | 175 s (launched 09:11:08, finished 09:14:03, on AC, under `caffeinate -s -i`; the 30-minute stop was not reached) |
| Chunks / ladder | 188 chunks, 376 native runs. One chunk retried: chunk 173 (t = 0.6 d, the first chunk after rain) failed rungs 0 and 1 and completed on rung 2 ("tol 1e-5", that is ResidualTol 1e-8 at factor 1e-3). No caught abort, no dump retry |
| At 0.9 d | rain 3.6000 m³, `lane_all` 1.99402 m³, soil ΔS 1.60608 m³ |
| Books, ParFlow's ledger term `resid` (specific storage left out; the term W4b's gates used) | worst +0.1316 % of rain, at t = 0.003472 d (the first chunk only); after the first chunk ≤ 0.0880 %; after 0.6 d ≤ 0.0031 %; at 0.9 d −0.0027 % |
| Books with specific storage (`resid_ss`) | worst −0.0160 % of rain, at 0.9 d |

The first chunk's `resid` is 2.742e-5 m³ against 0.020832 m³ of rain. The specific-storage gain in that chunk is 2.799e-5 m³.
With it, the first chunk closes to −0.0027 %. A3_ctl has the same +0.1316 % in its first chunk.

**Condition 4 (usable after rain only if its books stay within 0.1 % of rain).** On `resid` it is a miss at one time, the
first chunk (+0.1316 %), and the cause is the specific-storage term that `resid` leaves out. On `resid_ss` and after rain it
passes (≤ 0.016 %; ≤ 0.0031 % after 0.6 d). The reviewer decides.

## 2. Construction as run

- `w4b_ladder.box("rc", "clay", 0.25, sumps=False, liner=True)`, IC `("const", -150.0)`, rain SINGLE (0.5 m/d on [0, 0.6) d).
- `run_control(..., host_tol_factor=1e-3, host_max_step_frac=0.03125, host_restart_split=2, host_abort_rung=True)`: the
  kwargs of `W4b3e_A3.json` call.kw.
- The chunk times (189 values) are in `clay_ctl_09_launch.json` (sha256 `271b0231…f2847d`). They are DT_STORM = 0.003472 d
  from 0, a short chunk of 0.002816 d onto the 0.6 d switch, then DT_REC = 0.020833 d, and a last chunk of 0.008338 d onto
  0.9 d. Git head at launch `fb8fde4`, prototype clean.

## 3. Cross-check against A3_ctl (condition 3)

| Read | lane_all, % of rain | soil ΔS, % of rain |
|---|---|---|
| 51 exactly common times (0 to 0.1146 d) | worst +0.0007 | worst −0.0007 |
| The new control interpolated to all 190 A3_ctl times (0 to 0.437 d) | worst +0.0136 (t 0.1128 d); at 0.437 d +0.00004 | worst −0.0131 (t 0.1128 d); at 0.437 d +0.0037 |

The interpolated row includes the error of linear interpolation over one chunk. So the chunk grid moves the control by
at most 0.014 % of rain. That is small against the 0.5 % bar, and the bar can be read on either control.

## 4. The October control (informative row of §6.1)

`w4b2/V4_rc_clay_dry_L1_ctl/control.npz` (sha256 `a17e23c4…f8bb2aa`, tol 1e-6), interpolated to this control's times:
`lane_all` worst +0.70 % of rain (t 0.128 d), +0.23 % at 0.9 d; soil ΔS worst +2.08 % (t 0.003472 d), +0.39 % at 0.9 d.
At the 1e-6 tolerance the October control differs from the 1e-9 control by more than the 0.5 % bar. It is not a usable
reference at that bar, also not as a check.

Files: `clay_ctl_09_report.json` (sha256 `f68173b652f142ae6f5d7988114f6a57c1b700386ff1863efb56b26677b7b8ea`), `clay_ctl_09_xcheck.json` (sha256 `8121a3f135a8fc675b338cb69a7859bd2a284c38193f7e44defedc4223ded038`).
