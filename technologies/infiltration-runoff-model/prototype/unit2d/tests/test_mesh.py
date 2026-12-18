"""The mesh families (registration 5df0baf §2.2 item 2, §2.3)."""
import numpy as np
import pytest

import mesh as ms

LEVELS = [("F", k) for k in range(4)] + [("G", k) for k in range(3)]


def _on(lines, v):
    return np.any(np.abs(np.asarray(lines) - v) < 1e-12)


@pytest.mark.parametrize("fam,k", LEVELS)
def test_required_lines_on_every_level(fam, k):
    m = ms.family(fam, k)
    for i in range(17):
        assert _on(m.xe, i * 0.0625)
    assert _on(m.xe, 0.5) and _on(m.ze, 2.6875) and _on(m.ze, 3.0) and _on(m.ze, 0.0)
    assert m.xe[0] == 0.0 and abs(m.xe[-1] - 1.0) < 1e-12 and abs(m.ze[-1] - 3.0) < 1e-12
    assert np.all(m.dx > 0) and np.all(m.dz > 0)


@pytest.mark.parametrize("fam,top", [("F", 2), ("G", 1)])
def test_each_level_halves_every_cell(fam, top):
    for k in range(top + 1):
        a, b = ms.family(fam, k), ms.family(fam, k + 1)
        assert np.allclose(b.dx.reshape(-1, 2).sum(axis=1), a.dx) and np.allclose(b.dx[0::2], b.dx[1::2])
        assert np.allclose(b.dz.reshape(-1, 2).sum(axis=1), a.dz) and np.allclose(b.dz[0::2], b.dz[1::2])


def test_cell_counts_and_grading():
    f0, g0 = ms.family("F", 0), ms.family("G", 0)
    assert (f0.nx, f0.nz) == (21, 33) and (g0.nx, g0.nz) == (32, 53)
    assert ms.family("F", 3).ncell == 168 * 264
    assert f0.dz[-1] == pytest.approx(1 / 64) and g0.dz[-1] == pytest.approx(1 / 32)       # top cells
    assert f0.dx[0] == pytest.approx(1 / 64)                                                # graded toward x = 0
    i = np.searchsorted(f0.xe, 0.375)
    assert f0.dx[i - 1] == pytest.approx(1 / 64) and f0.dx[i] == pytest.approx(1 / 64)      # and toward the fill's walls
    assert np.allclose(g0.dx, 1 / 32)                                                       # G: no grading in x


@pytest.mark.parametrize("m", [ms.family("F", 0), ms.family("G", 1), ms.uniform(1, 1), ms.uniform(4, 1), ms.uniform(1, 4)])
def test_fill_bins_regions_and_base_cells(m):
    fill = m.fill_mask()
    area = (m.dx[None, :] * m.dz[:, None])[fill].sum()
    assert area == pytest.approx(0.25 * 0.3125)
    assert np.all(m.xc[m.fill_cols()] > 0.375) and np.all(m.xc[m.fill_cols()] < 0.625)
    j0 = m.fill_layers()[0]
    assert m.ze[j0] == pytest.approx(2.6875)
    il, ir = m.base_center_cols()
    assert m.xe[il + 1] == pytest.approx(0.5) and m.xe[ir] == pytest.approx(0.5)
    b = m.bin_of_col()
    assert b.min() == 0 and b.max() == 15 and np.all(np.diff(b) >= 0)
    for k in range(16):
        assert m.dx[b == k].sum() == pytest.approx(0.0625)
    R = m.region_masks()
    assert list(R) == ["up", "channel", "down", "below"]
    assert np.all(sum(v.astype(int) for v in R.values()) == 1)
    assert np.array_equal(R["channel"], fill)


def test_uniform_is_parflows_grid():
    m = ms.uniform(2, 2)
    assert (m.nx, m.nz) == (32, 96) and np.allclose(m.dx, 0.03125) and np.allclose(m.dz, 0.03125)
