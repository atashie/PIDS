"""Distribution kernel (plan §3.5): a segment's exchange goes to the host columns whose centres lie
within rho = max(DX, 2 r_w) of its centreline, with uniform normalized weights. The TOTAL is exact at
any DX; the footprint is the band 2 rho L + pi rho^2 up to cell quantization. Drain sinks are capped
at the cell's drainable water over the chunk."""
import numpy as np


class Kernel:
    def __init__(self, nx, ny, dx, dy, x0=0.0, y0=0.0):
        self.nx, self.ny, self.dx, self.dy = int(nx), int(ny), float(dx), float(dy)
        self.xc = x0 + (np.arange(nx) + 0.5) * dx
        self.yc = y0 + (np.arange(ny) + 0.5) * dy
        self.X, self.Y = np.meshgrid(self.xc, self.yc)         # (ny, nx)

    @staticmethod
    def rho(dx, r_w):
        return max(dx, 2.0 * r_w)

    def distance(self, x0, y0, x1, y1):
        """(ny, nx) distance of every cell centre from the centreline segment (x0, y0) -> (x1, y1)."""
        px, py = self.X - x0, self.Y - y0
        vx, vy = x1 - x0, y1 - y0
        L2 = vx * vx + vy * vy
        t = np.clip((px * vx + py * vy) / L2, 0.0, 1.0) if L2 > 0 else np.zeros_like(px)
        return np.hypot(px - t * vx, py - t * vy)

    def ring_cells(self, x0, y0, x1, y1, rho, width=None):
        """(cells (m, 2), distances (m,)) of the ring one cell beyond rho: rho < d <= rho + width (width defaults
        to max(dx, dy)). Empty when the ring falls outside the grid."""
        width = max(self.dx, self.dy) if width is None else float(width)
        d = self.distance(x0, y0, x1, y1)
        jj, ii = np.nonzero((d > rho + 1e-12) & (d <= rho + width + 1e-12))
        return np.column_stack([jj, ii]), d[jj, ii]

    def cells_for_segment(self, x0, y0, x1, y1, rho):
        """(cells (m, 2) as (j, i), weights (m,)) for the centreline from (x0, y0) to (x1, y1)."""
        d = self.distance(x0, y0, x1, y1)
        jj, ii = np.nonzero(d <= rho + 1e-12)
        if jj.size == 0:                                        # always at least the nearest cell
            k = np.argmin(d)
            jj, ii = np.array([k // self.nx]), np.array([k % self.nx])
        cells = np.column_stack([jj, ii])
        return cells, np.full(cells.shape[0], 1.0 / cells.shape[0])

    def distribute(self, rates, seg_cells):
        """Field (ny, nx) of per-cell rates from per-segment rates and their (cells, weights)."""
        field = np.zeros((self.ny, self.nx))
        for rate, (cells, w) in zip(rates, seg_cells):
            np.add.at(field, (cells[:, 0], cells[:, 1]), rate * w)
        return field


def drain_limit(sink, available, dt):
    """Cap sink rates [m^3/d] at the water available over the chunk [m^3]."""
    return np.minimum(np.asarray(sink, float), np.asarray(available, float) / dt)
