"""The sequential coupling loop (plan §3.6) on an abstract host.

Per chunk [t, t + dt]:
  0. the chunk length: the schedule's nominal length, capped by the adaptive rule (plan §3.4 R3-2, on the
     inflow extrapolated from the last two chunks when `chunk_rule_extrapolate`), clipped at the next forcing
     switch (`switch_times`) and at t_end, then QUANTIZED BY THE HOST — one clock: the same representable dt
     advances the network, the host, the rain and the ledger (W4a review 2026-09-26, findings 2 and 3);
  1. network + sub-models over dt with the inflow the host removed from the sumps in the PREVIOUS
     chunk (capture is exact by construction; it lags one chunk) and the wall exchange from the
     per-segment radial sub-models (far field = the band-mean pressure read from the host at the chunk
     start — the kernel cells (W4a) or, with `far_field`, the ring cells one cell beyond the kernel with
     thickness or uniform layer weights (W4b M4); wall head = mean submergence at the start of the chunk).
     With `entry_gate` (W4b M2) the wall is two parts: the submerged part (wall head, area × wetted fraction,
     both directions) and the dry part (a seepage face at the fill's air-entry head h_ae,f, area × (1 − wetted
     fraction), soil → fill only where the soil at the wall is wetter than h_ae,f — plan §3.3's capillary
     barrier). With `exchange_correction` (W4b M3) the wet sub-model's chunk is RE-ADVANCED under a flux wall
     equal to what the network accepted whenever the network's availability cap bound, so the sub-model's
     state and the network agree; the ledger keeps the proposed, the accepted, the uncorrected gap and the gap
     after the correction;
  2. host chunk with top flux = rain - drain - spill + return and the kernel-distributed exchange sources
     (positive = water entering the host soil), where drain = pond/dt + beta * Q_in_hat capped at the
     network's remaining capacity (beta = `drain_q_hat_weight`; W4a prereg §8 registers beta = 0, the
     pond-only drain: the sink never asks for more than the water present at the chunk start), the spill
     is what the drain leaves above the rim (moved to `spill_to[cell]`, plan §3.4 rev. 3.1; the rim is d_s
     while the segment under the cell can take the whole pond over the chunk and `d_s_full` once the drain is
     capped by the segment's remaining capacity — W4b prereg §0.1-4 / §7-1, the dense-mode rule: a full or
     nearly full trench is not a pit; default d_s_full = d_s, the W4a behaviour), and return =
     overflow of full segments (to their sump cells, or to `return_to[sid]` for a segment without sump cells).
     With `drain_policy` a chunk whose drained sump top cell ends below p_trip is rejected (host state
     restored) and rerun with the drain scaled down the registered ladder; a trip that survives the ladder is
     accepted and `over_pond_on_trip` books the requested drain beyond the starting pond on that chunk -- a
     POLICY diagnostic (zero by construction for the pond-only drain), not a measure of soil water taken,
     which needs a local flux balance (W4a confirmation review 2026-09-28, finding 1);
  3. read the host: removed volumes, ponds, kernel pressures. Interface checks every chunk: the host's clock
     equals the coupler's, the host removed no more than requested, capture is non-negative.
Ledger: rain = dS_host + dS_pond + dS_network + runoff_out + subsurf_out + Q_outlet + pending + resid,
pending = the last chunk's removed volume not yet handed to the network."""
import time
from dataclasses import dataclass, field

import numpy as np

from ..solver import NetworkSolver
from ..exchange.radial import RadialRichards
from ..exchange.gate import H_AE_SAND


@dataclass
class CouplerResult:
    times: np.ndarray
    pond_sump: np.ndarray
    network_full: np.ndarray
    return_rate: np.ndarray
    runoff_rate: np.ndarray
    outlet_rate: np.ndarray                 # the LAST network sub-step's rate per chunk (an endpoint, not a chunk mean;
                                            # Codex W4b review 2026-09-29 finding 2) -- integrate `outlet_vol`, not this
    ledger: dict
    submodel_closure: float = float("nan")
    exchange_rate: np.ndarray = field(default_factory=lambda: np.zeros(0))
    network_inflow: np.ndarray = field(default_factory=lambda: np.zeros(0))   # m^3 handed to the network per chunk
    exchange_wet: np.ndarray = field(default_factory=lambda: np.zeros(0))     # m^3/d, the submerged wall (+ = into the soil)
    exchange_dry: np.ndarray = field(default_factory=lambda: np.zeros(0))     # m^3/d, the dry wall (<= 0: soil -> fill)
    far_rate: np.ndarray = field(default_factory=lambda: np.zeros(0))         # m^3/d through the sub-models' far boundaries
    exchange_gap: np.ndarray = field(default_factory=lambda: np.zeros(0))     # m^3 per chunk, proposed - accepted (uncorrected)
    V_seg: np.ndarray = field(default_factory=lambda: np.zeros(0))            # (chunks + 1, n) stored volume per segment
    spill: np.ndarray = field(default_factory=lambda: np.zeros(0))            # m^3 per chunk moved to the exit cells
    return_seg: np.ndarray = field(default_factory=lambda: np.zeros(0))       # (chunks + 1, n) overflow rate per segment [m^3/d]
    outlet_vol: np.ndarray = field(default_factory=lambda: np.zeros(0))       # m^3 through the outlets per chunk (the sub-step integral)
    seg_wet: np.ndarray = field(default_factory=lambda: np.zeros(0))          # (chunks + 1, n) submerged-wall exchange [m^3/d, + into the soil]
    seg_dry: np.ndarray = field(default_factory=lambda: np.zeros(0))          # (chunks + 1, n) dry-wall exchange [m^3/d, <= 0]
    seg_far: np.ndarray = field(default_factory=lambda: np.zeros(0))          # (chunks + 1, n) far-boundary rate [m^3/d]
    seg_psi_far: np.ndarray = field(default_factory=lambda: np.zeros(0))      # (chunks + 1, n) the far-field pressure sampled [m]
    seg_wet_frac: np.ndarray = field(default_factory=lambda: np.zeros(0))     # (chunks + 1, n) wetted fraction of the wall
    seg_head: np.ndarray = field(default_factory=lambda: np.zeros(0))         # (chunks + 1, n) the submerged wall's head [m] (nan when empty)
    seg_dS_sub: np.ndarray = field(default_factory=lambda: np.zeros(0))       # (chunks + 1, n) wet + dry sub-model storage change per chunk [m^3]
    seg_closure: np.ndarray = field(default_factory=lambda: np.zeros(0))      # (chunks + 1, n) max(wet, dry) cumulative ledger closure after the chunk

    def first_time(self, mask):
        idx = np.flatnonzero(np.asarray(mask))
        return float(self.times[idx[0]]) if idx.size else float("inf")


DEFAULT_DRAIN_POLICY = dict(p_trip=-10.0, scales=(1.0, 0.5, 0.0))


class Coupler:
    def __init__(self, host, net, seg_sump_cells, seg_kernel_cells, z_rim, submodel=None, dt_h=1 / 144,
                 substeps=20, spill_to=None, d_s=None, dt_h_fn=None, adaptive_ratio=None, dt_h_min=1e-4,
                 switch_times=None, drain_q_hat_weight=0.0, drain_policy=None, chunk_rule_extrapolate=False,
                 chunk_rule_margin=0.0, d_s_full=None, return_to=None, far_field=None, entry_gate=False,
                 h_ae_f=H_AE_SAND, exchange_correction=False):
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
        when drain_policy is on.
        W4b options: d_s_full = the rim once the segment under the cell is full (None = d_s); return_to = {sid:
        cell}: a segment's overflow goes to that cell (required for a segment without sump cells; for one with sump
        cells it replaces the return to its own pits -- W4b prereg §7-4); far_field = dict(cells={sid: [cells]},
        weights='thickness'|'uniform') for the sub-models' far boundary (None = the kernel cells, uniform);
        entry_gate = the two-part wall (needs submodel); h_ae_f = the fill's air-entry head [m];
        exchange_correction = re-advance the wet sub-model under the accepted flux when the cap binds."""
        self.host, self.net = host, net
        self.spill_to = dict(spill_to) if spill_to else {}
        self.d_s = float(d_s) if d_s is not None else None
        self.d_s_full = float(d_s_full) if d_s_full is not None else self.d_s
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
        self.seg_sump = {sid: list(cs) for sid, cs in seg_sump_cells.items()}
        self.seg_kernel = seg_kernel_cells
        self.z_rim = z_rim
        self.return_to = dict(return_to) if return_to else {}
        sumps = {c for cs in self.seg_sump.values() for c in cs}
        if self.spill_to:
            assert not (set(self.spill_to.values()) & sumps), "spill target must not be a sump cell"
        assert not (set(self.return_to.values()) & sumps), "return target must not be a sump cell"
        for s in net.segments:
            self.seg_sump.setdefault(s.sid, [])
        self.far_field = dict(far_field) if far_field else None
        if self.far_field is not None:
            self.far_field.setdefault("weights", "thickness")
        self.entry_gate = bool(entry_gate)
        self.h_ae_f = float(h_ae_f)
        self.exchange_correction = bool(exchange_correction)
        self.dt_h = float(dt_h)
        self.substeps = int(substeps)
        self.timing = dict(submodels=0.0, correction=0.0, network=0.0, host=0.0, chunks=0)   # wall seconds per stage (cost record)
        self.solver = NetworkSolver(net)
        self.subs, self.dry = {}, {}
        if submodel is not None:
            for s in net.segments:
                r_eq = (2 * s.D + s.w) / (2 * np.pi) if s.kind == "channel" else 0.5 * s.w
                r_out = submodel["r_out"][s.sid] if isinstance(submodel["r_out"], dict) else submodel["r_out"]
                psi0 = self._psi_far(s.sid)
                m = RadialRichards(submodel["soil"], r_w=r_eq, r_out=r_out, n=submodel["n"])
                m.set_initial(psi0)
                self.subs[s.sid] = m
                if self.entry_gate:
                    md = RadialRichards(submodel["soil"], r_w=r_eq, r_out=r_out, n=submodel["n"])
                    md.set_initial(psi0)
                    self.dry[s.sid] = md
        elif self.entry_gate or self.exchange_correction:
            raise ValueError("entry_gate / exchange_correction need a submodel")

    def _crash_dump(self, err, t, dt, V, psi_far, times, Vs, rseg, ews, eds, fars, spills, infl, ponds):
        wd = getattr(self.host, "work_dir", None)
        if wd is None:
            return
        import json, os
        st = getattr(err, "state", {})
        subs = {f"wet_{sid}": m.psi for sid, m in self.subs.items()}
        subs.update({f"dry_{sid}": m.psi for sid, m in self.dry.items()})
        hist = np.array(st.get("history", []), dtype=object)
        np.savez(os.path.join(wd, "crash.npz"), t=t, dt=dt, V=V, psi_far=psi_far, times=np.array(times), V_seg=np.array(Vs), history=hist,
                 return_seg=np.array(rseg), exchange_wet=np.array(ews), exchange_dry=np.array(eds), far_rate=np.array(fars),
                 spill=np.array(spills), network_inflow=np.array(infl), pond_sump=np.array(ponds),
                 fail_psi=st.get("psi", np.zeros(0)), fail_info=json.dumps({k: (v if not hasattr(v, "tolist") else v.tolist())
                                                                             for k, v in st.items() if k not in ("psi", "history")}, default=str),
                 message=str(err), **subs)
        saver = getattr(self.host, "save", None)
        if saver is not None:
            saver(os.path.join(wd, "crash_host.npz"))

    def _psi_far(self, sid):
        """The sub-model's far-field pressure for segment sid at the chunk start (module docstring, item 1)."""
        host = self.host
        if self.far_field is not None:
            cells = self.far_field["cells"][sid]
            reader = getattr(host, "psi_band", None)
            if reader is not None:
                return float(np.mean(reader(cells, self.far_field["weights"])))
            return float(np.mean(host.psi_kernel(cells)))
        return float(np.mean(host.psi_kernel(self.seg_kernel[sid])))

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

    def _advance_submodels(self, dt, V, psi_far, wet_only_flux=None):
        """Advance every segment's sub-model(s) over dt. Returns (E proposed per segment [m^3/d, + = leaving the
        segment into the soil], E_wet, E_dry, far rate, per-segment states before the advance, wet fractions).
        wet_only_flux[k] (m^3/d) re-advances segment k's WET model under a flux wall instead of its head."""
        net = self.net
        n = net.n
        E, Ew, Ed, F = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
        states, wets = {}, np.zeros(n)
        self._diag = dict(head=np.full(n, np.nan), dS_sub=np.zeros(n), closure=np.zeros(n))
        for k, s in enumerate(net.segments):
            if s.sid not in self.subs or (wet_only_flux is not None and k not in wet_only_flux):
                continue                                   # a re-advance touches the flagged segments only
            m = self.subs[s.sid]
            bc, wet = self._wall_bc(s, V[k])
            wets[k] = wet
            if bc[0] == "head":
                self._diag["head"][k] = bc[1]
            far = ("dirichlet", psi_far[k])
            states[k] = (m.state(), self.dry[s.sid].state() if s.sid in self.dry else None)
            S0w = m.storage
            I0, F0 = m.I_wall, m.I_far
            if wet_only_flux is not None and k in wet_only_flux:
                q0 = wet_only_flux[k] / (s.L * wet) if wet > 0 else 0.0     # face rate per unit axial length
                m.advance_to(m.t + dt, wall=("flux", q0), far=far)
            else:
                m.advance_to(m.t + dt, wall=bc, far=far)
            Ew[k] = (m.I_wall - I0) * m.A_wall * s.L * wet / dt
            F[k] = (m.I_far - F0) * m.A_wall * s.L * wet / dt
            self._diag["dS_sub"][k] = (m.storage - S0w) * s.L * wet          # per unit axial length x length x the part's share
            self._diag["closure"][k] = m.ledger_closure
            if s.sid in self.dry:
                md = self.dry[s.sid]
                I0d, F0d = md.I_wall, md.I_far
                S0d = md.storage
                dry_bc = ("seepage", self.h_ae_f) if wet < 1.0 - 1e-12 else ("noflow", None)
                md.advance_to(md.t + dt, wall=dry_bc, far=far)
                Ed[k] = (md.I_wall - I0d) * md.A_wall * s.L * (1.0 - wet) / dt   # <= 0 by the seepage rule
                F[k] += (md.I_far - F0d) * md.A_wall * s.L * (1.0 - wet) / dt
                self._diag["dS_sub"][k] += (md.storage - S0d) * s.L * (1.0 - wet)
                self._diag["closure"][k] = max(self._diag["closure"][k], md.ledger_closure)
            E[k] = Ew[k] + Ed[k]
        return E, Ew, Ed, F, states, wets

    def run(self, t_end, rain):
        host, net = self.host, self.net
        n = net.n
        area = host.area
        cells_all = sorted({c for cs in self.seg_sump.values() for c in cs})
        seg_of_cell = {c: k for k, s in enumerate(net.segments) for c in self.seg_sump.get(s.sid, [])}
        V = np.zeros(n)
        removed_prev = {sid: 0.0 for sid in self.seg_sump}       # m^3 handed to each segment this chunk
        q_hat = {c: 0.0 for c in cells_all}
        q_prev = {c: 0.0 for c in cells_all}
        overflow_rate = np.zeros(n)
        exch_rate = np.zeros(n)                                  # m^3/d into the host soil, per segment
        S_host0, P0 = host.storage(), host.pond_volume()
        rain_cum = outlet_cum = 0.0
        exchange_cum = 0.0
        proposed_cum = gap_cum = gap_after_cum = 0.0
        wet_cum = dry_cum = far_cum = 0.0
        return_cum = 0.0
        spill_cum = 0.0
        over_pond_cum = 0.0
        rejected = trips_accepted = 0
        quantize = getattr(host, "quantize", None)
        if quantize is not None and abs(float(quantize(t_end)) - t_end) > 1e-12:
            raise ValueError(f"t_end {t_end!r} is not on the host clock (quantize it first)")
        sump_pond = lambda: float(sum(host.pond[c] for c in cells_all) * area)      # the SUMP cells' pond (not the whole host)
        times, ponds, fulls, rets, runs, outs, exs, infl = [0.0], [sump_pond()], [False], [0.0], [0.0], [0.0], [0.0], [0.0]
        ews, eds, fars, gaps, spills, Vs, rseg = [0.0], [0.0], [0.0], [0.0], [0.0], [V.copy()], [np.zeros(n)]
        qvol, s_wet, s_dry, s_far, s_psi, s_wf, s_head, s_dS, s_cl = ([0.0], [np.zeros(n)], [np.zeros(n)], [np.zeros(n)], [np.zeros(n)],
                                                                      [np.zeros(n)], [np.full(n, np.nan)], [np.zeros(n)], [np.zeros(n)])
        t = 0.0
        runoff_prev = host.runoff_out
        policy = self.drain_policy
        scales = tuple(policy["scales"]) if policy else (1.0,)
        while t < t_end - 1e-9:
            dt = self.chunk_length(t, t_end, q_hat, q_prev)
            # ---- 1. network + sub-models over dt ----
            inflow = np.array([removed_prev.get(s.sid, 0.0) / dt for s in net.segments])
            psi_far = np.array([self._psi_far(s.sid) if s.sid in self.subs else 0.0 for s in net.segments])
            tw = time.perf_counter()
            try:
                E, Ew, Ed, F, states, wets = self._advance_submodels(dt, V, psi_far)
            except RuntimeError as err:                      # a sub-model collapse: keep everything for the post-mortem, then fail loudly
                self._crash_dump(err, t, dt, V, psi_far, times, Vs, rseg, ews, eds, fars, spills, infl, ponds)
                raise
            self.timing["submodels"] += time.perf_counter() - tw; tw = time.perf_counter()
            res = self.solver.run(V, t_end=dt, dt=dt / self.substeps, inflow=lambda tt: inflow,
                                  exchange=lambda tt, h: E)
            self.timing["network"] += time.perf_counter() - tw; tw = time.perf_counter()
            accepted = res.exchange_cum[-1] / dt                       # what the network actually gave up
            gap = E - accepted                                         # > 0 where the availability cap bound
            gap_chunk = float(np.abs(gap).sum() * dt)
            proposed_cum += float(E.sum() * dt)                        # the sub-models' proposal, before any correction
            if self.exchange_correction and np.any(np.abs(gap) > 1e-12 * max(1.0, float(np.abs(E).max()))):
                fix = {}
                for k in np.flatnonzero(np.abs(gap) > 1e-12 * max(1.0, float(np.abs(E).max()))):
                    if k in states:
                        self.subs[net.segments[k].sid].restore(states[k][0])
                        if states[k][1] is not None:
                            self.dry[net.segments[k].sid].restore(states[k][1])
                        fix[int(k)] = float(accepted[k] - Ed[k])            # the wet wall carries the accepted net
                if fix:
                    E2, Ew2, Ed2, F2, _st, _w = self._advance_submodels(dt, V, psi_far, wet_only_flux=fix)
                    for k in fix:
                        Ew[k], Ed[k], F[k], E[k] = Ew2[k], Ed2[k], F2[k], E2[k]
                gap_after = float(np.abs(E - accepted).sum() * dt)
            else:
                gap_after = gap_chunk
            self.timing["correction"] += time.perf_counter() - tw
            V = res.V[-1]
            outlet_chunk = float(res.outlet_cum[-1].sum())
            outlet_cum += outlet_chunk
            overflow_rate = res.overflow_cum[-1] / dt
            exch_rate = accepted
            exchange_cum += float(res.exchange_cum[-1].sum())
            gap_cum += gap_chunk
            gap_after_cum += gap_after
            wet_cum += float(Ew.sum() * dt); dry_cum += float(Ed.sum() * dt); far_cum += float(F.sum() * dt)
            # ---- 2. host chunk ----
            r = float(rain(t))
            src = np.zeros((host.ny, host.nx))
            drain_req = {c: host.pond[c] / dt + self.beta * q_hat[c] for c in cells_all}      # m/d per cell
            pos = {c: r for c in cells_all}                                              # rain + return, m/d
            extra = {}                                                                   # return to non-sump cells, m/d
            ret_total = 0.0
            h_now = net.h_of_V(V)
            q_out_now, _ = net.outlet_flows(h_now)
            for k, s in enumerate(net.segments):
                cs = self.seg_sump.get(s.sid, [])
                # drain no more than the segment can hold plus pass through its outlets over the chunk:
                # a full, outlet-limited network leaves the water in the sump, which then spills / overtops
                # in the host (plan §3.4) -- instead of capture -> overflow -> return -> capture circulation
                q_out_seg = float(sum(q_out_now[m] for m, (idx, _o) in enumerate(net.outlets) if idx == k))
                if cs:
                    cap = ((s.V_max - V[k]) / dt + q_out_seg) / (len(cs) * area)          # m/d per cell
                    for c in cs:
                        drain_req[c] = min(drain_req[c], max(cap, 0.0))
                if overflow_rate[k] > 0:                    # every overflow the network booked returns to the host (prereg §7-6)
                    tgt = self.return_to.get(s.sid)
                    if tgt is not None:                                              # W4b prereg §7-4: to the exit cell, like the spill
                        extra[tgt] = extra.get(tgt, 0.0) + overflow_rate[k] / area
                    elif cs:
                        per_cell = overflow_rate[k] / (len(cs) * area)                   # m/d
                        for c in cs:
                            pos[c] += per_cell
                    else:
                        raise AssertionError(f"segment {s.sid} has no sump cells and no return_to target")
                    ret_total += overflow_rate[k]
                kc = self.seg_kernel[s.sid]
                for (j, i) in kc:
                    src[j, i] += exch_rate[k] / len(kc)
            P_before = {c: host.pond[c] for c in cells_all}
            # the rim: d_s where the (unscaled) drain takes the whole pond, d_s_full where the segment's capacity caps it
            rim = ({c: (self.d_s_full if drain_req[c] * dt < P_before[c] * (1 - 1e-9) else self.d_s) for c in cells_all}
                   if self.d_s is not None else {})
            for si, scale in enumerate(scales):
                drain = {c: drain_req[c] * scale for c in cells_all}
                spill = {c: 0.0 for c in cells_all}
                top = np.full((host.ny, host.nx), r)
                for (tj, ti), v in extra.items():
                    top[tj, ti] += v
                if self.spill_to:
                    for c in cells_all:
                        if c in self.spill_to:
                            excess = max(P_before[c] - drain[c] * dt - rim[c], 0.0)     # what the drain leaves above the rim
                            if excess > 0.0:
                                spill[c] = excess / dt                    # m/d out of the sump, into its neighbour
                                tj, ti = self.spill_to[c]
                                top[tj, ti] += spill[c]
                for c in cells_all:
                    top[c] = pos[c] - drain[c] - spill[c]   # the host sees ONE net top flux per cell
                snap = host.snapshot() if policy else None
                tw = time.perf_counter()
                host.run_chunk(dt, top, src)
                self.timing["host"] += time.perf_counter() - tw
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
            spill_chunk = float(sum(spill[c] for c in cells_all)) * dt * area
            spill_cum += spill_chunk
            for s in net.segments:
                removed_prev[s.sid] = float(sum(captured[c] for c in self.seg_sump.get(s.sid, [])))
            for c in cells_all:
                dP = (host.pond[c] - P_before[c]) * area
                q_prev[c] = q_hat[c]
                q_hat[c] = max((captured_tot[c] + dP) / (dt * area), 0.0) if host.pond[c] > 1e-12 else 0.0
            rain_cum += r * dt * host.nx * host.ny * area
            return_cum += ret_total * dt
            self.timing["chunks"] += 1
            t += dt
            times.append(t); ponds.append(sump_pond())
            fulls.append(bool(np.any(V >= net.V_max() * (1 - 1e-9))))
            rets.append(ret_total); runs.append((host.runoff_out - runoff_prev) / dt)
            outs.append(float(res.outlet_rate[-1].sum())); exs.append(float(exch_rate.sum()))
            infl.append(float(inflow.sum()) * dt)
            ews.append(float(Ew.sum())); eds.append(float(Ed.sum())); fars.append(float(F.sum()))
            gaps.append(gap_chunk); spills.append(spill_chunk); Vs.append(V.copy()); rseg.append(overflow_rate.copy())
            qvol.append(outlet_chunk); s_wet.append(Ew.copy()); s_dry.append(Ed.copy()); s_far.append(F.copy()); s_psi.append(psi_far.copy())
            s_wf.append(wets.copy()); s_head.append(self._diag["head"].copy()); s_dS.append(self._diag["dS_sub"].copy()); s_cl.append(self._diag["closure"].copy())
            runoff_prev = host.runoff_out
        pending = float(sum(removed_prev.values()))
        led = dict(rain=rain_cum, dS_host=host.storage() - S_host0, dS_pond=host.pond_volume() - P0,
                   dS_network=float(V.sum()), runoff_out=host.runoff_out, subsurf_out=host.subsurf_out,
                   Q_outlet=outlet_cum, pending=pending, exchange=exchange_cum, spill=spill_cum, **{"return": return_cum},
                   over_pond_on_trip=over_pond_cum, rejected=rejected, trips_accepted=trips_accepted, t_end=t,
                   exchange_proposed=proposed_cum, exchange_accepted=exchange_cum, exchange_gap=gap_cum, exchange_gap_after=gap_after_cum,
                   exchange_wet=wet_cum, exchange_dry=dry_cum, far_field=far_cum)
        led["resid"] = (led["rain"] - led["dS_host"] - led["dS_pond"] - led["dS_network"] - led["runoff_out"]
                        - led["subsurf_out"] - led["Q_outlet"] - led["pending"])
        closure = max([m.ledger_closure for m in self.subs.values()] + [m.ledger_closure for m in self.dry.values()],
                      default=float("nan"))
        return CouplerResult(times=np.array(times), pond_sump=np.array(ponds), network_full=np.array(fulls),
                             return_rate=np.array(rets), runoff_rate=np.array(runs), outlet_rate=np.array(outs),
                             ledger=led, submodel_closure=closure, exchange_rate=np.array(exs), network_inflow=np.array(infl),
                             exchange_wet=np.array(ews), exchange_dry=np.array(eds), far_rate=np.array(fars),
                             exchange_gap=np.array(gaps), V_seg=np.array(Vs), spill=np.array(spills), return_seg=np.array(rseg),
                             outlet_vol=np.array(qvol), seg_wet=np.array(s_wet), seg_dry=np.array(s_dry), seg_far=np.array(s_far),
                             seg_psi_far=np.array(s_psi), seg_wet_frac=np.array(s_wf), seg_head=np.array(s_head),
                             seg_dS_sub=np.array(s_dS), seg_closure=np.array(s_cl))
