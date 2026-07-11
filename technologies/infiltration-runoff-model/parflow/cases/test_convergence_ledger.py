"""TDD for convergence_ledger.py -- the convergence-reach mass-balance ledger (H1/H2/H3).
Run: /root/miniforge3/envs/pids-fem/bin/python -m pytest test_convergence_ledger.py -q
(load-bearing analysis: disjoint storage masks, runoff/subsurface split, attributed D_retained)."""
import numpy as np
import convergence_ledger as cl


def _grid(NX=4, NY=4, NZ=4, L=4.0, W=4.0, H=4.0):
    return dict(x=(np.arange(NX) + 0.5) * (L / NX),
                y=(np.arange(NY) + 0.5) * (W / NY),
                dz_scale=np.ones(NZ), dz=H / NZ, H=H, L=L, W=W)


def test_masks_disjoint_exhaustive_and_correct_counts():
    g = _grid()
    feat_box = np.array([1.0, 3.0, 0.0, 4.0, 3.0, 4.0])   # x in [1,3], full y, top layer z in [3,4]
    well_box = np.array([np.nan] * 6)
    Mf, Md, Mr = cl.masks(g, feat_box, well_box, d_deep=1.0)
    # provably DISJOINT (Codex round-2 #4)
    assert not (Mf & Md).any() and not (Mf & Mr).any() and not (Md & Mr).any()
    # provably EXHAUSTIVE
    assert (Mf | Md | Mr).all()
    assert Mf.sum() + Md.sum() + Mr.sum() == Mf.size
    # correct cells: feature = 2 x-cells (1.5,2.5) x 4 y x 1 top layer = 8
    assert Mf.sum() == 8
    # deep soil = layers with z_center < H-1=3 -> k=0,1,2 (3 layers) x 16 = 48, none are feature
    assert Md.sum() == 48
    # rest = top layer non-feature = 16 - 8 = 8
    assert Mr.sum() == 8


def test_masks_feature_and_well_both_included():
    g = _grid()
    feat_box = np.array([1.0, 3.0, 0.0, 4.0, 3.0, 4.0])   # top-layer channel
    well_box = np.array([1.0, 2.0, 0.0, 1.0, 0.0, 4.0])   # a drywell column x[1,2] y[0,1] full depth
    Mf, _, _ = cl.masks(g, feat_box, well_box, d_deep=1.0)
    # well adds its column cells (x=1.5, y=0.5, all 4 z) minus those already in feature (k=3)
    # feature=8; well column = 1x1x4 = 4 cells, of which k=3 overlaps feature -> +3 new
    assert Mf.sum() == 8 + 3


def test_soil_storage_and_pond():
    theta = np.array([[[[0.1]], [[0.2]]], [[[0.15]], [[0.25]]]])   # (t=2, NZ=2, NY=1, NX=1)
    W = cl.soil_storage(theta, np.ones(2), dz=1.0, dx=1.0, dy=1.0)
    assert np.allclose(W, [0.3, 0.4])                              # dz-weighted column water
    press = np.array([[[[0.0]], [[0.05]]], [[[0.0]], [[0.10]]]])   # top layer (index -1) = surface
    assert np.allclose(cl.pond_storage(press, dx=1.0, dy=1.0), [0.05, 0.10])
    # negative surface pressure -> zero ponding (max(psi,0))
    pneg = np.array([[[[0.0]], [[-0.3]]]])
    assert np.allclose(cl.pond_storage(pneg, dx=1.0, dy=1.0), [0.0])


def test_bucket_delta_respects_mask_and_dz():
    theta = np.array([[[[0.1, 0.1]]], [[[0.1, 0.3]]]])            # (t=2, NZ=1, NY=1, NX=2)
    only_c0 = np.array([[[True, False]]])
    only_c1 = np.array([[[False, True]]])
    assert np.isclose(cl.bucket_delta(theta, only_c0, np.ones(1), 1.0, 1.0, 1.0), 0.0)
    assert np.isclose(cl.bucket_delta(theta, only_c1, np.ones(1), 1.0, 1.0, 1.0), 0.2)
    # dz weighting: a 2x-thick layer doubles the volume delta
    assert np.isclose(cl.bucket_delta(theta, only_c1, np.array([2.0]), 1.0, 1.0, 1.0), 0.4)


def test_h2_balance_closes_and_buckets_exhaustive():
    NZ, NY, NX = 2, 1, 2
    th0 = np.full((NZ, NY, NX), 0.1)
    th1 = th0.copy()
    th1[1, 0, 0] += 0.10           # feature cell (top, x0) gains 0.10
    th1[0, 0, 0] += 0.02; th1[0, 0, 1] += 0.02; th1[1, 0, 1] += 0.02
    theta = np.stack([th0, th1])
    press = np.zeros((2, NZ, NY, NX)); press[1, -1, 0, 0] = 0.05     # 0.05 m ponding at top x0
    z = dict(theta=theta, press=press, dz_scale=np.ones(NZ), dz=1.0, dx=1.0, dy=1.0,
             x=np.array([0.5, 1.5]), y=np.array([0.5]),
             L=2.0, W=1.0, H=2.0, feat_box=np.array([0.0, 1.0, 0.0, 1.0, 1.0, 2.0]),
             well_box=np.array([np.nan] * 6), overlandsum=np.zeros((2, 1, NY, NX)),
             rain_schedule=np.array([[0.0, 1.0, 0.01]]))
    b = cl.h2_balance(z, runon_in=0.0, d_deep=1.0)
    assert np.isclose(b["rain"], 0.02)                              # 0.01 * L*W * dur
    assert np.isclose(b["dS_feat"], 0.10) and np.isclose(b["dS_deep"], 0.04)
    assert np.isclose(b["dS_rest"], 0.02) and np.isclose(b["dS_pond"], 0.05)
    # buckets EXACTLY exhaustive of subsurface storage (Codex round-2 #4/5)
    assert np.isclose(b["dS_feat"] + b["dS_deep"] + b["dS_rest"], b["dS_sub"])
    assert np.isclose(b["bucket_resid"], 0.0)
    # H2 identity closes: rain + runon = runoff + subsurf + dS_sub + dS_pond
    assert np.isclose(b["rain"] + b["runon"],
                      b["runoff_out"] + b["subsurf_out"] + b["dS_sub"] + b["dS_pond"])


def test_d_retained_is_feature_minus_baseline_retained_storage():
    base = dict(dS_feat=0.0, dS_deep=1.0)
    feat = dict(dS_feat=0.5, dS_deep=1.4)
    # (0.5 + 1.4) - (0.0 + 1.0) = 0.9 m^3 genuinely retained in feature + deep soil
    assert np.isclose(cl.d_retained(feat, base), 0.9)


def test_runoff_decomposition_accounts_for_all_reduced_runoff():
    base = dict(runoff_out=10.0, subsurf_out=1.0, dS_feat=0.0, dS_deep=1.0, dS_rest=0.5, dS_pond=0.2)
    feat = dict(runoff_out=6.0, subsurf_out=2.0, dS_feat=0.5, dS_deep=2.4, dS_rest=0.6, dS_pond=0.2)
    d = cl.runoff_decomposition(feat, base)
    assert np.isclose(d["dRunoff"], 4.0)                 # runoff cut 10 -> 6
    assert np.isclose(d["d_recharge"], 1.4)              # deep-soil gain (2.4 - 1.0)
    assert np.isclose(d["d_featstore"], 0.5)             # feature-cell gain
    assert np.isclose(d["d_subsurf"], 1.0)               # re-routed to lateral subsurface (NOT retained)
    # every m^3 of reduced runoff is attributed (components + timing residual == dRunoff)
    assert np.isclose(d["d_recharge"] + d["d_featstore"] + d["d_rest"] + d["d_pond"]
                      + d["d_subsurf"] + d["timing_resid"], d["dRunoff"])
