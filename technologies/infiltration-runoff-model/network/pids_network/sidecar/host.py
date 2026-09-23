"""The Host interface the sidecar drives, and a MockHost for the mechanics tests.

Host contract (per chunk): run_chunk(dt, top_flux [m/d, + into the surface, (ny, nx)],
sub_source [m^3/d per column, (ny, nx)]); afterwards `pond` [m], `removed` [m^3 taken by the negative
top flux in that chunk, per cell], `psi_kernel(cells)` [m], and the ledger reads `storage()` [m^3],
`runoff_out` [m^3 cumulative], `subsurf_out` [m^3 cumulative], `source_total` [m^3 cumulative].

MockHost: bucket columns. A chunk: (1) positive top flux adds to the pond; (2) infiltration
min(f_inf dt, pond, capacity left); (3) instant sheet routing: every cell with a `route_to` target
passes its whole pond downslope (sheet flow crosses a cell in seconds); (4) the negative top flux
removes min(requested, pond) from the sump cells; (5) sump cells overtop above the rim d_s into
runoff_out; (6) sub_source adds to (or takes from) the soil store. Closed subsurface."""
import numpy as np


class MockHost:
    def __init__(self, nx, ny, dx, dy, f_inf, s_cap, sump_cells, d_s, psi_kernel=-1.0, route_to=None):
        self.nx, self.ny, self.dx, self.dy = nx, ny, float(dx), float(dy)
        self.area = self.dx * self.dy
        self.f_inf = np.asarray(f_inf, float)
        self.s_cap = np.asarray(s_cap, float)
        self.sump = list(sump_cells)
        self.d_s = float(d_s)
        self.psi_k = float(psi_kernel)
        if route_to is None:                                    # default: every non-sump cell -> the sump in its column
            route_to = {}
            for j in range(ny):
                for i in range(nx):
                    if (j, i) not in self.sump:
                        tgt = [c for c in self.sump if c[1] == i]
                        if tgt:
                            route_to[(j, i)] = tgt[0]
        self.route_to = route_to
        self.pond = np.zeros((ny, nx))
        self.S = np.zeros((ny, nx))                              # soil store [m]
        self.removed = np.zeros((ny, nx))                        # [m^3] last chunk
        self.inflow = np.zeros((ny, nx))                         # [m^3] last chunk, rain+return+routed
        self.runoff_out = 0.0
        self.subsurf_out = 0.0
        self.source_total = 0.0
        self.t = 0.0

    def storage(self):
        return float(self.S.sum() * self.area)

    def pond_volume(self):
        return float(self.pond.sum() * self.area)

    def psi_kernel(self, cells):
        return np.full(len(cells), self.psi_k)

    def run_chunk(self, dt, top_flux, sub_source):
        top_flux = np.asarray(top_flux, float)
        src = np.asarray(sub_source, float)
        self.inflow[:] = 0.0
        self.removed[:] = 0.0
        add = np.maximum(top_flux, 0.0) * dt
        self.pond += add
        self.inflow += add * self.area
        inf = np.minimum(np.minimum(self.f_inf * dt, self.pond), np.maximum(self.s_cap - self.S, 0.0))
        self.pond -= inf
        self.S += inf
        for (j, i), (tj, ti) in self.route_to.items():          # instant sheet routing
            self.pond[tj, ti] += self.pond[j, i]
            self.inflow[tj, ti] += self.pond[j, i] * self.area
            self.pond[j, i] = 0.0
        req = np.maximum(-top_flux, 0.0) * dt
        rem = np.minimum(req, self.pond)
        self.pond -= rem
        self.removed[:] = rem * self.area
        for (j, i) in self.sump:
            excess = max(self.pond[j, i] - self.d_s, 0.0)
            self.runoff_out += excess * self.area
            self.pond[j, i] -= excess
        self.S += src * dt / self.area
        self.source_total += float(src.sum() * dt)
        self.t += dt
