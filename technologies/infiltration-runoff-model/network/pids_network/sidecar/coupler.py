"""The sequential coupling loop (plan §3.6) on an abstract host.

Per chunk [t, t + dt]:
  0. the chunk length: the schedule's nominal length, capped by the adaptive rule (plan §3.4 R3-2, on the
     inflow extrapolated from the last two chunks when `chunk_rule_extrapolate`), clipped at the next forcing
     switch (`switch_times`) and at t_end, then QUANTIZED BY THE HOST — one clock: the same representable dt
     advances the network, the host, the rain and the ledger (W4a review 2026-09-26, findings 2 and 3);
  1. network + sub-models over dt with the inflow the host removed from the sumps in the PREVIOUS
     chunk (capture is exact by construction; it lags one chunk) and the wall exchange from the
     per-segment radial sub-models (far field = kernel-cell pressure read from the host, wall head =
     mean submergence at the start of the chunk);
  2. host chunk with top flux = rain - drain - spill + return and the kernel-distributed exchange sources
     (positive = water entering the host soil), where drain = pond/dt + beta * Q_in_hat capped at the
     network's remaining capacity (beta = `drain_q_hat_weight`; W4a prereg §8 registers beta = 0, the
     pond-only drain: the sink never asks for more than the water present at the chunk start), the spill
     is what the drain leaves above the rim d_s (moved to the neighbour, plan §3.4 rev. 3.1), and return =
     overflow of full segments. With `drain_policy` a chunk whose drained sump top cell ends below p_trip is
     rejected (host state restored) and rerun with the drain scaled down the registered ladder; a trip that
     survives the ladder is accepted and `over_pond_on_trip` books the requested drain beyond the starting
     pond on that chunk -- a POLICY diagnostic (zero by construction for the pond-only drain), not a measure
     of soil water taken, which needs a local flux balance (W4a confirmation review 2026-09-28, finding 1);
  3. read the host: removed volumes, ponds, kernel pressures. Interface checks every chunk: the host's clock
     equals the coupler's, the host removed no more than requested, capture is non-negative.
Ledger: rain = dS_host + dS_pond + dS_network + runoff_out + subsurf_out + Q_outlet + pending + resid,
pending = the last chunk's removed volume not yet handed to the network."""
from dataclasses import dataclass, field

import numpy as np

from ..solver import NetworkSolver
from ..exchange.radial import RadialRichards


@dataclass
class CouplerResult:
    times: np.ndarray
    pond_sump: np.ndarray
    network_full: np.ndarray
    return_rate: np.ndarray
    runoff_rate: np.ndarray
    outlet_rate: np.ndarray
    ledger: dict
    submodel_closure: float = float("nan")
    exchange_rate: np.ndarray = field(default_factory=lambda: np.zeros(0))
    network_inflow: np.ndarray = field(default_factory=lambda: np.zeros(0))   # m^3 handed to the network per chunk

    def first_time(self, mask):
        idx = np.flatnonzero(np.asarray(mask))
        return float(self.times[idx[0]]) if idx.size else float("inf")


DEFAULT_DRAIN_POLICY = dict(p_trip=-10.0, scales=(1.0, 0.5, 0.0))


class Coupler:
    def __init__(self, host, net, seg_sump_cells, seg_kernel_cells, z_rim, submodel=None, dt_h=1 / 144,
                 substeps=20, spill_to=None, d_s=None, dt_h_fn=None, adaptive_ratio=None, dt_h_min=1e-4,
                 switch_times=None, drain_q_hat_weight=0.0, drain_policy=None, chunk_rule_extrapolate=False,
                 chunk_rule_margin=0.0):
        """spill_to / d_s (plan §3.4 rev. 3.1): the SIDECAR spills -- at each chunk boundary the pond above the rim
        d_s in a sump cell (after the drain) is moved to spill_to[cell] as a positive top flux over the next chunk
        and removed from the sump by an equal negative flux (a kinematic pit never overtops by itself). dt_h_fn(t)
        -> nominal chunk length overrides dt_h when given (the storm/recession chunk rule). adaptive_ratio (plan
        §3.4, rev. 3 R3-2): the chunk is also capped at adaptive_ratio * d_s / max(Q_hat) over the sump cells, from
        the PREVIOUS chunk's measured inflow (extrapolated linearly from the last two chunks, never below the
        last, when chunk_rule_extrapolate). switch_times: forcing switches no chunk may cross. drain_q_hat_weight
        (beta): drain = pond/dt + beta * Q_hat; the W3 mock rule was beta = 1, W4a §8 registers beta = 0.
        drain_policy: dict(p_trip, scales) -- the rejection ladder (see the module docstring); None = off.
        chunk_rule_margin (m): the adaptive cap uses (1 + m) * q_rule (W4a prereg §8.4, C2': a first-order
        predictor of a rising inflow holds ratio * d_s only to a fraction of a percent; the margin makes the
        bound literal). The host must provide quantize(dt) (one clock), and snapshot()/restore()/top_pressure(cells)
        when drain_policy is on."""
        self.host, self.net = host, net
        self.spill_to = dict(spill_to) if spill_to else {}
        self.d_s = float(d_s) if d_s is not None else None
        self.dt_h_fn = dt_h_fn
        self.adaptive_ratio = adaptive_ratio
        self.dt_h_min = float(dt_h_min)
        self.switch_times = sorted(float(x) for x in (switch_times or ()))
        quantize = getattr(host, "quantize", None)
        if quantize is not None:                     # a switch off the host clock would be crossed by nearest rounding
            bad = [ts for ts in self.switch_times if abs(float(quantize(ts)) - ts) > 1e-12]
            if bad:
                raise ValueError(f"switch_times not on the host clock: {bad} (quantize them first)")
        self.beta = float(drain_q_hat_weight)
        self.drain_policy = dict(drain_policy) if drain_policy else None
        self.chunk_rule_extrapolate = bool(chunk_rule_extrapolate)
        self.chunk_rule_margin = float(chunk_rule_margin)
        if self.spill_to:
            sumps = {c for cs in seg_sump_cells.values() for c in cs}
            assert not (set(self.spill_to.values()) & sumps), "spill target must not be a sump cell"
        self.seg_sump = seg_sump_cells
        self.seg_kernel = seg_kernel_cells
        self.z_rim = z_rim
        self.dt_h = float(dt_h)
        self.substeps = int(substeps)
        self.solver = NetworkSolver(net)
        self.subs = {}
        if submodel is not None:
            for s in net.segments:
                r_eq = (2 * s.D + s.w) / (2 * np.pi) if s.kind == "channel" else 0.5 * s.w
                m = RadialRichards(submodel["soil"], r_w=r_eq, r_out=submodel["r_out"], n=submodel["n"])
                m.set_initial(float(np.mean(host.psi_kernel(seg_kernel_cells[s.sid]))))
                self.subs[s.sid] = m

    def _wall_bc(self, seg, V):
        if V <= 0.0:
            return ("noflow", None), 0.0
        d = seg.h_of_V(V) - seg.z_bed
        wet_frac = (2 * d + seg.w) / (2 * seg.D + seg.w) if seg.kind == "channel" else min(d / seg.D, 1.0)
        return ("head", 0.5 * d), wet_frac

    def chunk_length(self, t, t_end, q_hat, q_prev):
        """The ONE chunk length of this step (module docstring, item 0)."""
        dt = self.dt_h if self.dt_h_fn is None else float(self.dt_h_fn(t))
        if self.adaptive_ratio is not None and self.d_s is not None and q_hat:
            if self.chunk_rule_extrapolate:
                q_max = max(q_hat[c] + max(q_hat[c] - q_prev.get(c, 0.0), 0.0) for c in q_hat)
            else:
                q_max = max(q_hat.values())
            if q_max > 0.0:
                dt = max(min(dt, self.adaptive_ratio * self.d_s / ((1.0 + self.chunk_rule_margin) * q_max)), self.dt_h_min)
        for ts in self.switch_times:
            if ts > t + 1e-12:
                dt = min(dt, ts - t)
                break
        dt = min(dt, t_end - t)
        quantize = getattr(self.host, "quantize", None)
        if quantize is not None:
            dt = float(quantize(dt))
        return dt

    def run(self, t_end, rain):
        host, net = self.host, self.net
        n = net.n
        area = host.area
        cells_all = sorted({c for cs in self.seg_sump.values() for c in cs})
        V = np.zeros(n)
        removed_prev = {sid: 0.0 for sid in self.seg_sump}       # m^3 handed to each segment this chunk
        q_hat = {c: 0.0 for c in cells_all}
        q_prev = {c: 0.0 for c in cells_all}
        overflow_rate = np.zeros(n)
        exch_rate = np.zeros(n)                                  # m^3/d into the host soil, per segment
        S_host0, P0 = host.storage(), host.pond_volume()
        rain_cum = outlet_cum = 0.0
        exchange_cum = 0.0
        return_cum = 0.0
        spill_cum = 0.0
        over_pond_cum = 0.0
        rejected = trips_accepted = 0
        quantize = getattr(host, "quantize", None)
        if quantize is not None and abs(float(quantize(t_end)) - t_end) > 1e-12:
            raise ValueError(f"t_end {t_end!r} is not on the host clock (quantize it first)")
        sump_pond = lambda: float(sum(host.pond[c] for c in cells_all) * area)      # the SUMP cells' pond (not the whole host)
        times, ponds, fulls, rets, runs, outs, exs, infl = [0.0], [sump_pond()], [False], [0.0], [0.0], [0.0], [0.0], [0.0]
        t = 0.0
        runoff_prev = host.runoff_out
        policy = self.drain_policy
        scales = tuple(policy["scales"]) if policy else (1.0,)
        while t < t_end - 1e-9:
            dt = self.chunk_length(t, t_end, q_hat, q_prev)
            # ---- 1. network + sub-models over dt ----
            inflow = np.array([removed_prev.get(s.sid, 0.0) / dt for s in net.segments])
            E = np.zeros(n)
            for k, s in enumerate(net.segments):
                if s.sid in self.subs:
                    m = self.subs[s.sid]
                    bc, wet = self._wall_bc(s, V[k])
                    psi_far = float(np.mean(host.psi_kernel(self.seg_kernel[s.sid])))
                    I0 = m.I_wall
                    m.advance_to(m.t + dt, wall=bc, far=("dirichlet", psi_far))
                    E[k] = (m.I_wall - I0) * m.A_wall * s.L * wet / dt      # m^3/d leaving the segment
            res = self.solver.run(V, t_end=dt, dt=dt / self.substeps, inflow=lambda tt: inflow,
                                  exchange=lambda tt, h: E)
            V = res.V[-1]
            outlet_cum += float(res.outlet_cum[-1].sum())
            overflow_rate = res.overflow_cum[-1] / dt
            exch_rate = res.exchange_cum[-1] / dt                       # what the network actually gave up
            exchange_cum += float(res.exchange_cum[-1].sum())
            # ---- 2. host chunk ----
            r = float(rain(t))
            src = np.zeros((host.ny, host.nx))
            drain_req = {c: host.pond[c] / dt + self.beta * q_hat[c] for c in cells_all}      # m/d per cell
            pos = {c: r for c in cells_all}                                              # rain + return, m/d
            ret_total = 0.0
            h_now = net.h_of_V(V)
            q_out_now, _ = net.outlet_flows(h_now)
            for k, s in enumerate(net.segments):
                cs = self.seg_sump[s.sid]
                # drain no more than the segment can hold plus pass through its outlets over the chunk:
                # a full, outlet-limited network leaves the water in the sump, which then spills / overtops
                # in the host (plan §3.4) -- instead of capture -> overflow -> return -> capture circulation
                q_out_seg = float(sum(q_out_now[m] for m, (idx, _o) in enumerate(net.outlets) if idx == k))
                cap = ((s.V_max - V[k]) / dt + q_out_seg) / (len(cs) * area)              # m/d per cell
                for c in cs:
                    drain_req[c] = min(drain_req[c], max(cap, 0.0))
                if net.h_of_V(V)[k] > self.z_rim[s.sid] - 1e-12 and overflow_rate[k] > 0:
                    per_cell = overflow_rate[k] / (len(cs) * area)                       # m/d
                    for c in cs:
                        pos[c] += per_cell
                    ret_total += overflow_rate[k]
                kc = self.seg_kernel[s.sid]
                for (j, i) in kc:
                    src[j, i] += exch_rate[k] / len(kc)
            P_before = {c: host.pond[c] for c in cells_all}
            for si, scale in enumerate(scales):
                drain = {c: drain_req[c] * scale for c in cells_all}
                spill = {c: 0.0 for c in cells_all}
                top = np.full((host.ny, host.nx), r)
                if self.spill_to:
                    for c in cells_all:
                        if c in self.spill_to:
                            excess = max(P_before[c] - drain[c] * dt - self.d_s, 0.0)     # what the drain leaves above the rim
                            if excess > 0.0:
                                spill[c] = excess / dt                    # m/d out of the sump, into its neighbour
                                tj, ti = self.spill_to[c]
                                top[tj, ti] += spill[c]
                for c in cells_all:
                    top[c] = pos[c] - drain[c] - spill[c]   # the host sees ONE net top flux per cell
                snap = host.snapshot() if policy else None
                host.run_chunk(dt, top, src)
                tripped = []
                if policy:
                    p_top = host.top_pressure(cells_all)
                    tripped = [c for c, p in zip(cells_all, p_top) if top[c] < 0.0 and p < policy["p_trip"]]
                if not tripped:
                    break
                if si < len(scales) - 1:
                    host.restore(snap)
                    rejected += 1
                else:
                    trips_accepted += 1
                    over_pond_cum += float(sum(max(drain[c] * dt * area - P_before[c] * area, 0.0) for c in tripped))
            # ---- 3. read back: the drain captured what the host removed from the pond PLUS the part of
            # the positive top flux (rain + return) it consumed before that water reached the pond ----
            if abs(host.t - (t + dt)) > 1e-9:
                raise RuntimeError(f"interface: host clock {host.t!r} != coupler clock {t + dt!r}")
            captured_tot = {}
            for c in cells_all:
                req = max(-top[c], 0.0) * dt * area
                if host.removed[c] > req * (1 + 1e-12) + 1e-15:
                    raise RuntimeError(f"interface: host removed {host.removed[c]!r} > requested {req!r} at {c}")
                captured_tot[c] = host.removed[c] + min(pos[c], drain[c] + spill[c]) * dt * area
            captured = {}
            for c in cells_all:
                v = captured_tot[c] - spill[c] * dt * area                   # the network's share
                if v < -1e-10:
                    raise RuntimeError(f"interface: negative capture {v!r} m^3 at {c}")
                captured[c] = max(v, 0.0)
            spill_cum += float(sum(spill[c] for c in cells_all)) * dt * area
            for s in net.segments:
                removed_prev[s.sid] = float(sum(captured[c] for c in self.seg_sump[s.sid]))
            for c in cells_all:
                dP = (host.pond[c] - P_before[c]) * area
                q_prev[c] = q_hat[c]
                q_hat[c] = max((captured_tot[c] + dP) / (dt * area), 0.0) if host.pond[c] > 1e-12 else 0.0
            rain_cum += r * dt * host.nx * host.ny * area
            return_cum += ret_total * dt
            t += dt
            times.append(t); ponds.append(sump_pond())
            fulls.append(bool(np.any(V >= net.V_max() * (1 - 1e-9))))
            rets.append(ret_total); runs.append((host.runoff_out - runoff_prev) / dt)
            outs.append(float(res.outlet_rate[-1].sum())); exs.append(float(exch_rate.sum()))
            infl.append(float(inflow.sum()) * dt)
            runoff_prev = host.runoff_out
        pending = float(sum(removed_prev.values()))
        led = dict(rain=rain_cum, dS_host=host.storage() - S_host0, dS_pond=host.pond_volume() - P0,
                   dS_network=float(V.sum()), runoff_out=host.runoff_out, subsurf_out=host.subsurf_out,
                   Q_outlet=outlet_cum, pending=pending, exchange=exchange_cum, spill=spill_cum, **{"return": return_cum},
                   over_pond_on_trip=over_pond_cum, rejected=rejected, trips_accepted=trips_accepted, t_end=t)
        led["resid"] = (led["rain"] - led["dS_host"] - led["dS_pond"] - led["dS_network"] - led["runoff_out"]
                        - led["subsurf_out"] - led["Q_outlet"] - led["pending"])
        closure = max((m.ledger_closure for m in self.subs.values()), default=float("nan"))
        return CouplerResult(times=np.array(times), pond_sump=np.array(ponds), network_full=np.array(fulls),
                             return_rate=np.array(rets), runoff_rate=np.array(runs), outlet_rate=np.array(outs),
                             ledger=led, submodel_closure=closure, exchange_rate=np.array(exs), network_inflow=np.array(infl))
