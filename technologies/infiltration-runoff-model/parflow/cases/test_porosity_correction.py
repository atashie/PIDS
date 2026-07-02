"""Tests for the feature-zone porosity correction (the E1-verification finding, 2026-07-02).

v1 npzs saved theta = matrix_theta_s * S EVERYWHERE -- inside the fill (porosity 0.43 vs clay
0.459) that overstates trench storage by ~(0.459-0.43)*dS*V ~ 1 pp of the runoff delta.
``corrected_theta`` rescales in-box theta by feat_porosity/matrix_porosity for legacy npzs;
npzs written by the fixed deck carry ``theta_percell=True`` and are passed through untouched.

Run (WSL): /root/miniforge3/envs/pids-fem/bin/python -m pytest test_porosity_correction.py -q
"""
import numpy as np
import feature_analysis as fa


def test_corrected_theta_rescales_inside_box_legacy():
    npz = dict(theta=np.full((1, 1, 1, 2), 0.459), feature_on=np.array(True),
               porosity=np.array(0.459), feat_box=np.array([0.5, 1.0, 0.0, 1.0, 0.0, 1.0]),
               x=np.array([0.25, 0.75]), y=np.array([0.5]), z=np.array([0.5]))
    th = fa.corrected_theta(npz)
    assert np.isclose(th[0, 0, 0, 1], 0.43)       # in-box: rescaled to the fill porosity (legacy default)
    assert np.isclose(th[0, 0, 0, 0], 0.459)      # matrix: untouched
    assert np.isclose(np.asarray(npz["theta"])[0, 0, 0, 1], 0.459)   # input not mutated


def test_corrected_theta_noop_for_baseline_and_percell():
    base = dict(theta=np.full((1, 1, 1, 2), 0.459), feature_on=np.array(False))
    assert np.allclose(fa.corrected_theta(base), 0.459)
    new = dict(theta=np.full((1, 1, 1, 2), 0.43), feature_on=np.array(True),
               theta_percell=np.array(True))
    assert np.allclose(fa.corrected_theta(new), 0.43)


def test_corrected_theta_uses_feat_porosity_metadata_when_present():
    npz = dict(theta=np.full((1, 1, 1, 1), 0.459), feature_on=np.array(True),
               porosity=np.array(0.459), feat_porosity=np.array(0.40),
               feat_box=np.array([0.0, 1.0, 0.0, 1.0, 0.0, 1.0]),
               x=np.array([0.5]), y=np.array([0.5]), z=np.array([0.5]))
    assert np.isclose(fa.corrected_theta(npz)[0, 0, 0, 0], 0.40)


def test_analyze_run_applies_the_correction():
    # 1x1x2 grid; the in-box column wets from S=0.1 to S=1.0; no ponding, no overland.
    # RAW dW_soil = 0.459*(1-0.1) = 0.4131; CORRECTED = 0.43*(1-0.1) = 0.387.
    theta = np.zeros((2, 1, 1, 2))
    theta[:, :, :, 0] = 0.459 * 0.8                      # matrix column static
    theta[0, :, :, 1] = 0.459 * 0.1
    theta[1, :, :, 1] = 0.459 * 1.0
    press = np.full((2, 1, 1, 2), -1.0)                  # never ponded
    npz = dict(times=np.array([0.0, 1.0]), press=press, theta=theta,
               dx=np.array(1.0), dy=np.array(1.0), dz=np.array(1.0),
               rate=np.array(0.5), storm_dur=np.array(1.0),
               slope_y=np.array(0.02), n_man=np.array(0.05),
               feature_on=np.array(True), nogw=np.array(True),
               trench_w=np.array(1.0), setback_cells=np.array(0),
               porosity=np.array(0.459),
               feat_box=np.array([1.0, 2.0, 0.0, 1.0, 0.0, 1.0]),
               x=np.array([0.5, 1.5]), y=np.array([0.5]), z=np.array([0.5]))
    s = fa.analyze_run(npz)
    assert np.isclose(s["soil_storage_change"], 0.43 * 0.9)
    assert np.isclose(s["total_out"], 0.5 * 2.0 * 1.0 - 0.43 * 0.9)
