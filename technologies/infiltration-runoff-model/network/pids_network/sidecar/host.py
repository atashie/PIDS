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
    def __init__(self, nx, ny, dx, dy, f_inf, s_cap, sump_cells, d_s, psi_kernel=-1.0, route_to=None, quantum=None):
        """quantum: when set, the host's clock is a multiple of it (`quantize`) and `run_chunk` refuses any other
        chunk length -- the ParFlow host's 1e-6 d base unit, for the one-clock tests."""
        self.nx, self.ny, self.dx, self.dy = nx, ny, float(dx), float(dy)
        self.area = self.dx * self.dy
        self.quantum = quantum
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

    def psi_layers(self, cells):
        """The mock has one pressure (no layers): the coupler's layer mapping is not used on it."""
        return np.full(1, self.psi_k)

    # ---- the one-clock / rejection parts of the contract ----
    def quantize(self, dt):
        return float(dt) if self.quantum is None else max(round(float(dt) / self.quantum) * self.quantum, self.quantum)

    def top_pressure(self, cells):
        """The mock has no suction: its top 'pressure' is the pond (never trips a drain policy)."""
        return np.array([float(self.pond[c]) for c in cells])

    def snapshot(self):
        return dict(pond=self.pond.copy(), S=self.S.copy(), removed=self.removed.copy(), inflow=self.inflow.copy(),
                    runoff_out=self.runoff_out, subsurf_out=self.subsurf_out, source_total=self.source_total, t=self.t)

    def restore(self, snap):
        self.pond[:] = snap["pond"]; self.S[:] = snap["S"]; self.removed[:] = snap["removed"]; self.inflow[:] = snap["inflow"]
        self.runoff_out, self.subsurf_out, self.source_total, self.t = snap["runoff_out"], snap["subsurf_out"], snap["source_total"], snap["t"]

    def run_chunk(self, dt, top_flux, sub_source):
        if self.quantum is not None and abs(self.quantize(dt) - dt) > 1e-12 * max(1.0, dt):
            raise ValueError(f"chunk length {dt!r} is not a multiple of the host quantum {self.quantum!r} (use host.quantize)")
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
        if src.ndim == 3:
            src = src.sum(axis=0)
        self.S += src * dt / self.area
        self.source_total += float(src.sum() * dt)
        self.t += dt
