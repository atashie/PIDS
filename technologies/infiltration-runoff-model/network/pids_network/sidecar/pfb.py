"""ParFlow binary (.pfb) reader/writer in pure numpy. Layout (all big-endian): header X Y Z (f8),
NX NY NZ (i4), DX DY DZ (f8), n_subgrids (i4); per subgrid ix iy iz nx ny nz rx ry rz (i4) then
nx*ny*nz f8 with k (z) outermost, then j (y), then i (x). Arrays are returned as [z, y, x], like
parflow.tools.io.read_pfb. UNVERIFIED against pftools on this machine (W3 container check #1)."""
import numpy as np


def write_pfb(path, arr, dx, dy, dz, x0=0.0, y0=0.0, z0=0.0):
    arr = np.ascontiguousarray(np.asarray(arr, dtype=float))
    if arr.ndim != 3:
        raise ValueError("array must be (nz, ny, nx)")
    nz, ny, nx = arr.shape
    with open(path, "wb") as f:
        f.write(np.array([x0, y0, z0], dtype=">f8").tobytes())
        f.write(np.array([nx, ny, nz], dtype=">i4").tobytes())
        f.write(np.array([dx, dy, dz], dtype=">f8").tobytes())
        f.write(np.array([1], dtype=">i4").tobytes())
        f.write(np.array([0, 0, 0, nx, ny, nz, 0, 0, 0], dtype=">i4").tobytes())
        f.write(arr.astype(">f8").tobytes(order="C"))
    return path


def read_pfb(path):
    with open(path, "rb") as f:
        raw = f.read()
    off = 0
    x0, y0, z0 = np.frombuffer(raw, dtype=">f8", count=3, offset=off); off += 24
    nx, ny, nz = (int(v) for v in np.frombuffer(raw, dtype=">i4", count=3, offset=off)); off += 12
    dx, dy, dz = np.frombuffer(raw, dtype=">f8", count=3, offset=off); off += 24
    nsub = int(np.frombuffer(raw, dtype=">i4", count=1, offset=off)[0]); off += 4
    out = np.empty((nz, ny, nx), dtype=float)
    for _ in range(nsub):
        ix, iy, iz, sx, sy, sz, _rx, _ry, _rz = (int(v) for v in np.frombuffer(raw, dtype=">i4", count=9, offset=off))
        off += 36
        block = np.frombuffer(raw, dtype=">f8", count=sx * sy * sz, offset=off).reshape(sz, sy, sx)
        off += 8 * sx * sy * sz
        out[iz:iz + sz, iy:iy + sy, ix:ix + sx] = block
    hdr = dict(x0=float(x0), y0=float(y0), z0=float(z0), nx=nx, ny=ny, nz=nz,
               dx=float(dx), dy=float(dy), dz=float(dz), n_subgrids=nsub)
    return out, hdr
