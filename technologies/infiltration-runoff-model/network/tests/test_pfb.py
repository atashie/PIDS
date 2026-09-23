"""pfb gate: pure-numpy ParFlow binary round trip (pre-registration W3 §2)."""
import numpy as np

from pids_network.sidecar.pfb import read_pfb, write_pfb


def test_round_trip_exact(tmp_path):
    rng = np.random.default_rng(1)
    arr = rng.standard_normal((3, 4, 5))            # (nz, ny, nx)
    p = str(tmp_path / "f.pfb")
    write_pfb(p, arr, dx=0.5, dy=0.25, dz=0.1, x0=1.0, y0=2.0, z0=3.0)
    back, hdr = read_pfb(p)
    assert back.shape == (3, 4, 5) and np.array_equal(back, arr)
    assert hdr["nx"] == 5 and hdr["ny"] == 4 and hdr["nz"] == 3
    assert hdr["dx"] == 0.5 and hdr["dy"] == 0.25 and hdr["dz"] == 0.1
    assert (hdr["x0"], hdr["y0"], hdr["z0"]) == (1.0, 2.0, 3.0)
    assert hdr["n_subgrids"] == 1


def test_layout_is_z_major_big_endian(tmp_path):
    arr = np.arange(2 * 3 * 4, dtype=float).reshape(2, 3, 4)
    p = str(tmp_path / "g.pfb")
    write_pfb(p, arr, dx=1, dy=1, dz=1)
    raw = open(p, "rb").read()
    # header: 3 doubles + 3 ints + 3 doubles + 1 int = 24+12+24+4 = 64 bytes; subgrid header 9 ints = 36
    data = np.frombuffer(raw[64 + 36:], dtype=">f8")
    assert np.array_equal(data, arr.ravel(order="C"))   # k outermost, then j, then i
