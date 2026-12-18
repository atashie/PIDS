"""Tensor meshes for the unit (registration 5df0baf §2.2 item 2, §2.3): x in [0, 1] down the slope, z in [0, 3] up from
the base. Every mesh has lines on the multiples of 0.0625 m in x (so x = 0.375, 0.5, 0.625 too) and on z = 2.6875 m.

F family: F0 graded toward the surface, the fill's base, the fill's walls and the upslope edge; each next level halves every
cell. G family: G0 with no grading in x and uniform cells in the top 1.5 m, each next level halving every cell. uniform(rx,
rz): ParFlow's level grid (0.0625 / rx by 0.0625 / rz), for the ParFlow-like mode.
"""
import numpy as np

W, H = 1.0, 3.0
X_WALL0, X_WALL1, Z_BASE = 0.375, 0.625, 3.0 - 0.3125

# F0, in units of 1/64 m. x: the 16 bins of 4 units; bins 0, 5, 6, 9, 10 graded toward x = 0 and toward the walls.
_F0_X = [1, 3] + [4] * 4 + [3, 1] + [1, 3] + [4, 4] + [3, 1] + [1, 3] + [4] * 5
# z from the top down: the fill's 20 units graded toward the surface and its base; below, graded away from the base to
# 4 units, 4-unit cells to a depth of about 1.5 m, then growing to the bottom.
_F0_Z_DOWN = [1, 2, 3, 4, 4, 3, 2, 1] + [1, 2, 3] + [4] * 18 + [8, 16, 32, 38]
# G0, in units of 1/32 m: uniform in x; z from the top down: uniform to 1.5 m, then growing.
_G0_X = [1] * 32
_G0_Z_DOWN = [1] * 48 + [2, 4, 8, 16, 18]


class Mesh:
    def __init__(self, dx, dz, name=""):
        self.dx, self.dz = np.asarray(dx, float), np.asarray(dz, float)   # dz bottom to top
        self.xe = np.concatenate([[0.0], np.cumsum(self.dx)])
        self.ze = np.concatenate([[0.0], np.cumsum(self.dz)])
        self.xc, self.zc = 0.5 * (self.xe[:-1] + self.xe[1:]), 0.5 * (self.ze[:-1] + self.ze[1:])
        self.nx, self.nz = len(self.dx), len(self.dz)
        self.ncell = self.nx * self.nz
        self.name = name
        if abs(self.xe[-1] - W) > 1e-12 or abs(self.ze[-1] - H) > 1e-12:
            raise ValueError(f"{name}: the mesh spans {self.xe[-1]} x {self.ze[-1]} m, not {W} x {H}")

    def idx(self, i, j):
        """Cell index of column i, row j (row 0 at the base)."""
        return j * self.nx + i

    def fill_cols(self):
        return np.where((self.xc > X_WALL0) & (self.xc < X_WALL1))[0]

    def fill_layers(self):
        return np.where(self.zc > Z_BASE)[0]

    def fill_mask(self):
        m = np.zeros((self.nz, self.nx), bool)
        m[np.ix_(self.fill_layers(), self.fill_cols())] = True
        return m

    def base_center_cols(self):
        """The two columns that touch x = 0.5 m (the record's psi_b cells, in the fill's lowest layer)."""
        i = int(np.argmin(np.abs(self.xe - 0.5)))
        return i - 1, i

    def bin_of_col(self):
        return np.minimum((self.xc / 0.0625).astype(int), 15)

    def region_masks(self):
        fl, fc = set(self.fill_layers()), set(self.fill_cols())
        lo, hi = min(fc), max(fc)
        m = {k: np.zeros((self.nz, self.nx), bool) for k in ("up", "channel", "down", "below")}
        for j in range(self.nz):
            for i in range(self.nx):
                if j not in fl:
                    m["below"][j, i] = True
                elif lo <= i <= hi:
                    m["channel"][j, i] = True
                elif i < lo:
                    m["up"][j, i] = True
                else:
                    m["down"][j, i] = True
        return m


def _halve(cells, k):
    out = np.asarray(cells, float)
    for _ in range(k):
        out = np.repeat(out / 2.0, 2)
    return out


def family(name, level):
    if name == "F":
        dx, dz = np.array(_F0_X) / 64.0, np.array(_F0_Z_DOWN[::-1]) / 64.0
    elif name == "G":
        dx, dz = np.array(_G0_X) / 32.0, np.array(_G0_Z_DOWN[::-1]) / 32.0
    else:
        raise ValueError(name)
    return Mesh(_halve(dx, level), _halve(dz, level), f"{name}{level}")


def uniform(rx, rz):
    return Mesh(np.full(16 * rx, 0.0625 / rx), np.full(48 * rz, 0.0625 / rz), f"PF({rx},{rz})")
