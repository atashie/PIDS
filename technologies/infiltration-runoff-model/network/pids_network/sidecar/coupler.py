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
pending = the last chunk's removed volume not yet handed to the network.

W4b-1b (prereg 2026-09-29 §2.1, `mapping="layers"`): the CONSISTENT REDUCTION of the wall contacts. Per segment and
host band layer k (centre depth c_k, thickness t_k; the fill's free surface at depth z_f = D - d): submerged
thickness s_k = clip(c_k + t_k/2 - z_f, 0, t_k), dry u_k = t_k - s_k, fill pressure p_k = c_k - z_f, host ring
pressure psi_k (the ring cells' mean in layer k). Submerged contact: head sum(s p)/sum(s) against the far field
sum(s psi)/sum(s); dry contact: seepage at h_ae,f against sum(u psi)/sum(u); the accepted exchange enters the
kernel columns' layers with the same weights. With a common water table psi_k = p_k for every k, so the contact
exchanges nothing -- which the W4b-1 mapping (`"band"`: head D/2 against the fixed band mean) did not (Codex W4b
review finding 1: -0.175 m^3/d on a full loam trench in a hydrostatic host)."""
import copy
import json
import time
from dataclasses import dataclass, field

import numpy as np

from ..solver import NetworkSolver, segment_books
from ..exchange.radial import RadialRichards, WallMonitor, StepLog, M40_FIELDS, M40_ROLES, march_fields
from ..exchange.planar_stack import PlanarStack, HEAD as K_HEAD, SEEPAGE as K_SEEP, FLUX as K_FLUX
from ..exchange.gate import H_AE_SAND
from .interface_stability import aitken_omega

BASE_UNIT = 1e-6                 # the host clock's base unit (parflow_host.BASE): W4b-2u M44's host caps lie on it


def capped_wall(h, Q, scale, W):
    """W4b-2c M34 (prereg 2026-10-13 §2.2): the capped mean wall on columns sharing the steps `h`. Q[j, i] is column j's face flux on
    step i of the march under the contact (model units), scale[j] its volume per unit flux and time [m^3], W the accepted target
    [m^3]. The gain G = sum w min(Q, 0) (soil -> fill) and the loss P = sum w max(Q, 0), w = scale h; the one c >= 0 with
    sum w min(max(Q, 0), c) = W - G, solved exactly on the sorted breakpoints; the wall q = min(Q, c) where Q > 0, q = Q where
    Q <= 0 (the gains kept). ok False (the fallback) outside 0 <= W - G <= P."""
    h = np.asarray(h, float)
    Qm = np.atleast_2d(np.asarray(Q, float))
    sc = np.atleast_1d(np.asarray(scale, float))
    w = sc[:, None] * h[None, :]
    G = float((w * np.minimum(Qm, 0.0)).sum())
    P = float((w * np.maximum(Qm, 0.0)).sum())
    T = float(W) - G
    tol = 1e-12 * max(abs(float(W)), abs(G), P, 1e-300)
    base = dict(G=G, P=P, W=float(W), n_steps=int(h.size))
    if T < -tol or T > P + tol:
        return dict(base, ok=False, why=("W - G < 0" if T < -tol else "W - G > P"))
    T = min(max(T, 0.0), P)
    pos = Qm > 0.0
    qv, wv = Qm[pos], w[pos]
    if qv.size == 0 or T <= 0.0:
        c = 0.0
    else:
        o = np.argsort(qv, kind="stable")
        qs, ws = qv[o], wv[o]
        cum = np.concatenate([[0.0], np.cumsum(ws * qs)])                 # cum[j] = sum_{i<j} w q
        tail = np.concatenate([np.cumsum(ws[::-1])[::-1], [0.0]])         # tail[j] = sum_{i>=j} w
        F = cum[:-1] + qs * tail[:-1]                                     # the volume at c = qs[j]; nondecreasing
        j = int(np.searchsorted(F, T, side="left"))
        c = float(qs[-1]) if j >= qs.size else float((T - cum[j]) / tail[j])
    q = np.where(Qm > 0.0, np.minimum(Qm, c), Qm)
    return dict(base, ok=True, c=c, q=q, n_capped=int((Qm > c).sum()), n_gain=int((Qm < 0.0).sum()))


def mean_path_ok(Q, q0):
    """M34's mean path: no step of the march with Q <= 0 and the mean rate q0 <= every step's Q (then c = q0, nothing capped)."""
    Qm = np.asarray(Q, float)
    return bool(Qm.size and np.all(Qm > 0.0) and float(q0) <= float(Qm.min()))


class _K1View:
    """W4b-1g K1: one segment's columns of the coupler's shared PlanarStack, with RadialRichards' state interface."""

    def __init__(self, stack, idx):
        self.stack, self.idx = stack, np.asarray(idx, int)

    def state(self):
        return self.stack.state(self.idx)

    def restore(self, st):
        self.stack.restore(st)

    @property
    def psi(self):
        return self.stack.psi[self.idx].copy()

    @property
    def ledger_closure(self):
        return float(self.stack.ledger_closure(self.idx).max())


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
    seg_psi_far_dry: np.ndarray = field(default_factory=lambda: np.zeros(0))  # (chunks + 1, n) the dry contact's far field [m] (layers mapping)
    seg_s_sum: np.ndarray = field(default_factory=lambda: np.zeros(0))        # (chunks + 1, n) submerged thickness over the band [m]
    seg_u_sum: np.ndarray = field(default_factory=lambda: np.zeros(0))        # (chunks + 1, n) dry thickness over the band [m]
    picard_iters: np.ndarray = field(default_factory=lambda: np.zeros(0))     # (chunks + 1,) feedback iterations taken (W4b-1c M13)
    picard_change: np.ndarray = field(default_factory=lambda: np.zeros(0))    # (chunks + 1,) the last iterate's relative change of E
    picard_shift: np.ndarray = field(default_factory=lambda: np.zeros(0))     # (chunks + 1,) max |E_final - E_first| [m^3/d]
    fb_iters: np.ndarray = field(default_factory=lambda: np.zeros(0))         # (chunks + 1,) W4b-1d interface iterates taken (0 = no feedback)
    fb_resid: np.ndarray = field(default_factory=lambda: np.zeros(0))         # (chunks + 1,) the booked iterate's scaled residual (<= 1 accepted)
    fb_flag: np.ndarray = field(default_factory=lambda: np.zeros(0))          # (chunks + 1,) accepted at the limit without convergence
    fb_halvings: np.ndarray = field(default_factory=lambda: np.zeros(0))      # (chunks + 1,) chunk halvings taken before acceptance
    fb_omega: np.ndarray = field(default_factory=lambda: np.zeros(0))         # (chunks + 1,) the last Aitken weight
    fb_shift: np.ndarray = field(default_factory=lambda: np.zeros(0))         # (chunks + 1,) max |E_booked - E_iterate0| [m^3/d]
    fb_host_restores: np.ndarray = field(default_factory=lambda: np.zeros(0)) # (chunks + 1,) host restores made by the loop
    capture: np.ndarray = field(default_factory=lambda: np.zeros(0))          # W4b-1e M21: (chunks + 1,) m^3 captured during each chunk (prescribed)
    seg_capture: np.ndarray = field(default_factory=lambda: np.zeros(0))      # W4b-1e M21: (chunks + 1, n) the same per segment [m^3]
    seg_inflow: np.ndarray = field(default_factory=lambda: np.zeros(0))       # W4b-1e M21: (chunks + 1, n) m^3 delivered to each segment per chunk
    link_vol: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))    # W4b-2 B3: (chunks + 1, links) m^3 through each link per chunk (i -> j)
    # W4b-2n M29 (d): per sub-model part (Coupler.part_names; a lumped segment's wet / dry model, a drywell slice, a K1 column),
    # (chunks + 1, parts) volumes per chunk [m^3] at the booked physical weight -- storage change, wall exchange into the soil,
    # far-face outflow, source; per segment they sum to seg_dS_sub, (seg_wet + seg_dry) dt, seg_far dt (M28's input)
    part_dS: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))
    part_Q: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))
    part_F: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))
    part_src: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))

    # W4b-2d M47: (chunks + 1, n) m^3 delivered per segment per chunk (A) and the signed carry after each chunk (row 0: c_0), set on the
    # result by an M47 run. Class attributes, NOT dataclass fields: a lag run's result keeps exactly its fields (the golden fingerprints,
    # test_w4b2w.py's _coupler_fp); the lag reads them empty.
    seg_delivered = np.zeros(0)
    seg_carry = np.zeros(0)

    def first_time(self, mask):
        idx = np.flatnonzero(np.asarray(mask))
        return float(self.times[idx[0]]) if idx.size else float("inf")


DEFAULT_DRAIN_POLICY = dict(p_trip=-10.0, scales=(1.0, 0.5, 0.0))
M40_OTHER = tuple(f"{r}_{x}" for r in M40_ROLES for x in ("n_acc", "n_fail"))   # W4b-2i M40: the marches not booked, by role
M40_REFINE = ("refine_n_acc", "refine_n_fail")                    # W4b-3b M50: a refined parent's marches (only under on_limit 'refine')


def refine_split(L, quantized=True, drain_pieces=1, dt_h_min=0.0, base=None):
    """W4b-3b M50 (prereg 2026-12-02 §11-2, §12-6): the two children of a refined attempt of length L -- on the host clock, integer base
    units with the first child taking the extra unit, each converted as round(units x base, 6) (W4b-3-diag's B2 lengths); without a host
    clock, L / 2 and L - L / 2. None when a child would be shorter than max(dt_h_min, drain_pieces base units)."""
    base = BASE_UNIT if base is None else float(base)
    if quantized:
        u = int(round(float(L) / base))
        if u < 2:
            return None
        L1, L2 = round((u - u // 2) * base, 6), round((u // 2) * base, 6)
    else:
        L1 = float(L) / 2.0
        L2 = float(L) - L1
    if min(L1, L2) < max(float(dt_h_min), int(drain_pieces) * base) - 1e-15:
        return None
    return L1, L2


def stop_rule(consecutive=3, wall_cap_s=None, t_stop=None):
    """W4b-2n M29 (b) (prereg 2026-10-09 §2.2): a `run(stop_when=)` rule -- 'flagged' after `consecutive` chunks in a row
    ended flagged, 'wall_cap' once the run's wall time exceeds `wall_cap_s`, 'window' at the first chunk end at or after
    `t_stop` (a replay's window, §7 deviation 1); None to go on."""
    state = dict(run=0)

    def rule(k, info):
        state["run"] = state["run"] + 1 if info.get("flagged") else 0
        if consecutive is not None and state["run"] >= int(consecutive):
            return "flagged"
        if t_stop is not None and float(info.get("t", 0.0)) >= float(t_stop) - 1e-12:
            return "window"
        if wall_cap_s is not None and float(info.get("wall_s", 0.0)) > float(wall_cap_s):
            return "wall_cap"
        return None
    return rule


class Coupler:
    def __init__(self, host, net, seg_sump_cells, seg_kernel_cells, z_rim, submodel=None, dt_h=1 / 144,
                 substeps=20, spill_to=None, d_s=None, dt_h_fn=None, adaptive_ratio=None, dt_h_min=1e-4,
                 switch_times=None, drain_q_hat_weight=0.0, drain_policy=None, chunk_rule_extrapolate=False,
                 chunk_rule_margin=0.0, d_s_full=None, return_to=None, far_field=None, entry_gate=False,
                 h_ae_f=H_AE_SAND, exchange_correction=False, mapping="band", submodel_dt_frac=1.0 / 64,
                 elevation=False, picard=None, feedback=None, archive_iterates=False, prescribed=None, capacity_law="registered",
                 supply=None, min_chunk_frac=None, footprint_sealed=False, contact="lumped", drywells=None, sump_rain_frac=None,
                 spill_chain=False, water_limited=False, correction_wall="mean", wet_gain_diag=False, contact_override="registered",
                 substep_record=False, network_record=False, native_handoff="lag", drain_pieces=1, drain_mode="refresh"):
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
        exchange_correction = re-advance the wet sub-model under the accepted flux when the cap binds.
        W4b-1b: mapping = "band" (W4b-1: head D/2 vs the fixed band mean; the recorded runs) | "layers" (the
        consistent reduction, module docstring; needs host.cfg, host.band, host.psi_layers); submodel_dt_frac = the
        sub-models' step cap as a fraction of the chunk (1/64 registered; 1/128 the convergence check).
        W4b-2 M5: drywells = {sid: dict(layers=[ParFlow k of the slices], kernel=[(j, i)], weights=[...], ring=[(j, i)],
        f_wall, sink=sid of the segment it backs up into, r_out)} -- each `drywell` segment's wall is a cylindrical stack of
        radial slices, one per host layer of its depth band (prereg 2026-10-05 §2.4; `_contacts_dw` / `_advance_dw` /
        `_place_dw`).
        W5-i B2 (prereg 2026-10-05 §2.3): sump_rain_frac = the HOST's share of the rain on every sump cell (the sparse
        closure's 1 - f_c; the rest enters the network through `supply`); the ledger's rain is what the host received.
        spill_chain = a spill may enter a sump cell downslope (as a positive flux, like a return), which the W4a rule refuses
        otherwise (every sparse cell is a pit).
        W4b-2w M32 (prereg 2026-10-13 §2, as amended §8): water_limited = an empty segment (trial V+ = 0) that is ELIGIBLE for
        supply takes the head contact at zero depth (its d -> 0+ limit), the update is projected onto V >= 0, and every iterate
        record gains a `wl` block; off (the default) is the code before it, bit for bit. It needs feedback=, mapping 'layers',
        contact 'lumped', a sub-model, exchange_correction=True, the entry gate where a channel has a sub-model, and no
        prescribed= (§8-4).
        W4b-2c M34 (prereg 2026-10-13 §2.1-2.3): correction_wall = "mean" (the availability correction's uniform wall, bit for bit)
        | "capped" (the uniform wall capped at the contact march's own step flux, its soil -> fill steps kept; the existing path where
        nothing is capped). It needs exchange_correction=True, contact 'lumped' and a sub-model. M35: wet_gain_diag = with WL, the
        wet part's counterfactual soil -> fill volume of every empty-branch channel (`wl.wet_gain_cf`; a diagnostic on a copy).
        W4b-2t M36 (prereg 2026-10-15 §2.1): contact_override = the lumped contact's rule where the band has no dry thickness (U <= 0):
        "registered" (W4b-1c deviation 6: wet = 1, bit for bit) | "area" (a diagnostic comparator: the dry model closed -- a no-flow
        wall and far, as the override closes it -- and the wet fraction physical). "off" (deviation 6's defect: the wet fraction
        physical and the dry model's seepage wall kept) is the probe's only (`_probe`, M37).
        W4b-2i M40 (prereg 2026-10-29 §9-3): substep_record = every channel sub-model (RadialRichards, wet and dry) logs its
        attempted steps (radial.StepLog), and each booked chunk keeps, per segment and model, the booked march (the marches since
        the model's last restore), the proposal (the march before a correction's restore) and the other marches' totals by role
        (`m40_arrays`). A diagnostic: no march, state or control decision reads it; off (the default) logs nothing, bit for bit.
        W4b-2j M43 (prereg 2026-10-30 §2.1): network_record = each booked chunk keeps the network solve it books (`res.times` from
        the chunk start and `res.V`, every substep), as `m43_arrays`. A diagnostic: nothing reads it; the interface loop's run path
        only (feedback=, no prescribed=); off (the default) keeps nothing, bit for bit."""
        if contact_override not in ("registered", "area"):
            raise ValueError(f"contact_override must be registered|area, not {contact_override!r} ('off' is the probe's only)")
        if contact_override == "area" and (mapping != "layers" or contact != "lumped"):
            raise ValueError("contact_override='area' needs mapping='layers' and contact='lumped'")
        self.contact_override = contact_override
        self.substep_record = bool(substep_record)
        self._m40 = dict(booked=[], proposal=[], other=[])
        self.network_record = bool(network_record)                # W4b-2j M43
        self._m44 = None                                          # W4b-2u M44: the realized per-chunk controls (run's chunk_controls)
        self._m43 = dict(t=[], V=[])
        if correction_wall not in ("mean", "capped"):
            raise ValueError(f"correction_wall must be mean|capped, not {correction_wall!r}")
        if correction_wall == "capped":
            need = [("exchange_correction=True", bool(exchange_correction)), ("contact='lumped'", contact == "lumped"),
                    ("a submodel", submodel is not None)]
            miss = [nm for nm, ok in need if not ok]
            if miss:
                raise ValueError("correction_wall='capped' needs " + ", ".join(miss))
        if wet_gain_diag and not water_limited:
            raise ValueError("wet_gain_diag needs water_limited=True")
        self.correction_wall = correction_wall
        self.wet_gain_diag = bool(wet_gain_diag)
        self._prof, self._m34, self._m34_sub = {}, {}, {}
        self.cf_advances = 0
        self.water_limited = bool(water_limited)
        if self.water_limited:                                    # W4b-2w §8-4: refused outside its configuration
            dws = set(drywells or {})
            need = [("feedback=", feedback is not None), ("mapping='layers'", mapping == "layers"), ("contact='lumped'", contact == "lumped"),
                    ("a submodel", submodel is not None), ("exchange_correction=True", bool(exchange_correction)),
                    ("entry_gate=True (a channel's two-part wall)", bool(entry_gate) or submodel is None
                     or not any(sg.sid not in dws for sg in net.segments)),
                    ("no prescribed=", prescribed is None)]
            miss = [nm for nm, ok in need if not ok]
            if miss:
                raise ValueError("water_limited needs " + ", ".join(miss))
        self.wl_eval = None                                       # W4b-2w M33: the last evaluation's selector (the record reads it)
        self._mon = {}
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
        self.spill_chain = bool(spill_chain)
        self._rf = 1.0 if sump_rain_frac is None else float(sump_rain_frac)
        if not (0.0 <= self._rf <= 1.0):
            raise ValueError("sump_rain_frac must be in [0, 1]")
        if self.spill_to and not self.spill_chain:
            assert not (set(self.spill_to.values()) & sumps), "spill target must not be a sump cell"
        assert not (set(self.return_to.values()) & sumps), "return target must not be a sump cell"
        for s in net.segments:
            self.seg_sump.setdefault(s.sid, [])
        sealed_cells = ({c for cs in self.seg_sump.values() for c in cs}                      # M23: the sump cells' columns
                        | {tuple(c) for c in getattr(getattr(host, "cfg", None), "seal_extra", ())}) if footprint_sealed else set()   # W4b-1h M26 (a)
        self._place = {sid: [c for c in cs if c not in sealed_cells] for sid, cs in seg_kernel_cells.items()}
        if any(not v for v in self._place.values()):
            raise ValueError("M23: a segment has no unsealed kernel cell to take its exchange")
        self.far_field = dict(far_field) if far_field else None
        if self.far_field is not None:
            self.far_field.setdefault("weights", "thickness")
        self.entry_gate = bool(entry_gate)
        self.h_ae_f = float(h_ae_f)
        self.exchange_correction = bool(exchange_correction)
        if mapping not in ("band", "layers"):
            raise ValueError("mapping must be band|layers")
        self.mapping = mapping
        self.submodel_dt_frac = float(submodel_dt_frac)
        self.elevation = bool(elevation)                          # W4b-1c M9: read the far cells at the fill layer's ELEVATION
        if self.elevation and mapping != "layers":
            raise ValueError("elevation=True needs mapping='layers'")
        self.picard = dict(picard) if picard else None            # W4b-1c M13: dict(max_iter, tol) or None
        if self.picard is not None:
            self.picard.setdefault("max_iter", 3); self.picard.setdefault("tol", 0.02)
        # W4b-1d M15/M16 (prereg 2026-09-29 §2.3-2.4, §7 deviation 3): the interface loop -- dict(max_iter, tol_p [m: the
        # pressure residual on both sides of the wall], relax, omega0, on_limit, max_halvings, host) or None; supersedes
        # `picard` (exclusive)
        self.feedback = dict(feedback) if feedback else None
        if self.feedback is not None:
            if self.picard is not None:
                raise ValueError("feedback= and picard= are exclusive")
            if mapping != "layers":
                raise ValueError("feedback= needs mapping='layers'")
            d = self.feedback
            # §7 deviation 3: one PRESSURE scale on both sides of the wall -- the fill side's residual is the head change
            # h(V_mid,out) - h(V_mid) per segment, the far side's the band pressures; the registered tol_abs/tol_rel on V
            # admitted a fixed head error per chunk (0.42 mm) and missed P1'
            d.setdefault("max_iter", 8); d.setdefault("tol_p", 2e-4)
            d.setdefault("relax", "aitken"); d.setdefault("omega0", 0.5)
            d.setdefault("on_limit", "halve"); d.setdefault("max_halvings", 2); d.setdefault("host", False)
            if "clamp" in d:                                      # W4b-2e M30: the Aitken weight's clamp (absent: aitken_omega's (0.05, 1.5))
                lo, hi = (float(x) for x in d["clamp"])
                if not (0.0 < lo < hi):
                    raise ValueError(f"feedback clamp {d['clamp']!r} must be (lo, hi) with 0 < lo < hi")
                d["clamp"] = (lo, hi)
            if d["host"] and not (hasattr(host, "snapshot") and hasattr(host, "restore")):
                raise ValueError("feedback host=True needs host.snapshot/restore")
            if d.get("on_limit") == "refine":                     # W4b-3b M50: refinement restores the host, so it needs the host loop
                if not d["host"]:
                    raise ValueError("on_limit 'refine' needs feedback host=True (W4b-3b M50)")
                mr = d.setdefault("max_refine", 2)
                if isinstance(mr, bool) or not isinstance(mr, (int, np.integer)) or int(mr) < 1:
                    raise ValueError(f"max_refine {mr!r} is not an integer >= 1 (W4b-3b M50)")
        self.fb_log = []                                          # the flagged chunks' iterate sequences (archived by the driver)
        self.refine_log, self.refine_depths = [], []              # W4b-3b M50: each refinement; each committed chunk's depth
        self._refine_on, self._forced, self._cursor, self._next_id, self._flag_run = False, [], 0, 0, 0
        self._lineage, self._m40_refine = None, np.zeros(2)
        # W4b-1d-diag M17 (prereg 2026-09-30 §2.1): every iterate of every attempt of every chunk, discarded attempts included
        self.archive_iterates = bool(archive_iterates)
        self.fb_iterates, self.fb_iterates_names = [], None
        # Codex W4b-2n review (2026-10-10) §4: an optional event sink -- each iterate record is handed over when appended
        # (before the next native solve), its later fields as 'update' events, the chunk's retained iterate as 'commit'
        self.iterate_sink = None
        self.fb_last = None                                       # the last measured iterate's inputs/outputs (tests)
        # W4b-1e M21 (prereg 2026-10-02 §2.1, §8-4): the fixed-history mode -- dict(capture=(chunks, n) m^3 captured per chunk,
        # psi={sid: (chunks, band layers)} the far pressures the sub-models see, handoff='lag'|'same', pending0=(n,) m^3,
        # inflow=(chunks, n) m^3/d delivered as is (the self-history path under lag)); run() then needs schedule= and runs
        # no host step (`_run_prescribed`)
        # W4b-1f M24 (prereg 2026-10-03 §2.5): the capacity cap's law -- 'registered' (the post-solve room plus the external
        # outlet) | 'axial' (also the segment's endpoint net outflow through its links and its wall, so a full segment that
        # passes water downstream keeps admitting it); built on B's reading 'existing law fails'
        if capacity_law not in ("registered", "axial"):
            raise ValueError("capacity_law must be registered|axial")
        self.capacity_law = capacity_law
        # W4b-1f C2 (prereg 2026-10-03 §2.3, §7 deviation 6): an external supply straight into the network, bypassing the
        # sumps and the capture -- supply(t0, t1) -> per-segment volume [m^3] over [t0, t1]; booked in the ledger as
        # `supplied` (None: the registered path, bit-identical)
        self.supply = supply
        # W4b-1g M25 (prereg 2026-10-03 §2.3): the sliver rule -- no chunk ending at a switch or at t_end is shorter than
        # min_chunk_frac x its nominal: a remainder r with dt < r < (1 + f) dt is split into two chunks of r / 2 (None: the
        # registered schedule, bit-identical)
        if min_chunk_frac is not None and not (0.0 < float(min_chunk_frac) <= 1.0):
            raise ValueError("min_chunk_frac must be in (0, 1]")
        self.min_chunk_frac = None if min_chunk_frac is None else float(min_chunk_frac)
        # W4b-1g M23 (prereg 2026-10-03 §2.5): the host's sump columns are sealed below the top cell, so the exchange is placed
        # in the kernel cells beside them only (False: the kernel as registered, bit-identical)
        self.footprint_sealed = bool(footprint_sealed)
        host_sealed = bool(getattr(getattr(host, "cfg", None), "seal_footprint", False))
        if host_sealed != self.footprint_sealed:
            raise ValueError(f"footprint_sealed={self.footprint_sealed} but the host's seal_footprint={host_sealed}")
        # W4b-1g K1 (prereg 2026-10-03 §2.4): the contact model -- 'lumped' (one wet + one dry cylindrical model per segment, the
        # registered W4b construction, bit-identical) | 'K1' (per segment, per side wall, per host layer below the top cell: a
        # planar column from the wall to its own ring cell, its own initial state, far pressure (M9) and wall condition: the
        # fill's hydrostatic head where it is submerged or inside the fill's fringe, a seepage face above; no bed contact)
        # K2 (prereg §2.4, on K-dev's 'vertical wetting under K1'): K1 + a volumetric source in the seepage-face columns, the
        # vertical flux convergence of the column's ring cell in its layer at the chunk start (`host.vconv`), both signs; an
        # auxiliary forcing on the columns' state only (never rain, never the network's, never moved into the host)
        if contact not in ("lumped", "K1", "K2"):
            raise ValueError("contact must be lumped|K1|K2")
        self.contact = contact
        if contact != "lumped" and (submodel is None or mapping != "layers" or not elevation):
            raise ValueError("contact='K1'/'K2' needs a submodel, mapping='layers' and elevation=True (M9)")
        if contact == "K2" and not hasattr(host, "vconv"):
            raise ValueError("contact='K2' needs host.vconv (the cells' vertical flux convergence)")
        self.prescribed = dict(prescribed) if prescribed is not None else None
        if self.prescribed is not None:
            if self.feedback is None or self.feedback["host"] or self.feedback.get("on_limit") == "halve":
                raise ValueError("prescribed= needs feedback= with host=False and on_limit != 'halve'")
            if self.prescribed.get("handoff", "lag") not in ("lag", "same"):
                raise ValueError("handoff must be lag|same")
            if self.prescribed.get("inflow") is not None and self.prescribed.get("handoff", "lag") != "lag":
                raise ValueError("an explicit inflow is the lag handoff's self-history path")
        # W4b-2d M47 (prereg 2026-11-17 §1, §10-1 to §10-3, §11-3, §12-1: 'axial' allowed): the native same-chunk delivery of the captured water. "lag" (the
        # default) is the registered rule, bit for bit; "same" delivers in chunk k the capture that the host books in chunk k, through
        # the interface loop, with a signed carry. Its scope is the registered one; everything else is refused.
        if native_handoff not in ("lag", "same"):
            raise ValueError(f"native_handoff must be 'lag' or 'same', not {native_handoff!r}")
        # W4b-2g M49 (prereg 2026-11-19 §1, §10-3, §10-4, §11-1, §11-4): the host's m pieces per coupled chunk, on top of M47 -- "refresh"
        # drains each piece's own starting pond; "restart" holds the coarse chunk's drain for every piece. 1 (the default): bit for bit.
        if isinstance(drain_pieces, bool) or not isinstance(drain_pieces, (int, np.integer)) or int(drain_pieces) not in (1, 2, 4):
            raise ValueError(f"drain_pieces must be 1, 2 or 4, not {drain_pieces!r}")
        if drain_mode not in ("refresh", "restart"):
            raise ValueError(f"drain_mode must be 'refresh' or 'restart', not {drain_mode!r}")
        self.drain_pieces, self.drain_mode = int(drain_pieces), drain_mode
        if self.drain_pieces > 1:
            if native_handoff != "same":
                raise ValueError("drain_pieces > 1 (W4b-2g M49) needs native_handoff='same' (M47)")
            if not hasattr(host, "piece_lengths") or int(getattr(host, "restart_split", 1)) != self.drain_pieces:
                raise ValueError(f"drain_pieces={self.drain_pieces} (W4b-2g M49) needs a host with restart_split={self.drain_pieces}")
            host.atomic_all = True                                 # §10-4: the transaction, unconditional
        self.native_handoff = native_handoff
        self.m47_tol_cap = 1e-7                                    # m^3 (prereg §1 item 3)
        self._m47_iter = None
        self._m47_carry = None
        if native_handoff == "same":
            fbx = self.feedback
            why = []
            if fbx is None or not fbx.get("host"):
                why.append("feedback with host=True")
            if fbx is not None and fbx.get("on_limit", "flag") == "halve":
                why.append("no halving (on_limit 'flag')")
            if fbx is not None and fbx.get("halving", "registered") != "registered":
                why.append("no hold_rate halving")
            if self.supply is not None:
                why.append("no external supply")
            if self.picard is not None:
                why.append("no Picard mode")
            if self.beta != 0.0:
                why.append("drain_q_hat_weight = 0")
            if self.prescribed is not None:
                why.append("a host (not prescribed=)")
            if int(getattr(host, "restart_split", 1)) != self.drain_pieces:
                why.append("the host's pieces only through drain_pieces (M45 restart_split = drain_pieces, W4b-2g §10-4)")
            if why:
                raise ValueError(f"native_handoff='same' (W4b-2d M47) needs: {'; '.join(why)}")
        self.m52_relax = None                                      # W4b-3d M52 (prereg §11-5): opt-in, absent = M47's assignment
        if self.feedback is not None and "capture_relax" in self.feedback:
            w52 = self.feedback["capture_relax"]
            if native_handoff != "same":
                raise ValueError("feedback['capture_relax'] (W4b-3d M52) needs native_handoff='same' (M47)")
            if isinstance(w52, bool) or not isinstance(w52, (int, float)) or not np.isfinite(w52) or not 0.0 < float(w52) <= 1.0:
                raise ValueError(f"feedback['capture_relax'] (W4b-3d M52) must be finite with 0 < w <= 1, got {w52!r}")
            self.m52_relax = float(w52)
        if mapping == "layers":
            for need in ("cfg", "band", "psi_layers"):
                if not hasattr(host, need):
                    raise ValueError(f"mapping='layers' needs host.{need}")
            self._c = np.asarray(host.cfg.centre_depth_k(), float)[host.band]
            self._t = np.asarray(host.cfg.thick_k(), float)[host.band]
            if self.elevation:
                if not hasattr(host, "psi_at"):
                    raise ValueError("elevation=True needs host.psi_at")
                # each far cell's elevation above the fill's layer datum: its row's x-face jumps from the sump column, plus
                # its row's surface above the segment's MEAN surface (a multi-row segment has one level over sloping rows;
                # the along-line profile is the regular column's, W4b-1c §2.1-2.2)
                zrow = np.asarray(host.cfg.discrete_surface_profile(), float)
                self._dz = {}
                for s in net.segments:
                    if s.kind == "drywell":                              # W4b-2 M5: its slices read their own layers
                        continue
                    i0 = (self.seg_sump.get(s.sid) or seg_kernel_cells[s.sid])[0][1]        # the segment's sump (kernel) column
                    rows_seg = sorted({j for (j, _i) in seg_kernel_cells[s.sid]})
                    z_seg = float(zrow[rows_seg].mean())
                    cells = self._far_cells(s.sid)
                    self._dz[s.sid] = host.cfg.row_elevation(cells, i0) + np.array([zrow[j] - z_seg for (j, _i) in cells])
        self.dt_h = float(dt_h)
        self.substeps = int(substeps)
        self.timing = dict(submodels=0.0, correction=0.0, network=0.0, host=0.0, picard=0.0, feedback=0.0, chunks=0)   # wall seconds per stage (cost record)
        self.solver = NetworkSolver(net)
        self.subs, self.dry = {}, {}
        self._k_of_sid = {s.sid: k for k, s in enumerate(net.segments)}
        if submodel is not None and self.contact != "lumped":
            self._build_k1(submodel)
        elif submodel is not None:
            for s in net.segments:
                if s.kind == "drywell":                                  # W4b-2 M5: built below
                    continue
                r_eq = (2 * s.D + s.w) / (2 * np.pi) if s.kind == "channel" else 0.5 * s.w
                r_out = submodel["r_out"][s.sid] if isinstance(submodel["r_out"], dict) else submodel["r_out"]
                if self.mapping == "layers":
                    psi_l = self._far_psi(s.sid)
                    psi0 = float((self._t * psi_l).sum() / self._t.sum())
                else:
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
        self.drywells = {}
        self._build_drywells(drywells or {}, submodel, sealed_cells)
        self._build_parts()
        self.stopped = None                                       # W4b-2n M29 (b): the stop rule's record of the last run

    def _build_parts(self):
        """W4b-2n M29 (d): the sub-model parts in segment order -- K1 columns, drywell slices, or a lumped segment's wet and
        dry models -- with each segment's slice of the part vector."""
        names, self.part_slices = [], {}
        for k, s in enumerate(self.net.segments):
            o = len(names)
            if self.contact != "lumped" and k in getattr(self, "_k1seg", {}):
                names += [f"k1:{s.sid}:{c}" for c in range(self._k1seg[k]["idx"].size)]
            elif s.sid in self.drywells:
                names += [f"dw:{s.sid}:{j}" for j in range(self.drywells[s.sid]["k"].size)]
            elif s.sid in self.subs:
                names.append(f"wet:{s.sid}")
                if s.sid in self.dry:
                    names.append(f"dry:{s.sid}")
            self.part_slices[k] = slice(o, len(names))
        self.part_names = names

    def _part_zeros(self):
        P = len(getattr(self, "part_names", []))
        return dict(part_dS=np.zeros(P), part_Q=np.zeros(P), part_F=np.zeros(P), part_src=np.zeros(P))

    # ---- W4b-2 M5: the drywell's stack of radial slices (prereg 2026-10-05 §2.4, §7 deviations 1-2) ---------------------
    def _build_drywells(self, specs, submodel, sealed_cells):
        """One cylindrical PlanarStack per drywell segment: a slice per host layer of its depth band, at r_eq = sqrt(A/pi) to
        r_out, each starting at its own far reading (the ring cells' mean in its layer)."""
        kinds = {s.sid for s in self.net.segments if s.kind == "drywell"}
        if set(specs) != kinds:
            raise ValueError(f"drywell segments {sorted(kinds)} need exactly one spec each (got {sorted(specs)})")
        if not specs:
            return
        if submodel is None or self.contact != "lumped" or self.mapping != "layers":
            raise ValueError("a drywell needs a submodel, contact='lumped' and mapping='layers'")
        cfg = self.host.cfg
        depth, height, thick = (np.asarray(f(), float) for f in (cfg.centre_depth_k, cfg.centre_height_k, cfg.thick_k))
        for sid, sp in specs.items():
            seg = self.net.segments[self._k_of_sid[sid]]
            ks = np.asarray(sp["layers"], int)
            kern = [tuple(c) for c in sp["kernel"]]
            mask = cfg.sealed_mask() if hasattr(cfg, "sealed_mask") else None    # the 3-D seal: a sump column is sealed in its
            if mask is not None and any(mask[ks, j, i].any() for (j, i) in kern):  # channel's layers only (W4b-2 B7)
                raise ValueError(f"drywell {sid}: a kernel cell is sealed at a slice layer")
            wts = np.asarray(sp["weights"], float)
            if wts.size != len(kern) or np.any(wts < 0):
                raise ValueError(f"drywell {sid}: one non-negative weight per kernel cell")
            st = PlanarStack(submodel["soil"], r_w=float(np.sqrt(seg.plan_area / np.pi)), r_out=float(sp.get("r_out", submodel["r_out"])),
                             m=ks.size, n=submodel["n"], geometry="cylindrical")
            dw = dict(k=ks, z=height[ks], depth=depth[ks], t=thick[ks], kernel=kern, weights=wts / wts.sum(), ring=[tuple(c) for c in sp["ring"]],
                      f_wall=float(sp["f_wall"]), sink=self._k_of_sid[sp["sink"]], stack=st, E=np.zeros(ks.size))
            dw["scale"] = st.A_wall * dw["t"] * dw["f_wall"]               # the wall area per slice [m^2]
            st.set_initial(self._dw_far(dw))
            self.drywells[sid] = dw
            self.subs[sid] = _K1View(st, np.arange(ks.size))

    def _dw_far(self, dw):
        """The slices' far pressures: the ring cells' mean at each slice's layer (the flat grid's own layers)."""
        return np.asarray(self.host.psi_at(dw["ring"], dw["depth"]), float).mean(axis=0)

    def _contacts_dw(self, k, seg, V, far=None, wl=False):
        """The slices' walls: the fill's hydrostatic pressure p = h - z at each slice centre (deviation 2: a FULL drywell's h
        is its sink's level, never below its own top), a head wall where p >= h_ae,f, a seepage face above; an empty
        drywell is all seepage."""
        dw = self.drywells[seg.sid]
        psi = self._dw_far(dw) if far is None else np.asarray(far[seg.sid], float)
        if V[k] <= 0.0 and wl:                                    # W4b-2w M32: the zero-depth head (the d -> 0+ limit)
            p = seg.z_bed - dw["z"]
        elif V[k] <= 0.0:
            p = np.full(dw["k"].size, -np.inf)
        else:
            if V[k] >= seg.V_max * (1.0 - 1e-12):
                sk = self.net.segments[dw["sink"]]
                h = max(sk.h_of_V(V[dw["sink"]]), seg.z_bed + seg.D)
            else:
                h = seg.h_of_V(V[k])
            p = h - dw["z"]
        wet = p >= self.h_ae_f
        kind = np.where(wet, K_HEAD, K_SEEP)
        val = np.where(wet, p, self.h_ae_f)
        t = dw["t"]
        S, U = float(t[wet].sum()), float(t[~wet].sum())
        far_wet = float((t[wet] * psi[wet]).sum() / S) if S > 0 else float("nan")
        far_dry = float((t[~wet] * psi[~wet]).sum() / U) if U > 0 else float("nan")
        bc = ("head", float((t[wet] * p[wet]).sum() / S)) if S > 0 else ("seepage", self.h_ae_f)
        return (bc, S / (S + U), far_wet, far_dry, dict(dw=True, kind=kind, val=val, far=psi, wet=wet), None)

    def _advance_dw(self, dt, contacts, wet_only_flux, E, Ew, Ed, F, states, wets, only=None, wet_profile=None):
        """Advance each drywell's slices (K1's rule under the availability correction: the head slices carry the accepted net
        less the seepage part in proportion to their proposals, the seepage slices their own proposal, all as FLUX walls)."""
        for sid, dw in self.drywells.items():
            k = self._k_of_sid[sid]
            if k not in contacts or (wet_only_flux is not None and k not in wet_only_flux) or (only is not None and k not in only):
                continue
            bc, wf, fw, fd, info, _u = contacts[k]
            st, idx, sc, hm = dw["stack"], np.arange(dw["k"].size), dw["scale"], info["wet"]
            kd, vl = info["kind"].copy(), info["val"].astype(float).copy()
            share = None
            rp = wet_profile.get(k) if (wet_profile is not None and wet_only_flux is not None) else None
            if wet_only_flux is not None and rp is not None:       # W4b-2c M34: the capped wall's replay (every slice a FLUX wall)
                if not hm.any():
                    continue
                kd[:] = K_FLUX
            elif wet_only_flux is not None:
                if not hm.any():
                    continue                                       # no head slice: nothing to correct
                prop = dw["E"]
                tot = float(prop[hm].sum())
                share = prop[hm] / tot if tot != 0.0 else sc[hm] / sc[hm].sum()
                vl[hm] = wet_only_flux[k] * share / sc[hm]
                vl[~hm] = prop[~hm] / sc[~hm]
                kd[:] = K_FLUX
            states[k] = (st.state(idx), None)
            I0, F0, S0 = st.I_wall.copy(), st.I_far.copy(), st.storage_cols()
            if self.water_limited:                                 # W4b-2w M33: the head slices' margin at their own p; directions
                st.monitor = WallMonitor(st.soil, st.A_wall, st.d_w, p0=np.where(hm, info["val"], np.nan), m=st.m)
            if rp is not None:
                self._m34_sub[k] = st.replay(idx, rp["h"], rp["kinds"], rp["vals"], np.asarray(info["far"], float), rp["carry"])
            else:
                rec_on = self.correction_wall == "capped" and wet_only_flux is None
                if rec_on:                                         # W4b-2c M34: the contact march's steps (a diagnostic)
                    st.recorder = []
                st.advance(idx, dt, kd, vl, np.asarray(info["far"], float), dt_max_frac=self.submodel_dt_frac)
                if rec_on:
                    rc = st.recorder
                    st.recorder = None
                    self._prof[k] = dict(h=np.array([x[0] for x in rc], float),
                                         Q=(np.array([x[1] for x in rc], float).T if rc else np.zeros((idx.size, 0))),
                                         carry=st.carry[idx].copy())
            if self.water_limited:
                self._mon[k] = dict(stack=st.monitor, scale=sc / st.A_wall, head=hm.copy(),
                                    shares=(None if share is None else [float(x) for x in share]))
                st.monitor = None
            Ecol = (st.I_wall - I0) * sc / dt
            dw["E"] = Ecol
            Ew[k], Ed[k], E[k] = float(Ecol[hm].sum()), float(Ecol[~hm].sum()), float(Ecol.sum())
            F[k] = float(((st.I_far - F0) * sc).sum() / dt)
            wets[k] = wf
            if bc[0] == "head":
                self._diag["head"][k] = bc[1]
            self._diag["far_wet"][k], self._diag["far_dry"][k] = fw, fd
            self._diag["s_sum"][k], self._diag["u_sum"][k] = float(dw["t"][hm].sum()), float(dw["t"][~hm].sum())
            self._diag["dS_sub"][k] = float(((st.storage_cols() - S0) * dw["t"] * dw["f_wall"]).sum())
            self._diag["closure"][k] = float(st.ledger_closure(idx).max())
            sl = self.part_slices[k]                                    # W4b-2n M29 (d): per slice
            self._diag["part_dS"][sl] = (st.storage_cols() - S0) * dw["t"] * dw["f_wall"]
            self._diag["part_Q"][sl] = (st.I_wall - I0) * sc
            self._diag["part_F"][sl] = (st.I_far - F0) * sc

    def _place_dw(self, src, sid):
        """The slices' last accepted exchange into their layers of the kernel cells, by the faces' weights."""
        dw = self.drywells[sid]
        for (j, i), wgt in zip(dw["kernel"], dw["weights"]):
            src[dw["k"], j, i] += dw["E"] * wgt

    # ---- W4b-1g K1: the depth-resolved, per-wall planar contacts ---------------------------------------------------
    def _build_k1(self, submodel):
        host, net = self.host, self.net
        cfg = host.cfg
        self._kK = np.arange(cfg.nz - 1)                                   # every layer below the top cell
        self._cK = np.asarray(cfg.centre_depth_k(), float)[self._kK]
        self._tK = np.asarray(cfg.thick_k(), float)[self._kK]
        nK = self._kK.size
        zrow = np.asarray(cfg.discrete_surface_profile(), float)
        widths = {float(s.w) for s in net.segments}
        r_outs = {float(submodel["r_out"][s.sid] if isinstance(submodel["r_out"], dict) else submodel["r_out"]) for s in net.segments}
        if len(widths) != 1 or len(r_outs) != 1:
            raise ValueError("K1: one stack needs one segment width and one far distance")
        self._k1seg, base = {}, 0
        for k, s in enumerate(net.segments):
            i0 = (self.seg_sump.get(s.sid) or self.seg_kernel[s.sid])[0][1]
            rows_seg = sorted({j for (j, _i) in self.seg_kernel[s.sid]})
            z_seg = float(zrow[rows_seg].mean())
            far = self._far_cells(s.sid)
            sides = []
            for sgn in (-1, 1):
                fc = [c for c in far if (c[1] - i0) * sgn > 0]
                kc = [c for c in self.seg_kernel[s.sid] if (c[1] - i0) * sgn > 0]
                if not fc or not kc:
                    raise ValueError(f"K1: segment {s.sid} has no far / kernel cell on side {sgn:+d}")
                dz = cfg.row_elevation(fc, i0) + np.array([zrow[j] - z_seg for (j, _i) in fc])
                sides.append(dict(far=fc, dz=dz, kernel=kc))
            area = np.concatenate([self._tK * s.L, self._tK * s.L])         # one wall per column: t_k x L
            self._k1seg[k] = dict(idx=np.arange(base, base + 2 * nK), sides=sides, area=area)
            base += 2 * nK
        self.k1 = PlanarStack(submodel["soil"], r_w=0.5 * widths.pop(), r_out=r_outs.pop(), m=base, n=submodel["n"])
        self.k1.set_initial(np.concatenate([self._far_psi(s.sid) for s in net.segments]))   # each column at its own far reading
        self._k1_E = {}
        for k, s in enumerate(net.segments):
            self.subs[s.sid] = _K1View(self.k1, self._k1seg[k]["idx"])

    def _contacts_k1(self, V, far=None):
        out = {}
        for k, seg in enumerate(self.net.segments):
            psi = self._far_psi(seg.sid) if far is None else np.asarray(far[seg.sid], float)
            d = seg.h_of_V(V[k]) - seg.z_bed if V[k] > 0.0 else 0.0
            p = self._cK - (seg.D - d)                                     # the fill's hydrostatic pressure at each layer centre
            pp = np.concatenate([p, p])
            wet = pp >= self.h_ae_f                                       # submerged or inside the fill's fringe
            kind = np.where(wet, K_HEAD, K_SEEP)
            val = np.where(wet, pp, self.h_ae_f)
            A = self._k1seg[k]["area"]
            S, U = float(A[wet].sum()), float(A[~wet].sum())
            far_wet = float((A[wet] * psi[wet]).sum() / S) if S > 0 else float("nan")
            far_dry = float((A[~wet] * psi[~wet]).sum() / U) if U > 0 else float("nan")
            bc = ("head", float((A[wet] * pp[wet]).sum() / S)) if S > 0 else ("seepage", self.h_ae_f)
            info = dict(k1=True, kind=kind, val=val, far=psi, wet=wet)
            if self.contact == "K2":
                vc = np.asarray(self.host.vconv, float)
                src = np.concatenate([np.array([vc[self._kK, j, i] for (j, i) in sd["far"]]).mean(axis=0) for sd in self._k1seg[k]["sides"]])
                info["src"] = np.where(wet, 0.0, src)                     # the seepage-face columns only
            out[k] = (bc, S / (S + U), far_wet, far_dry, info, None)
        return out

    def _advance_k1(self, dt, V, contacts, wet_only_flux=None):
        """K1's `_advance_submodels`: every segment's columns in one stack advance. Under `wet_only_flux` (the availability
        correction) the flagged segments are re-advanced alone with every column under a FLUX wall: the head columns carry
        the accepted net less the seepage part, in proportion to their proposal; the seepage columns their own proposal."""
        net = self.net
        n = net.n
        E, Ew, Ed, F = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
        states, wets = {}, np.zeros(n)
        self._diag = dict(head=np.full(n, np.nan), dS_sub=np.zeros(n), closure=np.zeros(n),
                          far_wet=np.full(n, np.nan), far_dry=np.full(n, np.nan), s_sum=np.zeros(n), u_sum=np.zeros(n), **self._part_zeros())
        ks = [k for k in sorted(contacts) if wet_only_flux is None or k in wet_only_flux]
        if not ks:
            return E, Ew, Ed, F, states, wets
        idx, kind, val, far, src = [], [], [], [], []
        for k in ks:
            info, seg = contacts[k][4], self._k1seg[k]
            kd, vl = info["kind"].copy(), info["val"].astype(float).copy()
            if wet_only_flux is not None:
                prop, hm, A = self._k1_E[k], info["wet"], seg["area"]
                tot = float(prop[hm].sum())
                share = prop[hm] / tot if tot != 0.0 else A[hm] / A[hm].sum()
                vl[hm] = wet_only_flux[k] * share / A[hm]                   # m/d per unit wall area
                vl[~hm] = prop[~hm] / A[~hm]
                kd[:] = K_FLUX
            states[k] = (self.subs[net.segments[k].sid].state(), None)
            idx.append(seg["idx"]); kind.append(kd); val.append(vl); far.append(info["far"])
            src.append(info.get("src", np.zeros(seg["idx"].size)))
        idx = np.concatenate(idx)
        I0, F0, S0 = self.k1.I_wall[idx].copy(), self.k1.I_far[idx].copy(), self.k1.storage_cols(idx)
        Is0 = self.k1.I_src[idx].copy()
        self.k1.advance(idx, dt, np.concatenate(kind), np.concatenate(val), np.concatenate(far),
                        src=(np.concatenate(src) if self.contact == "K2" else None), dt_max_frac=self.submodel_dt_frac)
        dI, dF, dS = self.k1.I_wall[idx] - I0, self.k1.I_far[idx] - F0, self.k1.storage_cols(idx) - S0
        dIs = self.k1.I_src[idx] - Is0
        o = 0
        for k in ks:
            seg, (bc, wf, fw, fd, info, _u) = self._k1seg[k], contacts[k]
            m = seg["idx"].size
            A = seg["area"]
            Ecol = dI[o:o + m] * A / dt
            self._k1_E[k] = Ecol
            hm = info["wet"]
            Ew[k], Ed[k], E[k] = float(Ecol[hm].sum()), float(Ecol[~hm].sum()), float(Ecol.sum())
            F[k] = float((dF[o:o + m] * A).sum() / dt)
            wets[k] = wf
            if bc[0] == "head":
                self._diag["head"][k] = bc[1]
            self._diag["far_wet"][k], self._diag["far_dry"][k] = fw, fd
            L2 = 2.0 * net.segments[k].L
            self._diag["s_sum"][k], self._diag["u_sum"][k] = float(A[hm].sum() / L2), float(A[~hm].sum() / L2)
            self._diag["dS_sub"][k] = float((dS[o:o + m] * A).sum())
            self._diag["closure"][k] = float(self.k1.ledger_closure(seg["idx"]).max())
            sl = self.part_slices[k]                                    # W4b-2n M29 (d): per column
            self._diag["part_dS"][sl] = dS[o:o + m] * A
            self._diag["part_Q"][sl] = dI[o:o + m] * A
            self._diag["part_F"][sl] = dF[o:o + m] * A
            self._diag["part_src"][sl] = dIs[o:o + m] * A
            o += m
        return E, Ew, Ed, F, states, wets

    def _place_k1(self, src, k, sid):
        """K1's placement of segment k's last accepted per-column exchange: under M23 each wall's columns into ITS layer of the
        kernel cells on its own side; otherwise each layer's total split equally over the segment's kernel cells (the
        lumped convention's spread)."""
        seg, Ecol, nK = self._k1seg[k], self._k1_E[k], self._kK.size
        if self.footprint_sealed:
            for side in (0, 1):
                cells = seg["sides"][side]["kernel"]
                for (j, i) in cells:
                    src[self._kK, j, i] += Ecol[side * nK:(side + 1) * nK] / len(cells)
        else:
            lay = Ecol[:nK] + Ecol[nK:]
            cells = self._place[sid]
            for (j, i) in cells:
                src[self._kK, j, i] += lay / len(cells)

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

    def _far_cells(self, sid):
        return self.far_field["cells"][sid] if self.far_field is not None else self.seg_kernel[sid]

    def _far_psi(self, sid):
        """The far cells' pressure per band layer, averaged over the cells: at the layers' local depths (W4b-1b), or with
        `elevation` at the fill layers' ELEVATIONS -- each cell read at depth c_k + dz_cell (W4b-1c §2.1)."""
        if sid in getattr(self, "drywells", {}):                       # W4b-2 M5: the slices' own layers
            return self._dw_far(self.drywells[sid])
        if getattr(self, "contact", "lumped") != "lumped" and hasattr(self, "_k1seg"):     # K1: per side wall, per layer below the top
            seg = self._k1seg[self._k_of_sid[sid]]
            return np.concatenate([np.array([self.host.psi_at([c], self._cK + dz)[0] for c, dz in zip(sd["far"], sd["dz"])]).mean(axis=0)
                                   for sd in seg["sides"]])
        cells = self._far_cells(sid)
        if not self.elevation:
            return np.asarray(self.host.psi_layers(cells), float)
        return np.array([self.host.psi_at([c], self._c + dz)[0] for c, dz in zip(cells, self._dz[sid])], float).mean(axis=0)

    def layer_weights(self, seg, V):
        """(s_k, u_k, p_k) over the host's band layers for the fill level of segment `seg` at volume V (module
        docstring): the WET thickness (submerged, plus the fill's own capillary fringe -- the layers where the fill's
        hydrostatic pressure p_k >= h_ae,f are saturated fill in pressure continuity with the soil; W4b-1b prereg §6
        deviation 1), the dry thickness above it, and p_k = the fill's hydrostatic pressure at the layer centre."""
        d = seg.h_of_V(V) - seg.z_bed if V > 0.0 else 0.0
        z_f = seg.D - d
        z_top_wet = max(z_f + self.h_ae_f, 0.0)                     # h_ae_f < 0: the fringe's top, above the free surface
        top, bot = self._c - 0.5 * self._t, self._c + 0.5 * self._t
        s = np.clip(bot - z_top_wet, 0.0, self._t)
        u = self._t - s
        # each part's pressure at its own midpoint (hydrostatic within the layer): exact in equilibrium, and the only
        # way a layer straddling the fringe's top is read consistently on both sides
        mid_wet = 0.5 * (np.maximum(top, z_top_wet) + bot)
        mid_dry = 0.5 * (top + np.minimum(bot, z_top_wet))
        self._off_wet, self._off_dry = mid_wet - self._c, mid_dry - self._c
        return s, u, mid_wet - z_f

    def contacts(self, V, far=None, wl=None):
        """Per segment: (wet_bc, wet_frac, far_wet, far_dry, s_k, u_k) for this chunk's boundaries. `far` (W4b-1d): a
        {sid: band-layer pressures} override of the host's chunk-start reading -- the interface loop's iterate. `wl` (W4b-2w M32):
        the segment indices at V <= 0 that take the water-limited contact, the head contact at zero depth."""
        if far is not None and self.mapping != "layers":
            raise ValueError("a far override needs mapping='layers'")
        if self.contact != "lumped":
            return self._contacts_k1(V, far)
        out = {}
        for k, seg in enumerate(self.net.segments):
            if seg.sid not in self.subs:
                continue
            z0 = wl is not None and k in wl and V[k] <= 0.0            # W4b-2w M32
            if seg.sid in self.drywells:                                  # W4b-2 M5
                out[k] = self._contacts_dw(k, seg, V, far, wl=z0)
                continue
            bc, wet = self._wall_bc(seg, V[k])
            if self.mapping == "band":
                pf = self._psi_far(seg.sid)
                out[k] = (bc, wet, pf, pf, None, None)
                continue
            s, u, p = self.layer_weights(seg, V[k])
            if V[k] > 0.0 or z0:                                  # the wet contact's area includes the fringe (capped at the wall)
                d = seg.h_of_V(V[k]) - seg.z_bed if not z0 else 0.0
                wet = min((2 * min(d - self.h_ae_f, seg.D) + seg.w) / (2 * seg.D + seg.w), 1.0) if seg.kind == "channel" else min((d - self.h_ae_f) / seg.D, 1.0)
            psi = self._far_psi(seg.sid) if far is None else np.asarray(far[seg.sid], float)
            if self.far_field is not None and self.far_field.get("weights") == "uniform":
                pass                                                  # the layer values are what they are; weights are the contact's
            S, U = float(s.sum()), float(u.sum())
            # W4b-1c prereg §7 deviation 6: the wall's parts follow the band's partition -- no dry band thickness means no dry
            # contact (wet = 1: otherwise the dry sub-model ran on a no-flow far boundary and shed its own initial water
            # into the fill), no submerged thickness means no submerged contact
            if U <= 0.0:
                if self.contact_override == "registered":             # W4b-2t M36: "area" / "off" keep the physical fraction
                    wet = 1.0
            elif S <= 0.0:
                wet = 0.0
            far_wet = float((s * (psi + self._off_wet)).sum() / S) if S > 0 else float("nan")
            far_dry = float((u * (psi + self._off_dry)).sum() / U) if U > 0 else float("nan")
            if S > 0 and (V[k] > 0.0 or z0):
                bc = ("head", float((s * p).sum() / S))
            else:
                bc = ("noflow", None)
            out[k] = (bc, wet, far_wet, far_dry, s, u)
        return out

    def _dry_closed(self, ct):
        """W4b-2t M36: the lumped dry model is closed (a no-flow wall) where the band has no dry thickness, unless the probe's
        'off' rule runs. Under 'registered' U <= 0 implies wet = 1, so the wall is the registered one bit for bit."""
        return self.contact_override != "off" and ct[5] is not None and float(ct[5].sum()) <= 0.0

    def _dry_walls(self, ct):
        """W4b-2t M36: the dry model's wall and far as applied -- ('noflow' if closed or wet >= 1 - 1e-12, else 'seepage';
        'dirichlet' where far_dry is finite, else 'noflow')."""
        wall = "noflow" if (self._dry_closed(ct) or float(ct[1]) >= 1.0 - 1e-12) else "seepage"
        return wall, ("dirichlet" if np.isfinite(ct[3]) else "noflow")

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
        if self.min_chunk_frac is not None:                       # M25: the remainder to the next boundary
            r = t_end - t
            for ts in self.switch_times:
                if ts > t + 1e-12:
                    r = min(r, ts - t)
                    break
            dt = 0.5 * r if dt < r < (1.0 + self.min_chunk_frac) * dt else min(dt, r)
        else:
            for ts in self.switch_times:
                if ts > t + 1e-12:
                    dt = min(dt, ts - t)
                    break
            dt = min(dt, t_end - t)
        quantize = getattr(self.host, "quantize", None)
        if quantize is not None:
            dt = float(quantize(dt))
        return dt

    def _advance_submodels(self, dt, V, contacts, wet_only_flux=None, only=None, wet_profile=None):
        """Advance every segment's sub-model(s) over dt with the contact boundaries from `contacts(V)`. Returns
        (E proposed per segment [m^3/d, + = leaving the segment into the soil], E_wet, E_dry, far rate, per-segment
        states before the advance, wet fractions). wet_only_flux[k] (m^3/d) re-advances segment k's WET model under
        a flux wall instead of its head. `only` (W4b-2w M32): advance these segment indices only (term 4's re-advance)."""
        if self.contact != "lumped":
            return self._advance_k1(dt, V, contacts, wet_only_flux)
        net = self.net
        n = net.n
        if wet_only_flux is None and only is None:
            self._prof = {}                                       # W4b-2c M34: this iterate's contact marches
        E, Ew, Ed, F = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
        states, wets = {}, np.zeros(n)
        self._diag = dict(head=np.full(n, np.nan), dS_sub=np.zeros(n), closure=np.zeros(n),
                          far_wet=np.full(n, np.nan), far_dry=np.full(n, np.nan), s_sum=np.zeros(n), u_sum=np.zeros(n), **self._part_zeros())
        frac = self.submodel_dt_frac
        for k, s in enumerate(net.segments):
            if s.sid not in self.subs or s.sid in self.drywells or (wet_only_flux is not None and k not in wet_only_flux) \
                    or (only is not None and k not in only):
                continue                                   # a re-advance touches the flagged segments only (drywells below)
            m = self.subs[s.sid]
            bc, wet, far_wet, far_dry, sk, uk = contacts[k]
            wets[k] = wet
            if bc[0] == "head":
                self._diag["head"][k] = bc[1]
            self._diag["far_wet"][k], self._diag["far_dry"][k] = far_wet, far_dry
            if sk is not None:
                self._diag["s_sum"][k], self._diag["u_sum"][k] = float(sk.sum()), float(uk.sum())
            far = ("dirichlet", far_wet) if np.isfinite(far_wet) else ("noflow", None)
            states[k] = (m.state(), self.dry[s.sid].state() if s.sid in self.dry else None)
            S0w = m.storage
            I0, F0 = m.I_wall, m.I_far
            if self.water_limited:                                # W4b-2w M33: the booked march's margin at the contact's head
                m.monitor = WallMonitor(m.soil, m.A_wall, m.d_w, p0=(bc[1] if bc[0] == "head" else None))
            if wet_only_flux is not None and k in wet_only_flux and wet_profile is not None and k in wet_profile:
                rp = wet_profile[k]                                          # W4b-2c M34: the capped wall's replay
                self._m34_sub[k] = m.replay(rp["h"], rp["walls"], far, m.t + dt, rp["carry"])
            elif wet_only_flux is not None and k in wet_only_flux:
                q0 = wet_only_flux[k] / (s.L * wet) if wet > 0 else 0.0     # face rate per unit axial length
                if getattr(m, "steplog", None) is not None:                 # W4b-2i M40
                    m.steplog.role = "flux"
                m.advance_to(m.t + dt, wall=("flux", q0), far=far, dt_max_frac=frac)
            else:
                rec_on = self.correction_wall == "capped"
                if rec_on:                                                   # W4b-2c M34: the contact march's steps (a diagnostic)
                    m.recorder = []
                m.advance_to(m.t + dt, wall=bc, far=far, dt_max_frac=frac)
                if rec_on:
                    rc = m.recorder
                    m.recorder = None
                    self._prof[k] = dict(h=np.array([x[0] for x in rc], float), Q=np.array([x[1] for x in rc], float), carry=float(m.dt))
            Ew[k] = (m.I_wall - I0) * m.A_wall * s.L * wet / dt
            F[k] = (m.I_far - F0) * m.A_wall * s.L * wet / dt
            self._diag["dS_sub"][k] = (m.storage - S0w) * s.L * wet          # per unit axial length x length x the part's share
            self._diag["closure"][k] = m.ledger_closure
            o_p = self.part_slices[k].start                                   # W4b-2n M29 (d): the wet model
            self._diag["part_dS"][o_p] = (m.storage - S0w) * s.L * wet
            self._diag["part_Q"][o_p] = (m.I_wall - I0) * m.A_wall * s.L * wet
            self._diag["part_F"][o_p] = (m.I_far - F0) * m.A_wall * s.L * wet
            if s.sid in self.dry:
                md = self.dry[s.sid]
                I0d, F0d = md.I_wall, md.I_far
                S0d = md.storage
                dry_bc = ("noflow", None) if self._dry_walls(contacts[k])[0] == "noflow" else ("seepage", self.h_ae_f)   # W4b-2t M36
                far_d = ("dirichlet", far_dry) if np.isfinite(far_dry) else ("noflow", None)
                if self.water_limited:
                    md.monitor = WallMonitor(md.soil, md.A_wall, md.d_w)
                md.advance_to(md.t + dt, wall=dry_bc, far=far_d, dt_max_frac=frac)
                Ed[k] = (md.I_wall - I0d) * md.A_wall * s.L * (1.0 - wet) / dt   # <= 0 by the seepage rule
                F[k] += (md.I_far - F0d) * md.A_wall * s.L * (1.0 - wet) / dt
                self._diag["dS_sub"][k] += (md.storage - S0d) * s.L * (1.0 - wet)
                self._diag["closure"][k] = max(self._diag["closure"][k], md.ledger_closure)
                self._diag["part_dS"][o_p + 1] = (md.storage - S0d) * s.L * (1.0 - wet)        # the dry model
                self._diag["part_Q"][o_p + 1] = (md.I_wall - I0d) * md.A_wall * s.L * (1.0 - wet)
                self._diag["part_F"][o_p + 1] = (md.I_far - F0d) * md.A_wall * s.L * (1.0 - wet)
            if self.water_limited:                                # W4b-2w M33: the booked march's monitors, in m^3 by their scales
                md_ = self.dry.get(s.sid)
                self._mon[k] = dict(wet=m.monitor, wet_scale=s.L * wet, dry=(md_.monitor if md_ is not None else None),
                                    dry_scale=s.L * (1.0 - wet), dry_dI=((md_.I_wall - I0d) if md_ is not None else None))
                m.monitor = None
                if md_ is not None:
                    md_.monitor = None
            E[k] = Ew[k] + Ed[k]
        if self.drywells:
            self._advance_dw(dt, contacts, wet_only_flux, E, Ew, Ed, F, states, wets, only=only, wet_profile=wet_profile)
        return E, Ew, Ed, F, states, wets

    # ---- W4b-1d (prereg 2026-09-29 §2.3-2.4): the chunk's pieces, so the interface loop can repeat them ----------------
    def _iterate(self, dt, V, inflow, V_mid, far):
        """One interface iterate: the contacts at (V_mid, far), every sub-model advanced from its chunk-start state, the
        network from V under E. Returns (cts, E, Ew, Ed, F, states, wets, res)."""
        if self.water_limited:
            return self._iterate_wl(dt, V, inflow, V_mid, far)
        cts = self.contacts(V_mid, far=far)
        tw = time.perf_counter()
        E, Ew, Ed, F, states, wets = self._advance_submodels(dt, V_mid, cts)
        self.timing["submodels"] += time.perf_counter() - tw; tw = time.perf_counter()
        res = self.solver.run(V, t_end=dt, dt=dt / self.substeps, inflow=lambda tt: inflow, exchange=lambda tt, h: E)
        self.timing["network"] += time.perf_counter() - tw
        return cts, E, Ew, Ed, F, states, wets, res

    # ---- W4b-2w M32 (prereg 2026-10-13 §2.2 as amended §8-3): the branch at exact zero ----------------------------------------
    def _wl_eligibility(self, V, inflow, Vp):
        """Sigma's terms 1-3 per segment, each compared with exact 0: the chunk-start storage V, the prescribed inflow, and a
        network transfer at the trial heads h(V+) -- (a) the link flow toward k [m^3/d, a rate], (b) route eligibility: k is the
        solver's sink (through full targets) of a segment with V+ >= V_max (a Boolean, never a rate). `sel` = any term. Term 4
        (the soil, channels only) needs the empty prepass (`_iterate_wl`)."""
        net = self.net
        V, I, Vp = (np.asarray(x, float) for x in (V, inflow, Vp))
        full = Vp >= net.V_max() * (1.0 - 1e-12)                  # the coupler's fullness convention (`_contacts_dw`)
        h = net.h_of_V(Vp)
        link_in = np.zeros(net.n)
        if net.links:
            for q, ln in zip(net.link_flows(h)[0], net.links):
                if q > 0.0:
                    link_in[ln.j] += q
                elif q < 0.0:
                    link_in[ln.i] -= q
        route = np.zeros(net.n, bool)
        for f in self.solver._route:
            if full[f]:
                route[self.solver._sink(f, full)] = True
        sel = (V > 0.0) | (I > 0.0) | (link_in > 0.0) | route
        return dict(V0=V.copy(), I=I.copy(), link_in=link_in, route=route, full=full, sel=sel)

    def _merge_diag(self, keep, ks):
        """Keep `self._diag` for the segments `ks` (and their parts), the rest from `keep` (a partial re-advance resets it)."""
        n = self.net.n
        mask = np.zeros(n, bool); mask[list(ks)] = True
        pmask = np.zeros(len(self.part_names), bool)
        for k in ks:
            pmask[self.part_slices[k]] = True
        self._diag = {kk: np.where(pmask if kk.startswith("part_") else mask, v, keep[kk]) for kk, v in self._diag.items()}

    def _iterate_wl(self, dt, V, inflow, V_mid, far):
        """`_iterate` with M32: the trial projected (V+ = max(V_mid, 0)); an eligible segment at V+ = 0 takes WL, the head contact
        at zero depth; the others at V+ = 0 the registered empty contact, whose advance is the prepass of term 4 -- a channel whose
        dry model booked a gain (Ed < 0) is restored and re-advanced on WL. A drywell's term 4 is not applied (§8-3: its zero-depth
        head changes the bottom slice's kind and its slices share one step); its prepass gain is archived. The selector is a
        function of (V, inflow, V+) and the restored states only, so a re-evaluation reproduces it."""
        net = self.net
        Vp = np.maximum(np.asarray(V_mid, float), 0.0)
        has = np.array([s.sid in self.subs for s in net.segments])
        el = self._wl_eligibility(V, inflow, Vp)
        zero = has & (Vp == 0.0)
        wl = set(np.flatnonzero(zero & el["sel"]).tolist())
        cts = self.contacts(Vp, far=far, wl=wl)
        self._mon = {}
        tw = time.perf_counter()
        E, Ew, Ed, F, states, wets = self._advance_submodels(dt, Vp, cts)
        cand = [int(k) for k in np.flatnonzero(zero & ~el["sel"]) if net.segments[k].sid not in self.drywells]
        Ed_pre = {k: float(Ed[k]) for k in cand}
        dry_pre = {k: self._mon[k]["dry_dI"] for k in cand if k in self._mon}
        sg_empty = {int(k): float(np.minimum(self.drywells[net.segments[k].sid]["E"], 0.0).sum())
                    for k in np.flatnonzero(zero & ~el["sel"]) if net.segments[k].sid in self.drywells}
        t4 = [k for k in cand if net.segments[k].sid in self.dry and Ed[k] < 0.0]
        if t4:
            for k in t4:
                for mm in (self.subs[net.segments[k].sid], self.dry[net.segments[k].sid]):   # W4b-2i M40: the march was the prepass
                    if mm.steplog is not None:
                        mm.steplog.relabel_last("prepass")
                self.subs[net.segments[k].sid].restore(states[k][0])
                self.dry[net.segments[k].sid].restore(states[k][1])
            wl |= set(t4)
            cts = self.contacts(Vp, far=far, wl=wl)
            keep = {kk: v.copy() for kk, v in self._diag.items()}
            E2, Ew2, Ed2, F2, _st, w2 = self._advance_submodels(dt, Vp, cts, only=set(t4))
            self._merge_diag(keep, t4)
            for k in t4:
                E[k], Ew[k], Ed[k], F[k], wets[k] = E2[k], Ew2[k], Ed2[k], F2[k], w2[k]
        self.timing["submodels"] += time.perf_counter() - tw; tw = time.perf_counter()
        branch = [(None if not has[k] else ("head" if Vp[k] > 0.0 else ("wl" if k in wl else "empty"))) for k in range(net.n)]
        cf = {}
        if self.wet_gain_diag:                                    # W4b-2c M35 (item 2): a diagnostic on copies; nothing changes
            emp = [k for k in range(net.n) if branch[k] == "empty" and net.segments[k].sid not in self.drywells]
            if emp:
                cts_cf = self.contacts(Vp, far=far, wl=set(emp))
                for k in emp:
                    cf[k] = self._wet_gain_cf(k, dt, states[k][0], cts_cf[k])
        self.wl_eval = dict(el=el, Vp=Vp, branch=branch, sigma=[int(bool(el["sel"][k]) or k in t4) for k in range(net.n)],
                            Ed_pre=Ed_pre, dry_pre=dry_pre, sg_empty=sg_empty, t4=list(t4), cf=cf)
        res = self.solver.run(V, t_end=dt, dt=dt / self.substeps, inflow=lambda tt: inflow, exchange=lambda tt, h: E)
        self.timing["network"] += time.perf_counter() - tw
        return cts, E, Ew, Ed, F, states, wets, res

    def _fb_update(self, V_mid, om, V_mid_out):
        """The interface update of the fill trial; with M32 projected onto V >= 0 (a nonnegative update unchanged, bit for bit)."""
        x = V_mid + om * (V_mid_out - V_mid)
        return np.maximum(x, 0.0) if self.water_limited else x

    def _wl_record(self, dt, inflow, E, accepted, proposal, wets, res, cts=None, Ew=None, Ed=None):
        """M33 (prereg 2026-10-13 §2.7 as amended §8): the evaluation's `wl` block, per segment -- the branch; sigma's terms as
        values (`eligibility`, separate from the booked sources); the books from the solver's own result (`segment_books`) with the
        sub-models' directional volumes (G, the wet wall in / out); the supply-limited condition on every step of the booked march
        (`pressure`); the correction and the transfer agreement; for a drywell its slices; the host placement per band layer
        [m^3/d] (`_host_step`'s rule: Ew s / S + Ed u / U; a drywell's slice exchange in its own layers)."""
        net = self.net
        ev = self.wl_eval
        n = net.n
        el = ev["el"]
        b = segment_books(net, res, inflow)
        nr = b.pop("newton_resid_max")
        G, w_in, w_out = [0.0] * n, [0.0] * n, [0.0] * n
        pres = {key: [None] * n for key in ("p0", "m_max", "t_max", "q_at", "Qcap_at", "q_end", "Qcap_end", "sign_q", "sign_Qcap", "ok", "slice")}
        pres["n_steps"], pres["n_viol"] = [0] * n, [0] * n
        slices, dry_sel = [None] * n, [None] * n
        for k, mon in self._mon.items():
            if "stack" in mon:
                st, sc, hm = mon["stack"], mon["scale"], mon["head"]
                gi, go = st.gross_in * sc, st.gross_out * sc
                w_in[k], w_out[k], G[k] = float(gi[hm].sum()), float(go[hm].sum()), float(go[~hm].sum())
                slices[k] = dict(head=[bool(x) for x in hm], gross_in=[float(x) for x in gi], gross_out=[float(x) for x in go], shares=mon["shares"])
                hs = np.flatnonzero(hm)
                if hs.size:
                    j = int(hs[np.argmax(np.where(np.isfinite(st.m_max[hs]), st.m_max[hs], -np.inf))])
                    sm = st.summary(j)
                    for key in pres:
                        if key in sm:
                            pres[key][k] = sm[key]
                    pres["ok"][k] = bool(all(st.n_viol[hs] == 0))
                    pres["n_viol"][k] = int(st.n_viol[hs].sum())
                    pres["n_steps"][k] = int(st.n[hs].max())
                    pres["slice"][k] = j
                continue
            sm = mon["wet"].summary(0)
            for key in pres:
                if key in sm:
                    pres[key][k] = sm[key]
            w_in[k], w_out[k] = sm["gross_in"] * mon["wet_scale"], sm["gross_out"] * mon["wet_scale"]
            if mon["dry"] is not None:
                G[k] = float(mon["dry"].gross_out[0] * mon["dry_scale"])
                dry_sel[k] = mon["dry_dI"]
        placement = [None] * n
        if cts is not None and Ew is not None:
            for k, sg in enumerate(net.segments):
                if k not in cts:
                    continue
                if sg.sid in self.drywells:
                    placement[k] = [float(x) for x in self.drywells[sg.sid]["E"]]
                    continue
                sk, uk = cts[k][4], cts[k][5]
                if sk is None:
                    continue
                wsum, usum = float(sk.sum()), float(uk.sum())
                lay = np.zeros(len(sk))
                if wsum > 0:
                    lay += Ew[k] * sk / wsum
                if usum > 0:
                    lay += Ed[k] * uk / usum
                placement[k] = [float(x) for x in lay]
        Ep = np.asarray(E if proposal is None else proposal["E"], float)
        f = lambda a: [float(x) for x in a]
        out = dict(version=1, kind=[s.kind for s in net.segments], branch=list(ev["branch"]), sigma=list(ev["sigma"]),
                    eligibility=dict(V0=f(el["V0"]), I_dt=f(el["I"] * dt), link_in=f(el["link_in"]), route=[bool(x) for x in el["route"]],
                                     Ed_prepass=[ev["Ed_pre"].get(k) for k in range(n)], soil_gain_empty=[ev["sg_empty"].get(k) for k in range(n)]),
                    books=dict(b, G=G, wet_in=f(w_in), wet_out=f(w_out)), pressure=pres,
                    corrected=[bool(x) for x in (Ep != np.asarray(E, float))],
                    transfer_gap_m3=f(np.abs(np.asarray(E, float) - np.asarray(accepted, float)) * dt), newton_resid_max=nr,
                    dry_per_area=dict(prepass=[ev["dry_pre"].get(k) for k in range(n)], selected=dry_sel), slices=slices, placement=placement)
        if self.wet_gain_diag:                                    # W4b-2c M35 (off: no key, the block unchanged)
            out["wet_gain_cf"] = [(dict(ev["cf"][k]) if k in ev["cf"] else None) for k in range(n)]
        return out

    def _fb_iterate(self, dt, r, V, inflow, V_mid, Psi, host_step, q_hat, cells_all, on_fail=None):
        """One iterate of the interface loop (W4b-1d M15), the loop's own body -- shared with W4b-2e M31's map probe, so the two
        cannot drift apart (prereg 2026-10-11 §2.2). The contacts at (V_mid, Psi) and every sub-model from its CURRENT state (the
        caller restores the chunk-start state), the network from V, the availability correction; with `host_step` the host's
        chunk and the far pressures it leaves (the caller restores the host). `on_fail(err)` sees a sub-model / network failure
        before it is re-raised. Returns the iterate's pieces and its residual vector rvec [scaled by tol_p]."""
        try:
            cts, E, Ew, Ed, F, states, wets, res = self._iterate(dt, V, inflow, V_mid, Psi)
        except RuntimeError as err:
            if on_fail is not None:
                on_fail(err)
            raise
        prop = dict(E=E.copy(), Ew=Ew.copy(), Ed=Ed.copy(), F=F.copy())          # the PRE-correction proposal (archive schema 2)
        part_F_prop = np.array(self._diag["part_F"], float).copy() if "part_F" in self._diag else None   # W4b-2t M37 (probe detail)
        E, Ew, Ed, F, gap_chunk, gap_after, accepted, proposed = self._correct(dt, V_mid, cts, E, Ew, Ed, F, states, res)
        V_end = res.V[-1]
        hs = None
        if host_step:
            hs = self._host_step(dt, r, V_end, res.overflow_cum[-1] / dt, accepted, Ew, Ed, cts, q_hat, cells_all)
            Psi_out = {sid: np.array(self._far_psi(sid), float) for sid in Psi}
        else:
            Psi_out = Psi
        V_mid_out = 0.5 * (V + V_end)
        tol_p = float(self.feedback["tol_p"])
        rvec = (self.net.h_of_V(V_mid_out) - self.net.h_of_V(V_mid)) / tol_p          # the wall head's residual [m / tol]
        if host_step:
            rvec = np.concatenate([rvec] + [(Psi_out[sid] - Psi[sid]) / tol_p for sid in Psi])
        return dict(cts=cts, E=E, Ew=Ew, Ed=Ed, F=F, states=states, wets=wets, res=res, proposal=prop, gap_chunk=gap_chunk,
                    gap_after=gap_after, accepted=accepted, proposed=proposed, hs=hs, Psi_out=Psi_out, V_mid_out=V_mid_out, rvec=rvec, tol_p=tol_p,
                    part_F_prop=part_F_prop)

    def _m47_plan(self, dt, V, cells_all, exch_rate=None):
        """W4b-2d M47 (prereg §10-1, amended §12-1): the planned capture P_k per segment [m^3], a predictor at the chunk-start state -- per
        sump cell min(pond / dt, cap) * dt * area with the host step's cap at the network state V, the policy scale 1. Under
        capacity_law 'axial' (M24) the cap adds the links' net outflow at V and the positive part of `exch_rate`, the last booked exchange
        [m^3/d per segment] (zeros: none booked yet). The iteration books the cap the host evaluates."""
        host, net = self.host, self.net
        area = host.area
        h_now = net.h_of_V(V)
        q_out_now, _ = net.outlet_flows(h_now)
        axial = self.capacity_law == "axial"
        q_link_in = net.net_link_inflow(h_now) if axial else None
        ex = np.zeros(net.n) if exch_rate is None else np.asarray(exch_rate, float)
        refresh = self.drain_pieces > 1 and self.drain_mode == "refresh"            # W4b-2g §10-4: the no-arrival recurrence
        ds = host.piece_lengths(dt) if refresh else None
        P = {}
        for k, s in enumerate(net.segments):
            cs = self.seg_sump.get(s.sid, [])
            if not cs:
                P[s.sid] = 0.0
                continue
            q_out_seg = float(sum(q_out_now[m] for m, (idx, _o) in enumerate(net.outlets) if idx == k))
            if axial:                                             # the host step's M24 cap, at the chunk-start state
                q_extra = max(-float(q_link_in[k]), 0.0) + max(float(ex[k]), 0.0)
                cap = ((s.V_max - V[k]) / dt + q_out_seg + q_extra) / (len(cs) * area)
            else:
                cap = ((s.V_max - V[k]) / dt + q_out_seg) / (len(cs) * area)      # m/d per cell
            if refresh:
                tot = 0.0
                for c in cs:
                    W = float(host.pond[c])
                    for d in ds:
                        req = min(W / d, max(cap, 0.0))
                        spill = 0.0
                        if self.spill_to and c in self.spill_to:
                            rim = (self.d_s_full if req * d < W * (1 - 1e-9) else self.d_s) if self.d_s is not None else 0.0
                            spill = max(W - req * d - rim, 0.0) / d
                        tot += req * d * area
                        W = W - (req + spill) * d
                P[s.sid] = float(tot)
            else:
                P[s.sid] = float(sum(min(host.pond[c] / dt, max(cap, 0.0)) for c in cs) * dt * area)
            if not np.isfinite(P[s.sid]):
                raise RuntimeError(f"interface: a nonfinite planned capture {P[s.sid]!r} m^3 at segment {s.sid} (W4b-2d M47)")
        return P

    def _m47_books(self, dt, hs, captured, A, carry):
        """W4b-2d M47 (prereg §10-2, §10-3): one iterate's books from its checked read-back -- the capture R per segment, the clipped
        target max(R + c, 0), the capture residual max_seg |A - target| [m^3] and the evaluated drain [m^3]."""
        area = self.host.area
        R, target, drain = {}, {}, {}
        for s in self.net.segments:
            cs = self.seg_sump.get(s.sid, [])
            R[s.sid] = float(sum(captured[c] for c in cs))
            if not np.isfinite(R[s.sid]):                         # a failure before the commit point (§10-6, §11-3)
                raise RuntimeError(f"interface: a nonfinite capture {R[s.sid]!r} m^3 at segment {s.sid} (W4b-2d M47)")
            target[s.sid] = max(R[s.sid] + carry[s.sid], 0.0)
            drain[s.sid] = float(sum(hs["drain"][c] for c in cs) * dt * area)
        gaps = {sid: abs(A[sid] - target[sid]) for sid in A}
        sid_max = max(gaps, key=lambda q: gaps[q]) if gaps else None
        resid = float(gaps[sid_max]) if gaps else 0.0
        sids = [s.sid for s in self.net.segments]
        rec = dict(delivered_m3=[float(A[q]) for q in sids], capture_m3=[float(R[q]) for q in sids],
                   carry_in_m3=[float(carry[q]) for q in sids], target_m3=[float(target[q]) for q in sids],
                   drain_evaluated_m3=[float(drain[q]) for q in sids], cap_resid_m3=resid,
                   cap_resid_scaled=resid / self.m47_tol_cap, converged_capture=bool(resid / self.m47_tol_cap <= 1.0),
                   cap_limiting=(None if sid_max is None else f"capture:{sid_max}"), tol_cap_m3=float(self.m47_tol_cap))
        return R, target, rec

    def _aitken(self, om, r_prev, rvec):
        """The Aitken weight with the loop's clamp (W4b-2e M30: feedback['clamp']; absent: aitken_omega's own, bit-identical)."""
        fb = self.feedback
        return aitken_omega(om, r_prev, rvec) if "clamp" not in fb else aitken_omega(om, r_prev, rvec, clamp=fb["clamp"])

    def _probe(self, fn, k, t, dt, r, V, inflow, states0, snap, Psi0, q_hat, cells_all):
        """W4b-2e M31 (prereg 2026-10-11 §2.2): the interface map at this chunk's attempt-0 state. `fn(evaluate, info)` is called
        once. evaluate(V_mid, Psi, host=True) runs the loop's own iterate body (`_fb_iterate`) from the chunk-start state -- every
        sub-model restored before, the host restored after a host evaluation -- and returns M17's record of it, with
        `probe` = {index, host} and `it` None (not a loop iterate). host=False is the local map: Psi_out = Psi, the residual's fill
        part alone. info: k, t, dt, rain, V, inflow, Psi0 (the chunk-start far pressures) and the residual's names. Nothing is
        booked: no iterate archived or emitted, no chunk committed, no series row, no ledger; the sub-models and the host are
        left at the chunk start -- after a failed evaluation too (review 2026-10-12 §4: the host is restored, its run files
        stay on disk, and the evaluation's own exception is raised, a failed restore attached as a note). `probe.index` counts
        the evaluations that reached the iterate, failed ones included. Returns fn's value.
        W4b-2t M37 (prereg 2026-10-15 §2.2): evaluate(..., override=None) runs that one evaluation under contact_override = override
        ('registered' | 'area' | 'off'; None = the coupler's own, bit-identical to W4b-2e's evaluate) and restores the coupler's own
        setting after it, after a failed evaluation too; each probe record gains `detail` (`_probe_detail`; loop records have
        none), and info gains U_of(k, V) = the band's dry thickness of segment k at volume V by `layer_weights` (a pure read)."""
        net = self.net
        n_far = sum(np.asarray(v).size for v in Psi0.values())
        names = self._resid_names(Psi0, net.n + n_far)
        count = [0]

        def evaluate(V_mid, Psi, host=True, override=None):
            if override not in (None, "registered", "area", "off"):
                raise ValueError(f"probe override must be None|registered|area|off, not {override!r}")
            if override in ("area", "off") and (self.mapping != "layers" or self.contact != "lumped"):
                raise ValueError(f"probe override {override!r} needs mapping='layers' and contact='lumped'")
            own = self.contact_override                                   # W4b-2t M37: restored after this evaluation
            rule = own if override is None else override
            try:
                self.contact_override = rule
                return _evaluate(V_mid, Psi, host, rule)
            finally:
                self.contact_override = own

        def _evaluate(V_mid, Psi, host, rule):
            if host and snap is None:
                raise ValueError("a host evaluation needs feedback host=True (the chunk-start host snapshot)")
            Vm = np.array(V_mid, float).copy()
            if Vm.shape != (net.n,):
                raise ValueError(f"V_mid has shape {Vm.shape}, not ({net.n},)")
            Ps = {sid: np.array(Psi[sid] if sid in Psi else Psi[str(sid)], float).copy() for sid in Psi0}
            self._restore_submodels(states0)
            store0 = {kk: (float(self.subs[sg.sid].storage), (float(self.dry[sg.sid].storage) if sg.sid in self.dry else None))
                      for kk, sg in enumerate(net.segments) if sg.sid in self.subs and sg.sid not in self.drywells and self.contact == "lumped"}
            index = count[0]
            count[0] += 1
            try:
                x = self._fb_iterate(dt, r, V, inflow, Vm, Ps, bool(host), q_hat, cells_all)
                rec = self._iterate_record(self._resid_names(Ps, x["rvec"].size), k, 0, 0, t, dt, inflow, Vm, Ps, x["V_mid_out"],
                                           x["Psi_out"], x["rvec"], x["tol_p"], None, x["E"], x["Ew"], x["Ed"], x["F"], x["accepted"],
                                           x["gap_chunk"], x["wets"], x["cts"], x["res"], x["hs"], cells_all, proposal=x["proposal"])
                rec["detail"] = self._probe_detail(x, store0, dt, rule)
            except BaseException as err:
                if host:                         # review 2026-10-12 §4: a failed evaluation leaves the host at the chunk start too
                    try:
                        self.host.restore(snap, reason="probe")
                    except Exception as rerr:    # noqa: BLE001 -- the evaluation's own failure is the one raised
                        err.add_note(f"probe: the host restore after this failure also failed: {type(rerr).__name__}: {rerr}")
                raise
            rec["it"], rec["probe"] = None, dict(index=index, host=bool(host))
            if host:
                self.host.restore(snap, reason="probe")
            return rec

        def U_of(kk, Vv):
            keep = (getattr(self, "_off_wet", None), getattr(self, "_off_dry", None))
            try:
                return float(self.layer_weights(net.segments[int(kk)], float(Vv))[1].sum())
            finally:
                self._off_wet, self._off_dry = keep

        info = dict(k=int(k), t=float(t), dt=float(dt), rain=float(r), V=np.array(V, float).copy(), inflow=np.array(inflow, float).copy(),
                    Psi0={sid: np.array(v, float).copy() for sid, v in Psi0.items()}, names=list(names), names_local=list(names[:net.n]))
        if self.mapping == "layers":                                      # W4b-2t M37
            info["U_of"] = U_of
        try:
            return fn(evaluate, info)
        finally:
            self._restore_submodels(states0)

    def _probe_detail(self, x, store0, dt, rule):
        """W4b-2t M37 (prereg 2026-10-15 §2.2): per segment with a lumped contact (None elsewhere) -- the wet contact's kind and head;
        wet, S, U, far_wet, far_dry; the dry model's wall and far as applied (`_dry_walls`); the wet and dry models' storage per unit
        axial length at the chunk start (S_w0, S_d0) and after the evaluation (S_w1, S_d1: after the availability correction); L;
        the PRE-correction Ew, Ed and the far rates of the wet and dry models (F_wet, F_dry, m^3/d); and the rule used."""
        f = lambda v: (float(v) if v is not None and np.isfinite(v) else None)
        cts, prop, pF = x["cts"], x["proposal"], x["part_F_prop"]
        seg = [None] * self.net.n
        for kk, sg in enumerate(self.net.segments):
            if kk not in cts or kk not in store0 or cts[kk][5] is None:
                continue
            bc, wet, fw, fd, sk, uk = cts[kk]
            dry = self.dry.get(sg.sid)
            o = self.part_slices[kk].start
            wall, far = self._dry_walls(cts[kk])
            seg[kk] = dict(kind=bc[0], head=f(bc[1]), wet=float(wet), S=float(sk.sum()), U=float(uk.sum()), far_wet=f(fw), far_dry=f(fd),
                           dry_wall=(wall if dry is not None else None), dry_far=(far if dry is not None else None),
                           S_w0=store0[kk][0], S_w1=float(self.subs[sg.sid].storage), S_d0=store0[kk][1],
                           S_d1=(float(dry.storage) if dry is not None else None), L=float(sg.L),
                           Ew=float(prop["Ew"][kk]), Ed=float(prop["Ed"][kk]), F_wet=float(pF[o] / dt),
                           F_dry=(float(pF[o + 1] / dt) if dry is not None else None))
        return dict(override=rule, seg=seg)

    def _correct(self, dt, V, cts, E, Ew, Ed, F, states, res):
        """The availability correction (W4b-1): where the network could not give up what the sub-model proposed, the
        flagged segments' wet sub-models are re-advanced under a flux wall equal to the accepted net. Returns
        (E, Ew, Ed, F, gap_chunk, gap_after, accepted, proposed)."""
        n = self.net.n
        tw = time.perf_counter()
        self._m34, self._m34_sub = {}, {}
        capped = self.correction_wall == "capped"
        accepted = res.exchange_cum[-1] / dt                       # what the network actually gave up
        gap = E - accepted                                         # > 0 where the availability cap bound
        gap_chunk = float(np.abs(gap).sum() * dt)
        proposed = float(E.sum() * dt)                             # the sub-models' proposal, before any correction
        if self.exchange_correction and np.any(np.abs(gap) > 1e-12 * max(1.0, float(np.abs(E).max()))):
            fix, prof = {}, {}
            for k in np.flatnonzero(np.abs(gap) > 1e-12 * max(1.0, float(np.abs(E).max()))):
                if k in states:
                    self.subs[self.net.segments[k].sid].restore(states[k][0])
                    if states[k][1] is not None:
                        self.dry[self.net.segments[k].sid].restore(states[k][1])
                    for mm in (self.subs[self.net.segments[k].sid], self.dry.get(self.net.segments[k].sid)):   # W4b-2i M40
                        if mm is not None and getattr(mm, "steplog", None) is not None:
                            mm.steplog.set_last_restore("correction")
                    fix[int(k)] = float(accepted[k] - Ed[k])            # the wet wall carries the accepted net
                    if capped:                                          # W4b-2c M34: the path and, for a replay, its wall
                        rec, rp = self._m34_spec(int(k), dt, fix[int(k)], cts)
                        self._m34[int(k)] = rec
                        if rp is not None:
                            prof[int(k)] = rp
            if fix:
                diag_keep = {k: v.copy() for k, v in self._diag.items()}
                E2, Ew2, Ed2, F2, _st, _w = self._advance_submodels(dt, V, cts, wet_only_flux=fix, wet_profile=(prof or None))
                pmask = np.zeros(len(self.part_names), bool)    # W4b-2n M29 (d): the flagged segments' parts
                for kf in fix:
                    pmask[self.part_slices[kf]] = True
                for kk, v in self._diag.items():           # the re-advance reports the flagged segments; keep the rest
                    mask = np.zeros(n, bool); mask[list(fix)] = True
                    diag_keep[kk] = np.where(pmask if kk.startswith("part_") else mask, v, diag_keep[kk])
                self._diag = diag_keep
                for k in fix:
                    Ew[k], Ed[k], F[k], E[k] = Ew2[k], Ed2[k], F2[k], E2[k]
                for k, rec in self._m34.items():                         # W4b-2c M35: what the booked march delivered
                    realized = float(Ew[k] * dt)
                    rec.update(realized=realized, gap=realized - rec["W"], subdivisions=int(self._m34_sub.get(k, 0)))
                    if "slices" in rec:
                        dw = self.drywells[self.net.segments[k].sid]
                        hm = np.asarray(cts[k][4]["wet"], bool)
                        rec["slices"]["net"] = [float(x) for x in np.asarray(dw["E"], float)[hm] * dt]
            gap_after = float(np.abs(E - accepted).sum() * dt)
        else:
            gap_after = gap_chunk
        self.timing["correction"] += time.perf_counter() - tw
        return E, Ew, Ed, F, gap_chunk, gap_after, accepted, proposed

    def _m34_spec(self, k, dt, fix_k, cts):
        """W4b-2c M34 (prereg 2026-10-13 §2.2): segment k's correction path and record. A channel takes the existing wall ("mean")
        where its contact march had no step with Q <= 0 and every step's Q >= the mean rate; otherwise the capped wall's replay.
        A drywell replays (its head slices with one common c and their gains kept, its seepage slices their own march). Returns
        (record, replay spec or None)."""
        seg = self.net.segments[k]
        W = float(fix_k * dt)
        pr = self._prof.get(k)
        base = dict(path=None, c=None, W=W, G=None, P=None, realized=None, gap=None, n_steps=0, n_capped=0, n_gain=0, subdivisions=0, why=None)
        if pr is None:
            return dict(base, path="fallback", why="no contact march recorded"), None
        if seg.sid in self.drywells:
            dw = self.drywells[seg.sid]
            st = dw["stack"]
            hm = np.asarray(cts[k][4]["wet"], bool)
            if not hm.any():
                return dict(base, path="mean", why="no head slice: nothing re-advanced"), None
            h, Qm = pr["h"], pr["Q"]
            scale = np.asarray(dw["scale"], float) / st.A_wall
            cw = capped_wall(h, Qm[hm], scale[hm], W)
            if not cw["ok"]:
                return dict(base, path="fallback", G=cw["G"], P=cw["P"], n_steps=cw["n_steps"], why=cw["why"]), None
            qf = Qm.copy()
            qf[hm] = cw["q"]
            capd = np.zeros(Qm.shape, bool)
            capd[hm] = Qm[hm] > cw["c"]
            first = np.where(capd.any(axis=1), np.argmax(capd, axis=1), Qm.shape[1])     # §7 deviation 1 (f): the contact's own wall before
            steps = np.arange(Qm.shape[1])[None, :]
            own = steps < first[:, None]
            kinds = np.where(own, np.asarray(cts[k][4]["kind"], int)[:, None], K_FLUX)
            vals = np.where(own, np.asarray(cts[k][4]["val"], float)[:, None], qf / st.A_wall)
            head_net = (scale[hm][:, None] * h[None, :] * Qm[hm]).sum(axis=1)
            rec = dict(base, path="replay", c=cw["c"], G=cw["G"], P=cw["P"], n_steps=cw["n_steps"], n_capped=cw["n_capped"], n_gain=cw["n_gain"],
                       n_capped_slices=[int(x) for x in (Qm[hm] > cw["c"]).sum(axis=1)], first_capped=[int(x) for x in first[hm]],
                       slices=dict(head=[int(x) for x in np.flatnonzero(hm)], head_net=[float(x) for x in head_net], net=None))
            return rec, dict(h=h, kinds=kinds, vals=vals, carry=pr["carry"])
        wet = float(cts[k][1])
        h, Qv = pr["h"], pr["Q"]
        if wet <= 0.0:
            return dict(base, path="mean", n_steps=int(h.size), why="no wet part"), None
        sc = seg.L * wet
        q0 = fix_k / sc
        if mean_path_ok(Qv, q0):
            return dict(base, path="mean", c=float(q0), G=0.0, P=float((sc * h * Qv).sum()), n_steps=int(h.size)), None
        cw = capped_wall(h, Qv[None, :], [sc], W)
        if not cw["ok"]:
            return dict(base, path="fallback", G=cw["G"], P=cw["P"], n_steps=cw["n_steps"], why=cw["why"]), None
        q = cw["q"][0]
        capd = Qv > cw["c"]
        first = int(np.argmax(capd)) if capd.any() else int(Qv.size)          # §7 deviation 1 (f): the contact's own wall before
        bc = cts[k][0]
        walls = [bc] * first + [("flux", float(x)) for x in q[first:]]
        rec = dict(base, path="replay", c=cw["c"], G=cw["G"], P=cw["P"], n_steps=cw["n_steps"], n_capped=cw["n_capped"], n_gain=cw["n_gain"],
                   first_capped=first)
        return rec, dict(h=h, walls=walls, carry=pr["carry"])

    def _wet_gain_cf(self, k, dt, st0, ct):
        """W4b-2c M35 (item 2): an empty-branch channel's wet model, from its chunk-start state `st0`, under the WL head p0 of
        the contact `ct` over dt, on a copy: the soil -> fill gross volume and the net into the soil [m^3] at the WL weight. Exactly
        0 without an advance when every cell and the far pressure are at or below p0 (the discrete maximum principle)."""
        seg = self.net.segments[k]
        bc, wet, far_wet = ct[0], float(ct[1]), float(ct[2])
        if bc[0] != "head" or wet <= 0.0:
            return dict(advanced=False, gross_out=0.0, net_into_soil=0.0, p0=None)
        p0 = float(bc[1])
        if float(np.max(st0["psi"])) <= p0 and (not np.isfinite(far_wet) or far_wet <= p0):
            return dict(advanced=False, gross_out=0.0, net_into_soil=0.0, p0=p0)
        orig = self.subs[seg.sid]
        lg, orig.steplog = orig.steplog, None                     # W4b-2i M40: the copy logs apart, never booked
        try:
            m = copy.deepcopy(orig)
        finally:
            orig.steplog = lg
        m.restore(st0)
        m.steplog = None if lg is None else StepLog()
        if m.steplog is not None:
            m.steplog.role = "diagnostic"
        m.recorder = None
        m.monitor = WallMonitor(m.soil, m.A_wall, m.d_w)
        I0 = m.I_wall
        m.advance_to(m.t + dt, wall=bc, far=(("dirichlet", far_wet) if np.isfinite(far_wet) else ("noflow", None)),
                     dt_max_frac=self.submodel_dt_frac)
        self.cf_advances += 1
        if lg is not None:
            lg.copies.extend(ev[1] for ev in m.steplog.events if ev[0] == "march")
        sc = seg.L * wet
        return dict(advanced=True, gross_out=float(m.monitor.gross_out[0] * sc), net_into_soil=float((m.I_wall - I0) * m.A_wall * sc), p0=p0)

    def _host_step(self, dt, r, V, overflow_rate, exch_rate, Ew, Ed, cts, q_hat, cells_all):
        """Step 2 of a chunk: the host runs dt under the pond-only, capacity-capped drain, the returns, the spill and
        the exchange sources, through the drain policy's rejection ladder. Returns what the read-back needs."""
        host, net = self.host, self.net
        area = host.area
        policy = self.drain_policy
        scales = tuple(policy["scales"]) if policy else (1.0,)
        src = np.zeros((host.ny, host.nx)) if self.mapping == "band" else np.zeros((host.cfg.nz, host.ny, host.nx))
        drain_req = {c: host.pond[c] / dt + self.beta * q_hat[c] for c in cells_all}      # m/d per cell
        pos = {c: r * self._rf for c in cells_all}                                   # rain (the host's share) + return, m/d
        extra = {}                                                                   # return to non-sump cells, m/d
        ret_total = 0.0
        cap_bound = [False] * net.n                                                  # W4b-1d-diag M17: the capacity cap binds
        cap_cell = {}                                                                # W4b-2g M49: the frozen coarse cap per sump cell [m/d]
        h_now = net.h_of_V(V)
        q_out_now, _ = net.outlet_flows(h_now)
        q_link_in = net.net_link_inflow(h_now) if self.capacity_law == "axial" else None
        for k, s in enumerate(net.segments):
            cs = self.seg_sump.get(s.sid, [])
            # drain no more than the segment can hold plus pass through its outlets over the chunk:
            # a full, outlet-limited network leaves the water in the sump, which then spills / overtops
            # in the host (plan §3.4) -- instead of capture -> overflow -> return -> capture circulation
            q_out_seg = float(sum(q_out_now[m] for m, (idx, _o) in enumerate(net.outlets) if idx == k))
            if cs:
                if self.capacity_law == "axial":                 # M24: + max(links' net outflow at the end head, 0) + max(E_k, 0)
                    q_extra = max(-float(q_link_in[k]), 0.0) + max(float(exch_rate[k]), 0.0)
                    cap = ((s.V_max - V[k]) / dt + q_out_seg + q_extra) / (len(cs) * area)
                else:
                    cap = ((s.V_max - V[k]) / dt + q_out_seg) / (len(cs) * area)          # m/d per cell
                cap_bound[k] = bool(any(drain_req[c] > max(cap, 0.0) for c in cs))
                for c in cs:
                    drain_req[c] = min(drain_req[c], max(cap, 0.0))
                    cap_cell[c] = max(cap, 0.0)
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
            kc = self._place[s.sid]                          # = the kernel unless M23 seals the sump columns
            if s.sid in self.drywells:                           # W4b-2 M5: the slices into their own layers
                if k in cts:
                    self._place_dw(src, s.sid)
            elif self.contact != "lumped":
                if k in cts and k in self._k1_E:
                    self._place_k1(src, k, s.sid)
            elif self.mapping == "band":
                for (j, i) in kc:
                    src[j, i] += exch_rate[k] / len(kc)
            elif k in cts:                                   # per-layer placement with the contact's own weights (prereg §2.1)
                _bc, _wet, _fw, _fd, sk, uk = cts[k]
                wsum, usum = float(sk.sum()), float(uk.sum())
                lay = np.zeros(len(host.band))
                if wsum > 0:
                    lay += Ew[k] * sk / wsum
                if usum > 0:
                    lay += Ed[k] * uk / usum
                if Ew[k] != 0.0 and wsum == 0:
                    lay += Ew[k] * self._t / self._t.sum()   # no submerged layer (cannot happen with Ew != 0; keeps the total)
                if Ed[k] != 0.0 and usum == 0:
                    lay += Ed[k] * self._t / self._t.sum()
                for (j, i) in kc:
                    src[host.band, j, i] += lay / len(kc)
        P_before = {c: host.pond[c] for c in cells_all}
        if self.drain_pieces > 1 and self.drain_mode == "refresh":                   # W4b-2g M49: each piece's own starting pond
            return self._host_refresh(dt, r, cells_all, cap_cell, pos, extra, src, P_before, ret_total, scales, policy)
        # the rim: d_s where the (unscaled) drain takes the whole pond, d_s_full where the segment's capacity caps it
        rim = ({c: (self.d_s_full if drain_req[c] * dt < P_before[c] * (1 - 1e-9) else self.d_s) for c in cells_all}
               if self.d_s is not None else {})
        rejected = trips_accepted = 0
        over_pond = 0.0
        for si, scale in enumerate(scales):
            drain = {c: drain_req[c] * scale for c in cells_all}
            spill = {c: 0.0 for c in cells_all}
            pos_s = dict(pos) if self.spill_chain else pos
            top = np.full((host.ny, host.nx), r)
            for (tj, ti), v in extra.items():
                top[tj, ti] += v
            if self.spill_to:
                for c in cells_all:
                    if c in self.spill_to:
                        excess = max(P_before[c] - drain[c] * dt - rim[c], 0.0)     # what the drain leaves above the rim
                        if excess > 0.0:
                            spill[c] = excess / dt                    # m/d out of the sump, into its neighbour
                            tgt = self.spill_to[c]
                            if self.spill_chain and tgt in pos_s:     # W5-i B2: into the pit downslope, as its positive flux
                                pos_s[tgt] += spill[c]
                            else:
                                tj, ti = tgt
                                top[tj, ti] += spill[c]
            for c in cells_all:
                top[c] = pos_s[c] - drain[c] - spill[c]   # the host sees ONE net top flux per cell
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
                over_pond += float(sum(max(drain[c] * dt * area - P_before[c] * area, 0.0) for c in tripped))
        hs = dict(top=top, pos=pos_s, drain=drain, spill=spill, extra=extra, P_before=P_before, ret_total=ret_total,
                  rejected=rejected, trips_accepted=trips_accepted, over_pond=over_pond, src=src,
                  cap_bound=cap_bound, scale_index=si, drain_req_m3_per_d=float(sum(drain_req.values()) * area))
        if self.drain_pieces > 1:                                 # W4b-2g M49, the restart mode: the coarse drain held for every piece
            tops = {c: float(top[c]) for c in cells_all}
            hs.update(mode="restart", scale=float(scales[si]), cap=dict(cap_cell),     # Codex's landed review, finding 3: the cap exported
                      pieces=[dict(d=float(d), W=({c: float(P_before[c]) for c in cells_all} if i == 0 else {c: None for c in cells_all}),
                                   req=dict(drain_req), drain=dict(drain), spill=dict(spill), pos=dict(pos_s), top=tops)
                              for i, d in enumerate(host.piece_lengths(dt))])
        return hs

    def _host_refresh(self, dt, r, cells_all, cap_cell, pos, extra, src, P_before, ret_total, scales, policy):
        """W4b-2g M49, the refresh mode (prereg §10-3, §10-4, §11-1, §11-2): the host runs the chunk's pieces, each piece's top flux from the
        pond at its start -- per sump cell the drain s * min(W / d_i, cap) with the frozen coarse cap, the rim from the unscaled capped
        request, the spill what the piece's drain leaves above the rim, the rain share and the returns as the chunk's; the policy reads the
        last piece's end with its net flux, and a trip reruns every piece at the next scale."""
        host, net = self.host, self.net
        area = host.area
        rejected = trips_accepted = 0
        over_pond = 0.0
        for si, scale in enumerate(scales):
            recs = []

            def fn(i, d, pond, scale=scale, recs=recs):
                pos_s = dict(pos) if self.spill_chain else pos
                top = np.full((host.ny, host.nx), r)
                for (tj, ti), v in extra.items():
                    top[tj, ti] += v
                W = {c: float(pond[c]) for c in cells_all}
                req = {c: min(W[c] / d, cap_cell[c]) for c in cells_all}
                drain = {c: req[c] * scale for c in cells_all}
                spill = {c: 0.0 for c in cells_all}
                if self.spill_to:
                    for c in cells_all:
                        if c in self.spill_to:
                            rim = (self.d_s_full if req[c] * d < W[c] * (1 - 1e-9) else self.d_s) if self.d_s is not None else 0.0
                            excess = max(W[c] - drain[c] * d - rim, 0.0)
                            if excess > 0.0:
                                spill[c] = excess / d
                                tgt = self.spill_to[c]
                                if self.spill_chain and tgt in pos_s:
                                    pos_s[tgt] += spill[c]
                                else:
                                    tj, ti = tgt
                                    top[tj, ti] += spill[c]
                for c in cells_all:
                    top[c] = pos_s[c] - drain[c] - spill[c]
                    if (drain[c] + spill[c]) * d > W[c] * (1 + 1e-12) + 1e-15:          # §10-3: the combined withdrawal
                        raise RuntimeError(f"interface: piece {i} withdraws {(drain[c] + spill[c]) * d!r} m > its starting pond {W[c]!r} at {c}")
                recs.append(dict(d=float(d), W=W, req=req, drain=drain, spill=spill, pos=dict(pos_s), top={c: float(top[c]) for c in cells_all},
                                 field=top))
                return top
            snap = host.snapshot() if policy else None
            tw = time.perf_counter()
            host.run_chunk(dt, np.full((host.ny, host.nx), r), src, top_of_piece=fn)
            self.timing["host"] += time.perf_counter() - tw
            last = recs[-1]
            tripped = []
            if policy:
                p_top = host.top_pressure(cells_all)
                tripped = [c for c, p in zip(cells_all, p_top) if last["top"][c] < 0.0 and p < policy["p_trip"]]
            if not tripped:
                break
            if si < len(scales) - 1:
                host.restore(snap)
                rejected += 1
            else:
                trips_accepted += 1
                over_pond += float(sum(max(rc["drain"][c] * rc["d"] * area - rc["W"][c] * area, 0.0) for rc in recs for c in tripped))
        cap_bound = [bool(any(rc["W"][c] / rc["d"] > cap_cell[c] for rc in recs for c in self.seg_sump.get(s.sid, [])))
                     for s in net.segments]
        mean = lambda key: {c: float(sum(rc[key][c] * rc["d"] for rc in recs) / dt) for c in cells_all}   # noqa: E731 -- duration-weighted
        return dict(top=last["field"], pos=last["pos"], drain=mean("drain"), spill=mean("spill"), extra=extra, P_before=P_before,
                    ret_total=ret_total, rejected=rejected, trips_accepted=trips_accepted, over_pond=over_pond, src=src, cap_bound=cap_bound,
                    scale_index=si, drain_req_m3_per_d=float(sum(mean("req").values()) * area), mode="refresh", scale=float(scales[si]),
                    cap=dict(cap_cell),                                  # Codex's landed review, finding 3: the cap exported
                    pieces=[{kk: w_ for kk, w_ in rc.items() if kk != "field"} for rc in recs])

    def _readback(self, t, dt, hs, cells_all):
        """Step 3: the drain captured what the host removed from the pond PLUS the part of the positive top flux
        (rain + return) it consumed before that water reached the pond."""
        host = self.host
        area = host.area
        top, pos, drain, spill = hs["top"], hs["pos"], hs["drain"], hs["spill"]
        if abs(host.t - (t + dt)) > 1e-9:
            raise RuntimeError(f"interface: host clock {host.t!r} != coupler clock {t + dt!r}")
        if hs.get("mode") == "refresh":                           # W4b-2g §10-3: each piece checked, then summed
            return self._readback_pieces(hs, cells_all, check=True)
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
        return captured, captured_tot, spill_chunk

    # ---- W4b-2i M40 (prereg 2026-10-29 §9-3): the sub-models' step record ------------------------------------------------------------
    def _m40_models(self):
        """(segment index, 0 wet | 1 dry, model) for every channel RadialRichards model."""
        for j, s in enumerate(self.net.segments):
            for mi, m in ((0, self.subs.get(s.sid)), (1, self.dry.get(s.sid))):
                if isinstance(m, RadialRichards) and s.sid not in self.drywells:
                    yield j, mi, m

    def _m40_attach(self):
        for _j, _mi, m in self._m40_models():
            m.steplog = StepLog()

    def _m40_detach(self):
        for _j, _mi, m in self._m40_models():
            m.steplog = None

    def _m40_commit(self):
        """The booked chunk: per model, the marches since its last restore (booked), the march before that restore when a correction
        made it (the proposal), and every other march and diagnostic copy as totals by role."""
        n, nf = self.net.n, len(M40_FIELDS)
        booked, prop = np.full((n, 2, nf), np.nan), np.full((n, 2, nf), np.nan)
        other = np.zeros(len(M40_OTHER))
        O = {f: i for i, f in enumerate(M40_OTHER)}

        def tally(mar):
            other[O[f"{mar['role']}_n_acc"]] += sum(1 for s in mar["steps"] if s[1])
            other[O[f"{mar['role']}_n_fail"]] += sum(1 for s in mar["steps"] if not s[1])
        for j, mi, m in self._m40_models():
            ev = m.steplog.events
            last = max((i for i, e in enumerate(ev) if e[0] == "restore"), default=-1)
            bk = [e[1] for e in ev[last + 1:] if e[0] == "march"]
            pr = None
            if last >= 0 and ev[last][1] == "correction":
                before = [e[1] for e in ev[:last] if e[0] == "march"]
                pr = before[-1] if before else None
            booked[j, mi] = march_fields(bk, cap_src=(pr["cap"] if pr is not None else None))
            if pr is not None:
                prop[j, mi] = march_fields([pr])
            for e in ev[:last + 1]:
                if e[0] == "march" and e[1] is not pr:
                    tally(e[1])
            for mar in m.steplog.copies:
                tally(mar)
            m.steplog = StepLog()                                   # the next chunk starts empty (also after a stop)
        if self._refine_on:                                       # W4b-3b M50: the refined parents' marches, booked on the committed chunk
            other = np.concatenate([other, self._m40_refine])
            self._m40_refine = np.zeros(2)
        self._m40["booked"].append(booked)
        self._m40["proposal"].append(prop)
        self._m40["other"].append(other)

    def m43_arrays(self):
        """M43's three archive arrays (prereg 2026-10-30 §2.1): the booked solves' times and storages, every chunk concatenated, and
        each chunk's first index (n + 1 entries); None when the record is off."""
        if not self.network_record:
            return None
        ts, Vs = self._m43["t"], self._m43["V"]
        off = np.cumsum([0] + [len(x) for x in ts]).astype(np.int64)
        return dict(m43_t=(np.concatenate(ts) if ts else np.zeros(0)), m43_V=(np.concatenate(Vs) if Vs else np.zeros((0, self.net.n))),
                    m43_off=off)

    def m44_arrays(self):
        """W4b-2u M44's three archive arrays: the realized radial fraction, host cap and network substeps of every booked chunk, or None
        when the run had no chunk_controls."""
        if self._m44 is None:
            return None
        return dict(m44_radial_frac=np.array(self._m44["radial_frac"], float), m44_host_cap=np.array(self._m44["host_cap"], float),
                    m44_substeps=np.array(self._m44["substeps"], int))

    def m40_arrays(self):
        """M40's four archive arrays (prereg §9-3), or None when the record is off."""
        if not self.substep_record:
            return None
        n, nf = self.net.n, len(M40_FIELDS)
        shape = (0, n, 2, nf)
        b = np.array(self._m40["booked"], float).reshape(-1, n, 2, nf) if self._m40["booked"] else np.zeros(shape)
        p = np.array(self._m40["proposal"], float).reshape(-1, n, 2, nf) if self._m40["proposal"] else np.zeros(shape)
        oth = M40_OTHER + (M40_REFINE if self._refine_on else ())  # W4b-3b M50: the refine columns only under on_limit 'refine'
        o = np.array(self._m40["other"], float).reshape(-1, len(oth)) if self._m40["other"] else np.zeros((0, len(oth)))
        names = [f"march:{f}" for f in M40_FIELDS] + [f"other:{f}" for f in oth]
        return dict(m40_booked=b, m40_proposal=p, m40_other=o, m40_names=np.array(names, dtype=object))

    def _restore_submodels(self, states):
        for k, st in states.items():
            self.subs[self.net.segments[k].sid].restore(st[0])
            if st[1] is not None:
                self.dry[self.net.segments[k].sid].restore(st[1])

    # ---- W4b-1d-diag (prereg 2026-09-30 §2.1-2.2): the per-iterate archive and the chunk-start checkpoint --------------
    def _readback_pieces(self, hs, cells_all, check=True):
        """W4b-2g §10-3: the refresh mode's read-back -- per piece the removed volume within its request (checked), its capture
        removed_i + min(pos_i, drain_i + spill_i) d_i area - spill_i d_i area (no negative capture, checked), summed over the pieces."""
        host, area = self.host, self.host.area
        rp = host.removed_pieces
        if rp is None or len(rp) != len(hs["pieces"]):
            raise RuntimeError("interface: the host's piece fields do not match the coupler's pieces")
        captured_tot = {c: 0.0 for c in cells_all}
        captured = {c: 0.0 for c in cells_all}
        spill_chunk = 0.0
        for i, (rc, rem) in enumerate(zip(hs["pieces"], rp)):
            d = rc["d"]
            for c in cells_all:
                req = max(-rc["top"][c], 0.0) * d * area
                if check and rem[c] > req * (1 + 1e-12) + 1e-15:
                    raise RuntimeError(f"interface: piece {i}: host removed {rem[c]!r} > requested {req!r} at {c}")
                ct = rem[c] + min(rc["pos"][c], rc["drain"][c] + rc["spill"][c]) * d * area
                v = ct - rc["spill"][c] * d * area
                if check and v < -1e-10:
                    raise RuntimeError(f"interface: piece {i}: negative capture {v!r} m^3 at {c}")
                captured_tot[c] += ct
                captured[c] += max(v, 0.0)
                if check:                                         # Codex's landed review, finding 3: the booked read-back per piece
                    rc.setdefault("removed", {})[c] = float(rem[c])
                    rc.setdefault("capture", {})[c] = float(max(v, 0.0))
            spill_chunk += float(sum(rc["spill"][c] for c in cells_all)) * d * area
        return captured, captured_tot, spill_chunk

    def _capture_diag(self, dt, hs, cells_all):
        """The read-back's arithmetic (step 3) on the CURRENT host state, without its checks: the capture per segment
        [m^3] an iterate's host run would book. A reading only; the booked capture is the retained iterate's `_readback`."""
        host, area = self.host, self.host.area
        if hs.get("mode") == "refresh":                           # W4b-2g: per piece
            cap, _t, _s = self._readback_pieces(hs, cells_all, check=False)
            return {s.sid: float(sum(cap[c] for c in self.seg_sump.get(s.sid, []))) for s in self.net.segments}
        top, pos, drain, spill = hs["top"], hs["pos"], hs["drain"], hs["spill"]
        cap = {c: max(host.removed[c] + min(pos[c], drain[c] + spill[c]) * dt * area - spill[c] * dt * area, 0.0) for c in cells_all}
        return {s.sid: float(sum(cap[c] for c in self.seg_sump.get(s.sid, []))) for s in self.net.segments}

    def checkpoint(self, t, V, removed_prev, q_hat, q_prev, overflow_rate, exch_rate):
        """M18: the chunk-start state -- the coupler's clock and arrays, the pending volumes, the adaptive chunk rule's
        history, every wet / dry sub-model's state(), the host's snapshot() (its ic reference, clock, chunk index, carried
        native step, fields and meters). `run(start=ck)` resumes from it (on a fresh host through `restore_from`)."""
        return dict(t=float(t), V=np.array(V, float).copy(), removed_prev={k: float(v) for k, v in removed_prev.items()},
                    q_hat={k: float(v) for k, v in q_hat.items()}, q_prev={k: float(v) for k, v in q_prev.items()},
                    overflow_rate=np.array(overflow_rate, float).copy(), exch_rate=np.array(exch_rate, float).copy(),
                    subs={sid: m.state() for sid, m in self.subs.items()}, dry={sid: m.state() for sid, m in self.dry.items()},
                    host=self.host.snapshot(), host_k=getattr(self.host, "k", None),
                    dw_E={sid: np.asarray(dw["E"], float).copy() for sid, dw in self.drywells.items()},   # W4b-2n M29 (c)
                    **({} if self.native_handoff != "same" else
                       dict(handoff="same", carry={sid: float(v) for sid, v in self._m47_carry.items()})),   # W4b-2d M47 (§10-2, §11-3)
                    **({} if self.drain_pieces == 1 else dict(drain_pieces=int(self.drain_pieces), drain_mode=self.drain_mode)),   # W4b-2g §10-4
                    **({} if not self._refine_on else dict(refine_meta=self._refine_meta())))   # W4b-3b §12-1: for diagnosis only

    def _refine_meta(self):
        """W4b-3b §12-1: the forced queue (the interval about to run included), the schedule cursor, the next id, the run of booked flags."""
        nxt = (dict(depth=int(self._forced[0][1]), parent=(None if self._forced[0][2] is None else int(self._forced[0][2])))
               if self._forced else dict(depth=0, parent=None))      # W4b-3c (f): the interval about to run, named
        return dict(queue=[[float(L), int(dp), (None if pa is None else int(pa))] for L, dp, pa in self._forced], cursor=int(self._cursor),
                    next_id=int(self._next_id), flag_run=int(self._flag_run), next=dict(nxt, attempt_id=int(self._next_id)))

    @staticmethod
    def _flag_run_of(fbf):
        """W4b-3b §12-1: the stop rule's run of consecutive booked flags at the end of the committed series."""
        fr = 0
        for x in reversed(fbf[1:]):
            if not x:
                break
            fr += 1
        return fr

    def _new_id(self):
        self._next_id += 1
        return self._next_id - 1

    def _m40_discard(self):
        """W4b-3b M50 (§11-1): a refined parent's marches (every model's log since the chunk start, copies included) go to the refine
        work, and the logs start afresh for its first child. W4b-3c (f): returns this attempt's (accepted, failed) step counts."""
        n_acc = n_fail = 0
        for _j, _mi, m in self._m40_models():
            if m.steplog is None:
                continue
            mars = [e[1] for e in m.steplog.events if e[0] == "march"] + list(m.steplog.copies)
            for mar in mars:
                n_acc += sum(1 for st in mar["steps"] if st[1])
                n_fail += sum(1 for st in mar["steps"] if not st[1])
        self._m40_refine[0] += n_acc
        self._m40_refine[1] += n_fail
        self._m40_attach()
        return n_acc, n_fail

    def _archive_iterate(self, k, attempt, it, t, dt, inflow, V_mid, Psi, V_mid_out, Psi_out, rvec, tol_p, omega_in,
                         E, Ew, Ed, F, accepted, gap_chunk, wets, cts, res, hs, cells_all, proposal=None):
        """M17: one record per iterate (prereg §2.1). `retained` is set on the booked iterate after the chunk's loop.
        Codex W4b-1d-diag review (2026-10-01) finding 3: `E` / `Ew` / `Ed` / `F` are the sub-model fluxes AFTER the
        availability correction (`_correct` re-advances an availability-limited segment's wet model under the accepted
        net), `accepted` is what the network gave up, and `proposal` (archive schema 2) keeps the PRE-correction copies as
        `E_proposal` / `Ew_proposal` / `Ed_proposal` / `F_proposal`; `contact` is the WET side's wall kind, `contact_dry`
        the dry part's as the rule of `_advance_submodels` hands it (seepage where wet < 1, else noflow) -- the radial
        model's own per-step seepage -> noflow re-solve is NOT archived; `s_sum` / `u_sum` are the layer-weight sums;
        `network_full` is chain-wide and `full_seg` per segment."""
        rvec = np.asarray(rvec, float)
        if self.fb_iterates_names is None or len(self.fb_iterates_names) != rvec.size:
            self.fb_iterates_names = self._resid_names(Psi, rvec.size)
            self._emit(dict(event="names", names=list(self.fb_iterates_names)))
        rec = self._iterate_record(self.fb_iterates_names, k, attempt, it, t, dt, inflow, V_mid, Psi, V_mid_out, Psi_out, rvec, tol_p, omega_in,
                                   E, Ew, Ed, F, accepted, gap_chunk, wets, cts, res, hs, cells_all, proposal=proposal)
        if self._lineage is not None:                             # W4b-3b §11-6: the attempt's lineage (only under on_limit 'refine')
            rec.update(self._lineage)
        self.fb_iterates.append(rec)
        self._emit(dict(event="iterate", rec=rec))

    def _resid_names(self, Psi, size):
        """The residual vector's component names: fill:<sid> per segment, then far:<sid>:<j> per band layer when it has them."""
        names = [f"fill:{s.sid}" for s in self.net.segments]
        if size > self.net.n:
            names += [f"far:{sid}:{j}" for sid in Psi for j in range(np.asarray(Psi[sid]).size)]
        return names

    def _iterate_record(self, names, k, attempt, it, t, dt, inflow, V_mid, Psi, V_mid_out, Psi_out, rvec, tol_p, omega_in,
                        E, Ew, Ed, F, accepted, gap_chunk, wets, cts, res, hs, cells_all, proposal=None):
        """M17's record of one iterate (`_archive_iterate`; W4b-2e M31's probe records)."""
        net, host = self.net, self.host
        rvec = np.asarray(rvec, float)
        raw = rvec * tol_p
        imax = int(np.argmax(np.abs(rvec))) if rvec.size else -1
        rows = getattr(host, "rows", None)
        rec = dict(k=int(k), attempt=int(attempt), it=int(it), t=float(t), dt=float(dt), retained=False,
                   inflow=[float(x) for x in inflow], pending_delivered_m3=[float(x * dt) for x in inflow],
                   V_mid_in=[float(x) for x in V_mid], V_mid_out=[float(x) for x in V_mid_out],
                   Psi_in={str(sid): [float(x) for x in np.atleast_1d(v)] for sid, v in Psi.items()},
                   Psi_out={str(sid): [float(x) for x in np.atleast_1d(Psi_out[sid])] for sid in Psi},
                   resid_raw_m=[float(x) for x in raw], resid_scaled=[float(x) for x in rvec],
                   resid_max=float(np.abs(rvec).max()) if rvec.size else 0.0,
                   limiting=(names[imax] if imax >= 0 else None), limiting_raw_m=(float(raw[imax]) if imax >= 0 else 0.0),
                   omega_in=(None if omega_in is None else float(omega_in)), omega_out=None,
                   E=[float(x) for x in E], Ew=[float(x) for x in Ew], Ed=[float(x) for x in Ed], F=[float(x) for x in F],
                   accepted=[float(x) for x in accepted], gap_m3=float(gap_chunk),
                   E_proposal=(None if proposal is None else [float(x) for x in proposal["E"]]),
                   Ew_proposal=(None if proposal is None else [float(x) for x in proposal["Ew"]]),
                   Ed_proposal=(None if proposal is None else [float(x) for x in proposal["Ed"]]),
                   F_proposal=(None if proposal is None else [float(x) for x in proposal["F"]]),
                   correction_applied=(None if proposal is None else bool(np.any(np.asarray(proposal["E"]) != np.asarray(E)))),
                   wet_frac=[float(x) for x in wets], s_sum=[float(x) for x in self._diag["s_sum"]], u_sum=[float(x) for x in self._diag["u_sum"]],
                   contact=[(cts[kk][0][0] if kk in cts else None) for kk in range(net.n)],
                   contact_dry=[(("noflow" if (self._dry_closed(cts[kk]) or wets[kk] >= 1.0 - 1e-12) else "seepage")        # W4b-2t M36
                                 if (kk in cts and net.segments[kk].sid in self.dry) else None) for kk in range(net.n)],
                   network_full=bool(np.any(res.V[-1] >= net.V_max() * (1 - 1e-9))),
                   full_seg=[bool(x) for x in (np.asarray(res.V[-1]) >= net.V_max() * (1 - 1e-9))],
                   host=(None if hs is None else dict(rejected=int(hs["rejected"]), scale_index=int(hs["scale_index"]),
                                                      trips_accepted=int(hs["trips_accepted"]), drain_req_m3_per_d=float(hs["drain_req_m3_per_d"]),
                                                      return_m3_per_d=float(hs["ret_total"]), spill_m3_per_d=float(sum(hs["spill"].values())),
                                                      cap_bound=[bool(b) for b in hs["cap_bound"]],
                                                      run_name=(rows[-1].get("name") if rows else None),
                                                      native=(rows[-1].get("native") if rows else None),     # W4b-1d-tol M19 (schema 3)
                                                      rung=(rows[-1].get("attempt") if rows else None), tol_used=(rows[-1].get("tol_used") if rows else None))),
                   capture_diag_m3=(None if hs is None else self._capture_diag(dt, hs, cells_all)))
        if self.water_limited:                                    # W4b-2w M33 (off: no `wl` key, the record unchanged)
            rec["wl"] = self._wl_record(dt, inflow, E, accepted, proposal, wets, res, cts=cts, Ew=Ew, Ed=Ed)
        if self.correction_wall == "capped":                      # W4b-2c M35 (mean: no `m34` key, the record unchanged)
            rec["m34"] = [json.loads(json.dumps(self._m34[kk])) if kk in self._m34 else None for kk in range(net.n)]
        if self.drain_pieces > 1 and hs is not None and hs.get("pieces") is not None:   # W4b-2g §10-3: every piece's books
            cl = list(cells_all)
            fv = lambda x: None if x is None else float(x)                     # noqa: E731
            rec["m49"] = dict(mode=hs["mode"], m=len(hs["pieces"]), scale=hs.get("scale"), cells=[[int(a_) for a_ in c] for c in cl],
                              cap_m_d=([float(hs["cap"][c]) for c in cl] if hs.get("cap") is not None else None),   # Codex's landed review, finding 3
                              pieces=[dict(d=float(pc["d"]), W_start_m=[fv(pc["W"].get(c)) for c in cl], request_m_d=[float(pc["req"][c]) for c in cl],
                                           drain_m_d=[float(pc["drain"][c]) for c in cl], spill_m_d=[float(pc["spill"][c]) for c in cl],
                                           pos_m_d=[float(pc["pos"][c]) for c in cl], top_m_d=[float(pc["top"][c]) for c in cl],
                                           **({} if "capture" not in pc else dict(removed_m3=[float(pc["removed"][c]) for c in cl],
                                                                                  capture_m3=[float(pc["capture"][c]) for c in cl])))
                                      for pc in hs["pieces"]])
        if self.native_handoff == "same":                         # W4b-2d M47 (§10-3, §11-6): the capture part in m^3, apart (lag: no key)
            m = dict(self._m47_iter)
            cap_lim = m.pop("cap_limiting")
            m["resid_max_all"] = float(max(rec["resid_max"], m["cap_resid_scaled"]))
            m["converged"] = bool(rec["resid_max"] <= 1.0 and m["converged_capture"])
            m["limiting"] = cap_lim if m["cap_resid_scaled"] > rec["resid_max"] else rec["limiting"]
            rec["m47"] = m
        return rec

    def _emit(self, ev):
        if self.iterate_sink is not None:
            self.iterate_sink(ev)

    def _iter_set(self, **fields):
        """Set fields on the last iterate record, and hand them to the sink as an 'update' keyed by (k, attempt, it)."""
        rec = self.fb_iterates[-1]
        rec.update(fields)
        self._emit(dict(event="update", k=rec["k"], attempt=rec["attempt"], it=rec["it"], fields=fields))

    def _iter_accept(self, flagged):
        """The chunk's interface loop has ended: its last record is the selected (retained) iterate. Not yet a booked chunk --
        the host step (feedback without the host), the read-back and the bookkeeping follow (`_chunk_commit`; Codex W4b-2n
        follow-up review 2026-10-11 §3)."""
        rec = self.fb_iterates[-1]
        rec["retained"] = True
        self._emit(dict(event="accept", k=rec["k"], attempt=rec["attempt"], it=rec["it"], t=rec["t"], dt=rec["dt"], flagged=bool(flagged)))

    def _chunk_commit(self, k, t0, dt, t1, flagged, **extra):
        """Chunk k is booked: read back, its pending, clock and series written (the sink only). W4b-3b: `extra` = the lineage."""
        self._emit(dict(event="chunk_commit", k=int(k), t=float(t0), dt=float(dt), t_end=float(t1), flagged=bool(flagged), **extra))

    def run(self, t_end, rain, V0=None, start=None, src_dir=None, schedule=None, on_chunk_start=None, stop_when=None, probe=None,
            probe_attempt=0, final_checkpoint=False, chunk_controls=None):
        """V0: the segments' stored volumes at t = 0 (W4b-1c T2': a drain-down from a filled chain); default empty.
        W4b-1d-diag M18: `start` = a checkpoint() to resume from (the host restored through restore_from(snap, src_dir)
        when it has one, else restore(snap)); `schedule` = the chunk lengths forced (must tile [t_start, t_end] on the
        host clock; needs on_limit != 'halve'); `on_chunk_start(k, ck)` receives every chunk's checkpoint.
        W4b-2n M29 (b): `stop_when(k, info)` is asked after every chunk (info: t, flagged, wall_s); a truthy reason ends the
        run there, booked and returned as usual, with `self.stopped` = {reason, t, chunk, flagged} (None: the loop as before).
        W4b-2e M31: `probe` = fn(evaluate, info) is called at the first chunk's attempt 0, once the loop has set it up, and the run
        returns fn's value with nothing booked (`_probe`); it needs feedback= (typically on a run from a checkpoint).
        W4b-2w (prereg 2026-10-13 §8-5): `probe_attempt` = the first chunk's attempt at which the probe is called (the earlier
        attempts run as the loop runs them; default 0, bit-identical); not reached -> ValueError.
        W4b-2v M39 (prereg 2026-10-21 §2.1): `final_checkpoint` = True with `on_chunk_start` calls it once more after the last
        chunk run, `on_chunk_start(n, ck)` with n the chunks run and ck the end state (a stopped run's at its stop); default
        False, bit-identical.
        W4b-2u M44 (prereg 2026-11-12 §2.1, §9-2): `chunk_controls` = one dict per scheduled chunk (radial_frac, host_cap [d, on the
        base unit], substeps [an integer >= 1]); needs `schedule` of the same length. At each chunk start the sub-models' fraction, the
        network's substeps and the host's `max_step_abs` take the entry's values; the realized values of every booked chunk are kept
        (`m44_arrays`). None (the default): nothing set, bit-identical."""
        self.stopped = None
        t_run0 = time.perf_counter()
        if probe is not None and (self.feedback is None or self.prescribed is not None):
            raise ValueError("probe= needs the interface loop (feedback=) and a host (not prescribed=)")
        if self.network_record and (self.feedback is None or self.prescribed is not None):
            raise ValueError("network_record (M43) needs the interface loop (feedback=) and a host (not prescribed=)")
        if self.network_record:                                   # W4b-2j M43: this run's record
            self._m43 = dict(t=[], V=[])
        m47 = self.native_handoff == "same"                       # W4b-2d M47 (lag: every branch below as before)
        if m47 and probe is not None:
            raise ValueError("probe= is refused under native_handoff='same' (W4b-2d M47, prereg §11-3: its map closes over a fixed inflow)")
        if self.prescribed is not None:                           # W4b-1e M21: the fixed-history mode (no host step)
            if start is not None or on_chunk_start is not None:
                raise ValueError("prescribed= runs from t = 0 without checkpoints")
            return self._run_prescribed(t_end, schedule, V0=V0)
        host, net = self.host, self.net
        n = net.n
        area = host.area
        cells_all = sorted({c for cs in self.seg_sump.values() for c in cs})
        V = np.zeros(n) if V0 is None else np.asarray(V0, float).copy()
        removed_prev = {sid: 0.0 for sid in self.seg_sump}       # m^3 handed to each segment this chunk
        q_hat = {c: 0.0 for c in cells_all}
        q_prev = {c: 0.0 for c in cells_all}
        overflow_rate = np.zeros(n)
        exch_rate = np.zeros(n)                                  # m^3/d into the host soil, per segment
        t = 0.0
        carry = {s.sid: 0.0 for s in net.segments}               # W4b-2d M47: the signed carry c_k per segment [m^3] (§10-2; c_0 = 0)
        if start is not None:
            if V0 is not None:
                raise ValueError("start= and V0= are exclusive")
            if "refine_meta" in start:                            # W4b-3b §12-1
                raise ValueError("start: continuation from a G3 checkpoint (refine_meta) is refused (W4b-3b §12-1)")
            dp, dm = start.get("drain_pieces"), start.get("drain_mode")    # W4b-2g §11-4: the checkpoint table
            if ("drain_pieces" in start and dp is None) or ("drain_mode" in start and dm is None):   # Codex's landed review, finding 4
                raise ValueError("start: an explicit null drain_pieces / drain_mode tag is malformed (W4b-2g §11-4)")
            if self.drain_pieces == 1:
                legacy = "drain_pieces" not in start and "drain_mode" not in start
                equal = (not isinstance(dp, bool) and isinstance(dp, (int, np.integer)) and int(dp) == 1 and dm == self.drain_mode)
                if not (legacy or equal):
                    raise ValueError(f"start: a checkpoint with drain_pieces={dp!r} / drain_mode={dm!r} is refused by a one-piece run "
                                     f"with drain_mode={self.drain_mode!r}")
            elif isinstance(dp, bool) or not isinstance(dp, (int, np.integer)) or int(dp) != self.drain_pieces or dm != self.drain_mode:
                raise ValueError(f"start: a checkpoint with drain_pieces={dp!r} / drain_mode={dm!r} is refused by a run with "
                                 f"drain_pieces={self.drain_pieces} / drain_mode={self.drain_mode!r}")
            tag = start.get("handoff", "lag")                     # W4b-2d M47 (§10-2, §11-3): no tag = a lag checkpoint
            if not m47 and (tag != "lag" or "carry" in start):
                raise ValueError(f"start: a checkpoint written under handoff {tag!r} is refused under the lag")
            if m47:
                if tag != "same":
                    raise ValueError(f"start: a checkpoint written under handoff {tag!r} is refused under native_handoff='same'")
                ck_c = start.get("carry")
                if not isinstance(ck_c, dict) or set(ck_c) != set(carry) or \
                        not all(isinstance(v, (int, float, np.floating)) and not isinstance(v, bool) and np.isfinite(v) for v in ck_c.values()):
                    raise ValueError("start: the checkpoint's M47 carry is missing or malformed")
                carry = {s.sid: float(ck_c[s.sid]) for s in net.segments}
            t = float(start["t"])
            V = np.array(start["V"], float).copy()
            removed_prev = {sid: float(start["removed_prev"].get(sid, 0.0)) for sid in self.seg_sump}
            q_hat = {c: float(start["q_hat"].get(c, 0.0)) for c in cells_all}
            q_prev = {c: float(start["q_prev"].get(c, 0.0)) for c in cells_all}
            overflow_rate = np.array(start["overflow_rate"], float).copy()
            exch_rate = np.array(start["exch_rate"], float).copy()
            for sid, st in start["subs"].items():
                self.subs[sid].restore(st)
            for sid, st in start["dry"].items():
                self.dry[sid].restore(st)
            for sid, e in (start.get("dw_E") or {}).items():             # W4b-2n M29 (c): the drywells' last accepted slice exchange
                self.drywells[sid]["E"] = np.array(e, float).copy()
            if hasattr(host, "restore_from"):
                host.restore_from(start["host"], src_dir)
            else:
                host.restore(start["host"])
            if abs(float(host.t) - t) > 1e-9:
                raise RuntimeError(f"start: host clock {host.t!r} != checkpoint {t!r}")
        V0_sum = float(V.sum())
        pending0 = float(sum(removed_prev.values())) if not m47 else float(sum(carry.values()))
        self._m47_carry = dict(carry) if m47 else None
        if m47:                                                   # W4b-2d M47: R, A per chunk (row 0 zero), c after each chunk (row 0: c_0)
            s_cap, s_del, s_car = [np.zeros(n)], [np.zeros(n)], [np.array([carry[s.sid] for s in net.segments], float)]
        quantize = getattr(host, "quantize", None)
        sched = None
        if schedule is not None:
            sched = [float(x) for x in schedule]
            if self.feedback is not None and self.feedback.get("on_limit") == "halve":
                raise ValueError("schedule= needs feedback on_limit != 'halve' (a forced chunk cannot be halved)")
            if abs(sum(sched) - (t_end - t)) > 1e-9 or any(x <= 0 for x in sched) or \
                    (quantize is not None and any(abs(float(quantize(x)) - x) > 1e-12 for x in sched)):
                raise ValueError("schedule= does not tile [t_start, t_end] on the host clock")
        ctl = None
        if chunk_controls is not None:                            # W4b-2u M44
            if self.feedback is not None and self.feedback.get("on_limit") == "refine":
                raise ValueError("on_limit 'refine' with chunk_controls= (W4b-2u M44) is refused (W4b-3b §12-1)")
            if sched is None:
                raise ValueError("chunk_controls (W4b-2u M44) needs schedule=")
            ctl = [dict(x) for x in chunk_controls]
            if len(ctl) != len(sched):
                raise ValueError(f"chunk_controls has {len(ctl)} entries for {len(sched)} scheduled chunks")
            for x in ctl:
                rf, hc, ns = x.get("radial_frac"), x.get("host_cap"), x.get("substeps")
                if isinstance(rf, bool) or not isinstance(rf, (int, float, np.floating)) or not np.isfinite(rf) or rf <= 0:
                    raise ValueError(f"chunk_controls: radial_frac {rf!r} is not a positive number")
                if (isinstance(hc, bool) or not isinstance(hc, (int, float, np.floating)) or not np.isfinite(hc) or hc <= 0
                        or abs(round(float(hc) / BASE_UNIT) * BASE_UNIT - float(hc)) > 1e-12):
                    raise ValueError(f"chunk_controls: host_cap {hc!r} is not a positive multiple of the base unit")
                if isinstance(ns, bool) or not isinstance(ns, (int, np.integer)) or int(ns) < 1:
                    raise ValueError(f"chunk_controls: substeps {ns!r} is not an integer >= 1")
        self._m44 = None if ctl is None else dict(radial_frac=[], host_cap=[], substeps=[])
        S_host0, P0 = host.storage(), host.pond_volume()
        runoff0, subsurf0 = float(host.runoff_out), float(host.subsurf_out)   # a replay's host carries the original run's meters
        rain_cum = outlet_cum = 0.0
        supplied_cum = 0.0
        exchange_cum = 0.0
        proposed_cum = gap_cum = gap_after_cum = 0.0
        wet_cum = dry_cum = far_cum = 0.0
        return_cum = 0.0
        spill_cum = 0.0
        over_pond_cum = 0.0
        rejected = trips_accepted = 0
        fb_flagged = fb_halvings_tot = fb_restores = fb_iters_tot = 0
        if quantize is not None and abs(float(quantize(t_end)) - t_end) > 1e-12:
            raise ValueError(f"t_end {t_end!r} is not on the host clock (quantize it first)")
        sump_pond = lambda: float(sum(host.pond[c] for c in cells_all) * area)      # the SUMP cells' pond (not the whole host)
        times, ponds, fulls, rets, runs, outs, exs, infl = [t], [sump_pond()], [False], [0.0], [0.0], [0.0], [0.0], [0.0]
        ews, eds, fars, gaps, spills, Vs, rseg = [0.0], [0.0], [0.0], [0.0], [0.0], [V.copy()], [np.zeros(n)]
        qvol, s_wet, s_dry, s_far, s_psi, s_wf, s_head, s_dS, s_cl = ([0.0], [np.zeros(n)], [np.zeros(n)], [np.zeros(n)], [np.zeros(n)],
                                                                      [np.zeros(n)], [np.full(n, np.nan)], [np.zeros(n)], [np.zeros(n)])
        s_psi_dry, s_ss, s_us = [np.full(n, np.nan)], [np.zeros(n)], [np.zeros(n)]
        P = len(self.part_names)
        p_dS, p_Q, p_F, p_src = [np.zeros(P)], [np.zeros(P)], [np.zeros(P)], [np.zeros(P)]     # W4b-2n M29 (d)
        n_links = len(net.links)
        lvol = [np.zeros(n_links)]
        pics, picc, picf = [0], [0.0], [0.0]
        fbi, fbr, fbf, fbh, fbo, fbs, fbn = [0], [0.0], [False], [0], [0.0], [0.0], [0]
        runoff_prev = host.runoff_out
        fb = self.feedback
        hold_carry = False
        refine = bool(fb is not None and fb.get("on_limit") == "refine")   # W4b-3b M50
        self._refine_on, self._forced, self._cursor, self._next_id, self._flag_run = refine, [], 0, 0, 0
        self._lineage, self._m40_refine = None, np.zeros(2)
        self.refine_log, self.refine_depths = [], []
        depth, parent_id, attempt_id, att_ix = 0, None, None, 0
        while t < t_end - 1e-9:
            k_chunk = len(times) - 1                             # this chunk's index in the run (X0: the absolute index)
            if refine:                                            # W4b-3b §12-1: the stop rule's run of booked flags, recorded
                self._flag_run = self._flag_run_of(fbf)
            if on_chunk_start is not None:
                on_chunk_start(k_chunk, self.checkpoint(t, V, removed_prev, q_hat, q_prev, overflow_rate, exch_rate))
            if self.substep_record:                               # W4b-2i M40: fresh step logs for the chunk
                self._m40_attach()
            depth, parent_id = 0, None
            if refine and self._forced:                           # W4b-3b M50: the forced queue before the rule or the schedule
                dt, depth, parent_id = self._forced.pop(0)
            elif sched is None:
                dt = self.chunk_length(t, t_end, q_hat, q_prev)
            else:
                ci = self._cursor if refine else k_chunk         # W4b-3b §11-2: under refine the cursor moves once per parent
                if ci >= len(sched):
                    raise RuntimeError("schedule= exhausted before t_end")
                dt = sched[ci]
                if refine:
                    self._cursor += 1
            if refine:
                if quantize is not None and int(round(float(dt) / BASE_UNIT)) < int(self.drain_pieces):
                    raise ValueError(f"W4b-3b §12-6: a chunk of {dt!r} d is shorter than drain_pieces={self.drain_pieces} base units")
                attempt_id, att_ix = self._new_id(), 0
                self._lineage = dict(depth=int(depth), parent=parent_id, attempt_id=int(attempt_id))
                host.attempt_id = int(attempt_id)                 # W4b-3c (f): the host's launches carry the attempt id
            if ctl is not None:                                   # W4b-2u M44: this chunk's parent-based ceilings
                self.submodel_dt_frac = float(ctl[k_chunk]["radial_frac"])
                self.substeps = int(ctl[k_chunk]["substeps"])
                host.max_step_abs = float(ctl[k_chunk]["host_cap"])
            r = float(rain(t))
            hs = None
            n_pic, pic_change, pic_shift = 0, 0.0, 0.0
            n_fb, fb_resid, fb_flag, halvings, om, fb_shift, n_rest = 0, 0.0, False, 0, 0.0, 0.0, 0
            if fb is None:
                # ---- 1. network + sub-models over dt (the sequential scheme; with `picard` the W4b-1c fill-side feedback) ----
                inflow = np.array([removed_prev.get(s.sid, 0.0) / dt for s in net.segments])
                if self.supply is not None:
                    inflow = inflow + np.asarray(self.supply(t, t + dt), float) / dt
                cts = self.contacts(V)
                psi_far = np.array([cts[k][2] if k in cts else 0.0 for k in range(n)])
                tw = time.perf_counter()
                try:
                    E, Ew, Ed, F, states, wets = self._advance_submodels(dt, V, cts)
                except RuntimeError as err:                      # a sub-model collapse: keep everything for the post-mortem, then fail loudly
                    self._crash_dump(err, t, dt, V, psi_far, times, Vs, rseg, ews, eds, fars, spills, infl, ponds)
                    raise
                self.timing["submodels"] += time.perf_counter() - tw; tw = time.perf_counter()
                res = self.solver.run(V, t_end=dt, dt=dt / self.substeps, inflow=lambda tt: inflow,
                                      exchange=lambda tt, h: E)
                self.timing["network"] += time.perf_counter() - tw; tw = time.perf_counter()
                if self.picard is not None and states:
                    # W4b-1c M13: the conservative within-chunk feedback -- the contacts at the chunk's MID level, every
                    # sub-model restored to its chunk-start state and re-advanced, the network re-solved from V under the
                    # new E, until E stops moving; the last iterate is what the network, the host and the ledger all see
                    E_first = E.copy()
                    for it in range(int(self.picard["max_iter"])):
                        V_mid = 0.5 * (V + res.V[-1])
                        cts2 = self.contacts(V_mid)
                        self._restore_submodels(states)
                        E2, Ew2, Ed2, F2, _st2, wets2 = self._advance_submodels(dt, V_mid, cts2)
                        change = float(np.abs(E2 - E).max()); scale = max(float(np.abs(E2).max()), 1e-6)
                        E, Ew, Ed, F, wets, cts = E2, Ew2, Ed2, F2, wets2, cts2
                        res = self.solver.run(V, t_end=dt, dt=dt / self.substeps, inflow=lambda tt: inflow,
                                              exchange=lambda tt, h: E)
                        n_pic, pic_change = it + 1, change / scale
                        if change <= float(self.picard["tol"]) * scale:
                            break
                    pic_shift = float(np.abs(E - E_first).max())
                    psi_far = np.array([cts[k][2] if k in cts else 0.0 for k in range(n)])
                    self.timing["picard"] += time.perf_counter() - tw; tw = time.perf_counter()
                E, Ew, Ed, F, gap_chunk, gap_after, accepted, proposed = self._correct(dt, V, cts, E, Ew, Ed, F, states, res)
            else:
                # ---- W4b-1d M15/M16: the interface iterated -- x = (V_mid, the far band pressures); iterate 0 = the sequential
                # scheme; the booked iterate is the one whose residual was measured from its own outputs; Aitken relaxation;
                # at the limit the chunk is halved, then accepted flagged (prereg §2.3-2.4) ----
                fb_host = bool(fb["host"])
                tw_fb = time.perf_counter()
                dt_first = dt
                hold_carry = fb.get("halving", "registered") == "hold_rate"   # W4b-1d-diag X3: the pending delivered at the FIRST attempt's rate
                arch = self.archive_iterates
                while True:                                       # the halving loop
                    if m47:                                       # W4b-2d M47 (§10-1, §10-2): iterate 0 delivers max(P + c, 0)
                        plan = self._m47_plan(dt, V, cells_all, exch_rate)
                        A = {s.sid: max(plan[s.sid] + carry[s.sid], 0.0) for s in net.segments}
                        inflow = np.array([A[s.sid] / dt for s in net.segments])
                        dwE0 = {sid: np.asarray(dw["E"], float).copy() for sid, dw in self.drywells.items()}
                    else:
                        inflow = np.array([removed_prev.get(s.sid, 0.0) / (dt_first if hold_carry else dt) for s in net.segments])
                    if self.supply is not None:
                        inflow = inflow + np.asarray(self.supply(t, t + dt), float) / dt
                    states0 = {k: (self.subs[s.sid].state(), self.dry[s.sid].state() if s.sid in self.dry else None)
                               for k, s in enumerate(net.segments) if s.sid in self.subs}
                    snap = host.snapshot() if fb_host else None
                    Psi = {s.sid: np.array(self._far_psi(s.sid), float) for s in net.segments if s.sid in self.subs}
                    V_mid = V.copy()
                    if probe is not None and halvings == int(probe_attempt):     # W4b-2e M31 (W4b-2w: at the attempt); nothing booked
                        return self._probe(probe, k_chunk, t, dt, r, V, inflow, states0, snap, Psi, q_hat, cells_all)
                    om, r_prev, E_first, converged, hist = float(fb["omega0"]), None, None, False, []
                    om_used = None
                    crash = lambda err: self._crash_dump(err, t, dt, V, np.array([0.0] * n), times, Vs, rseg, ews, eds, fars, spills, infl, ponds)
                    try:
                        for it in range(int(fb["max_iter"])):
                            if it > 0:
                                self._restore_submodels(states0)
                            x = self._fb_iterate(dt, r, V, inflow, V_mid, Psi, fb_host, q_hat, cells_all, on_fail=crash)   # W4b-2e: the shared body
                            cts, E, Ew, Ed, F, states, wets, res = (x[k_] for k_ in ("cts", "E", "Ew", "Ed", "F", "states", "wets", "res"))
                            gap_chunk, gap_after, accepted, proposed = x["gap_chunk"], x["gap_after"], x["accepted"], x["proposed"]
                            if E_first is None:
                                E_first = E.copy()
                            if fb_host:
                                hs = x["hs"]
                            Psi_out, V_mid_out, rvec, tol_p, prop = x["Psi_out"], x["V_mid_out"], x["rvec"], x["tol_p"], x["proposal"]
                            fb_resid = float(np.abs(rvec).max()) if rvec.size else 0.0
                            hist.append(fb_resid)
                            if m47:                                   # W4b-2d M47 (§10-3, §11-3): this iterate's checked read-back and books
                                rb = self._readback(t, dt, hs, cells_all)
                                R47, tgt47, self._m47_iter = self._m47_books(dt, hs, rb[0], A, carry)
                                self._m47_iter["plan_m3"] = [float(plan[s.sid]) for s in net.segments]
                            self.fb_last = dict(V_mid=V_mid.copy(), V_mid_out=V_mid_out.copy(), Psi={k_: v_.copy() for k_, v_ in Psi.items()},
                                                Psi_out={k_: np.array(v_, float).copy() for k_, v_ in Psi_out.items()}, E=E.copy(), dt=float(dt), resid=fb_resid)
                            n_fb = it + 1
                            if arch:
                                self._archive_iterate(k_chunk, halvings + att_ix, it, t, dt, inflow, V_mid, Psi, V_mid_out, Psi_out, rvec, tol_p, om_used,
                                                      E, Ew, Ed, F, accepted, gap_chunk, wets, cts, res, hs, cells_all, proposal=prop)
                            if fb_resid <= 1.0 and (not m47 or self._m47_iter["converged_capture"]):
                                converged = True
                                break
                            if it == int(fb["max_iter"]) - 1:
                                break                                 # the limit: the last iterate stands unless the chunk is halved
                            if fb.get("relax") == "aitken" and r_prev is not None:
                                om = self._aitken(om, r_prev, rvec)
                            if arch:
                                self._iter_set(omega_out=float(om))
                            om_used = om
                            r_prev = rvec
                            V_mid = self._fb_update(V_mid, om, V_mid_out)            # W4b-2w M32: projected with WL
                            if fb_host:
                                Psi = {sid: Psi[sid] + om * (Psi_out[sid] - Psi[sid]) for sid in Psi}
                                host.restore(snap, reason="feedback"); n_rest += 1
                            if m47:                                   # the next iterate delivers the clipped target, unrelaxed (omega = 1)
                                if self.m52_relax is None or self.m52_relax == 1.0:
                                    A = dict(tgt47)
                                else:                                 # W4b-3d M52 (§11-5): A + w (T - A), T the clipped target
                                    w52 = self.m52_relax
                                    A = {sid: A[sid] + w52 * (tgt47[sid] - A[sid]) for sid in A}
                                inflow = np.array([A[s.sid] / dt for s in net.segments])
                    except Exception:
                        if m47:                                   # W4b-2d M47 (§10-3, §11-3): before the commit point -- the chunk start
                            self._restore_submodels(states0)      # restored, no booked state, the incoming carry kept
                            for sid_, e_ in dwE0.items():
                                self.drywells[sid_]["E"] = e_.copy()
                            host.restore(snap, reason="failure")
                        raise
                    if refine and not converged and depth < int(fb["max_refine"]):   # W4b-3b M50 (§11-1): refine the attempt
                        halves = refine_split(dt, quantized=quantize is not None, drain_pieces=self.drain_pieces, dt_h_min=self.dt_h_min)
                        if halves is not None:
                            L1, L2 = halves
                            self._restore_submodels(states0)      # the transaction: the chunk start, nothing of the attempt booked
                            if m47:
                                for sid_, e_ in dwE0.items():
                                    self.drywells[sid_]["E"] = e_.copy()
                            host.restore(snap, reason="refine"); n_rest += 1
                            md = self._m40_discard() if self.substep_record else None
                            if arch:
                                self._emit(dict(event="attempt_discard", k=int(k_chunk), attempt=int(halvings + att_ix), attempt_id=int(attempt_id),
                                                reason="refine", **({} if md is None else dict(m40_n_acc=int(md[0]), m40_n_fail=int(md[1])))))
                            self.refine_log.append(dict(t=float(t), L=float(dt), L1=float(L1), L2=float(L2), depth=int(depth),
                                                        attempt_id=int(attempt_id), k=int(k_chunk), resid=[float(x) for x in hist]))
                            self._forced.insert(0, (float(L2), depth + 1, int(attempt_id)))
                            parent_id, depth, dt = int(attempt_id), depth + 1, float(L1)
                            attempt_id, att_ix = self._new_id(), att_ix + 1
                            self._lineage = dict(depth=int(depth), parent=parent_id, attempt_id=int(attempt_id))
                            host.attempt_id = int(attempt_id)     # W4b-3c (f)
                            self._m47_iter = None
                            continue
                    if converged or fb.get("on_limit") != "halve" or halvings >= int(fb["max_halvings"]):
                        break
                    dt2 = float(quantize(dt / 2.0)) if quantize is not None else dt / 2.0
                    if dt2 < self.dt_h_min - 1e-15 or dt2 >= dt - 1e-15:
                        break
                    self._restore_submodels(states0)
                    if fb_host:
                        host.restore(snap, reason="feedback"); n_rest += 1
                    dt, halvings = dt2, halvings + 1
                if probe is not None:
                    raise ValueError(f"probe_attempt {probe_attempt}: the first chunk ended at attempt {halvings}")
                fb_flag = not converged
                if arch and self.fb_iterates:
                    self._iter_accept(fb_flag)                    # the selected iterate: the last one run (booked at the chunk commit)
                fb_shift = float(np.abs(E - E_first).max())
                if fb_flag:
                    self.fb_log.append(dict(t=float(t), dt=float(dt), resid=[float(x) for x in hist], iters=int(n_fb), halvings=int(halvings), omega=float(om)))
                fb_flagged += int(fb_flag); fb_halvings_tot += halvings; fb_restores += n_rest; fb_iters_tot += n_fb
                psi_far = np.array([cts[k][2] if k in cts else 0.0 for k in range(n)])
                self.timing["feedback"] += time.perf_counter() - tw_fb
            proposed_cum += proposed
            V = res.V[-1]
            if self.network_record:                               # W4b-2j M43: the booked solve's path through the chunk
                self._m43["t"].append(t + np.array(res.times, float))
                self._m43["V"].append(np.array(res.V, float))
            outlet_chunk = float(res.outlet_cum[-1].sum())
            outlet_cum += outlet_chunk
            overflow_rate = res.overflow_cum[-1] / dt
            exch_rate = accepted
            exchange_cum += float(res.exchange_cum[-1].sum())
            gap_cum += gap_chunk
            gap_after_cum += gap_after
            wet_cum += float(Ew.sum() * dt); dry_cum += float(Ed.sum() * dt); far_cum += float(F.sum() * dt)
            # ---- 2. host chunk (already run inside the interface loop when feedback["host"]) ----
            if hs is None:
                hs = self._host_step(dt, r, V, overflow_rate, exch_rate, Ew, Ed, cts, q_hat, cells_all)
            rejected += hs["rejected"]; trips_accepted += hs["trips_accepted"]; over_pond_cum += hs["over_pond"]
            ret_total = hs["ret_total"]
            # ---- 3. read back ----
            captured, captured_tot, spill_chunk = self._readback(t, dt, hs, cells_all) if not m47 else rb   # M47: the committed iterate's
            spill_cum += spill_chunk
            for k, s in enumerate(net.segments):
                cap_k = float(sum(captured[c] for c in self.seg_sump.get(s.sid, [])))
                if m47:
                    continue                                      # W4b-2d M47: no lag pending (removed_prev stays 0); the carry below
                # the registered rule books the chunk's capture as the next chunk's pending; under hold_rate (X3) the part of
                # the previous pending NOT delivered in a halved chunk is carried too
                removed_prev[s.sid] = cap_k if not hold_carry else float(removed_prev.get(s.sid, 0.0) - inflow[k] * dt + cap_k)
            if m47:                                               # W4b-2d M47 (§10-2): c_{k+1} = c_k + R_k - A_k, the committed iterate's books
                for s in net.segments:
                    carry[s.sid] = carry[s.sid] + R47[s.sid] - A[s.sid]
                s_cap.append(np.array([R47[s.sid] for s in net.segments], float))
                s_del.append(np.array([A[s.sid] for s in net.segments], float))
                s_car.append(np.array([carry[s.sid] for s in net.segments], float))
            P_before = hs["P_before"]
            for c in cells_all:
                dP = (host.pond[c] - P_before[c]) * area
                q_prev[c] = q_hat[c]
                q_hat[c] = max((captured_tot[c] + dP) / (dt * area), 0.0) if host.pond[c] > 1e-12 else 0.0
            if self._rf == 1.0:
                rain_cum += r * dt * host.nx * host.ny * area
            else:                                                 # W5-i B2: what the host received (the rest is `supplied`)
                rain_cum += r * dt * area * (host.nx * host.ny - (1.0 - self._rf) * len(cells_all))
            if self.supply is not None:
                supplied_cum += float(np.sum(self.supply(t, t + dt)))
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
            s_psi_dry.append(self._diag["far_dry"].copy()); s_ss.append(self._diag["s_sum"].copy()); s_us.append(self._diag["u_sum"].copy())
            s_wf.append(wets.copy()); s_head.append(self._diag["head"].copy()); s_dS.append(self._diag["dS_sub"].copy()); s_cl.append(self._diag["closure"].copy())
            for lst, key in ((p_dS, "part_dS"), (p_Q, "part_Q"), (p_F, "part_F"), (p_src, "part_src")):
                lst.append(np.array(self._diag.get(key, np.zeros(P)), float).copy())
            lvol.append(np.array(res.link_cum[-1], float).copy() if res.link_cum.size else np.zeros(n_links))
            pics.append(n_pic); picc.append(pic_change); picf.append(pic_shift)
            fbi.append(n_fb); fbr.append(fb_resid); fbf.append(fb_flag); fbh.append(halvings); fbo.append(om); fbs.append(fb_shift); fbn.append(n_rest)
            runoff_prev = host.runoff_out
            if self.substep_record:                               # W4b-2i M40: the booked chunk's record
                self._m40_commit()
            if self._m44 is not None:                             # W4b-2u M44: the booked chunk's realized controls
                self._m44["radial_frac"].append(float(self.submodel_dt_frac))
                self._m44["host_cap"].append(float(host.max_step_abs))
                self._m44["substeps"].append(int(self.substeps))
            if refine:
                self.refine_depths.append(int(depth))
            if self.archive_iterates:
                self._chunk_commit(k_chunk, times[-2], dt, t, fb_flag,
                                   **({} if not refine else dict(depth=int(depth), parent=parent_id, attempt_id=int(attempt_id))))
            if m47:                                               # W4b-2d M47 (§11-3, §11-6): the carry is published after the chunk's commit event
                self._m47_carry = dict(carry)
            if stop_when is not None:                             # W4b-2n M29 (b)
                why = stop_when(k_chunk, dict(t=float(t), flagged=bool(fb_flag), wall_s=time.perf_counter() - t_run0))
                if why:
                    self.stopped = dict(reason=str(why), t=float(t), chunk=int(k_chunk), flagged=int(fb_flagged))
                    break
        if self.substep_record:
            self._m40_detach()
        if final_checkpoint and on_chunk_start is not None:      # W4b-2v M39: the end state, as the next chunk's start would be
            if refine:                                            # W4b-3c (f): the run of flags refreshed for the end state
                self._flag_run = self._flag_run_of(fbf)
            on_chunk_start(len(times) - 1, self.checkpoint(t, V, removed_prev, q_hat, q_prev, overflow_rate, exch_rate))
        pending = float(sum(removed_prev.values())) if not m47 else float(sum(carry.values()))   # W4b-2d M47: the carry
        led = dict(rain=rain_cum, dS_host=host.storage() - S_host0, dS_pond=host.pond_volume() - P0,
                   dS_network=float(V.sum()) - V0_sum, V_end=float(V.sum()), V0=V0_sum, runoff_out=host.runoff_out - runoff0, subsurf_out=host.subsurf_out - subsurf0,
                   runoff0=runoff0, subsurf0=subsurf0, ledger_version=2,            # the meters' start baselines (a replay's host carries the original run's); version 2 = start-relative
                   Q_outlet=outlet_cum, pending=pending, pending0=pending0, exchange=exchange_cum, spill=spill_cum, **{"return": return_cum},
                   over_pond_on_trip=over_pond_cum, rejected=rejected, trips_accepted=trips_accepted, t_end=t,
                   exchange_proposed=proposed_cum, exchange_accepted=exchange_cum, exchange_gap=gap_cum, exchange_gap_after=gap_after_cum,
                   exchange_wet=wet_cum, exchange_dry=dry_cum, far_field=far_cum,
                   feedback_flagged=fb_flagged, feedback_halvings=fb_halvings_tot, feedback_host_restores=fb_restores, feedback_iters_total=fb_iters_tot)
        led["resid"] = (led["rain"] + pending0 - led["dS_host"] - led["dS_pond"] - led["dS_network"] - led["runoff_out"]
                        - led["subsurf_out"] - led["Q_outlet"] - led["pending"])
        if self.supply is not None:                               # W4b-1f C2: the external supply is an input of the system
            led["supplied"] = supplied_cum
            led["resid"] += supplied_cum
        closure = max([m.ledger_closure for m in self.subs.values()] + [m.ledger_closure for m in self.dry.values()],
                      default=float("nan"))
        out = CouplerResult(times=np.array(times), pond_sump=np.array(ponds), network_full=np.array(fulls),
                             return_rate=np.array(rets), runoff_rate=np.array(runs), outlet_rate=np.array(outs),
                             ledger=led, submodel_closure=closure, exchange_rate=np.array(exs), network_inflow=np.array(infl),
                             exchange_wet=np.array(ews), exchange_dry=np.array(eds), far_rate=np.array(fars),
                             exchange_gap=np.array(gaps), V_seg=np.array(Vs), spill=np.array(spills), return_seg=np.array(rseg),
                             outlet_vol=np.array(qvol), seg_wet=np.array(s_wet), seg_dry=np.array(s_dry), seg_far=np.array(s_far),
                             seg_psi_far=np.array(s_psi), seg_wet_frac=np.array(s_wf), seg_head=np.array(s_head),
                             seg_dS_sub=np.array(s_dS), seg_closure=np.array(s_cl), seg_psi_far_dry=np.array(s_psi_dry),
                             seg_s_sum=np.array(s_ss), seg_u_sum=np.array(s_us),
                             picard_iters=np.array(pics), picard_change=np.array(picc), picard_shift=np.array(picf),
                             fb_iters=np.array(fbi), fb_resid=np.array(fbr), fb_flag=np.array(fbf), fb_halvings=np.array(fbh),
                             fb_omega=np.array(fbo), fb_shift=np.array(fbs), fb_host_restores=np.array(fbn),
                             link_vol=np.array(lvol).reshape(len(lvol), n_links),
                             part_dS=np.array(p_dS).reshape(len(p_dS), P), part_Q=np.array(p_Q).reshape(len(p_Q), P),
                             part_F=np.array(p_F).reshape(len(p_F), P), part_src=np.array(p_src).reshape(len(p_src), P),
                             **({} if not m47 else dict(seg_capture=np.array(s_cap).reshape(len(s_cap), n))))
        if m47:                                                   # W4b-2d M47: the two series beside the dataclass fields
            out.seg_delivered = np.array(s_del).reshape(len(s_del), n)
            out.seg_carry = np.array(s_car).reshape(len(s_car), n)
        return out

    # ---- W4b-1e M21 (prereg 2026-10-02 §2.1, §8-3, §8-4): the fixed-history mode -------------------------------------
    def _run_prescribed(self, t_end, schedule, V0=None):
        """The registered interface loop with host=False on a PRESCRIBED history, no host step. Per chunk k the far band
        pressures the sub-models see are `psi[sid][k]` and the capture during the chunk is `capture[k]` [m^3 per segment].
        The handoff: 'lag' (the registered rule) delivers chunk k - 1's capture during chunk k (chunk 0: `pending0`) and
        leaves the last chunk's capture pending; 'same' delivers chunk k's own capture during chunk k (chunk 0 plus
        `pending0`) and leaves nothing pending. `inflow` [(chunks, n) m^3/d], when given, is delivered as is (the
        self-history path under lag: the archived records' own rates, no arithmetic). The loop is the registered one with
        the far side fixed: x = V_mid, the fill-side residual h(V_mid,out) - h(V_mid) over tol_p, Aitken from omega0, at
        the limit the last iterate booked FLAGGED (no halving: the schedule is forced). No read-back, no spill; the
        network's overflow (the 'return') leaves the system. Ledger: delivered = dS_network + Q_outlet + return +
        exchange + resid_network; captured + pending0 = delivered + pending (capture_identity); resid = both together."""
        pr, net, fb = self.prescribed, self.net, self.feedback
        n = net.n
        if schedule is None:
            raise ValueError("prescribed= needs schedule=")
        sched = [float(x) for x in schedule]
        m = len(sched)
        quantize = getattr(self.host, "quantize", None)
        if abs(sum(sched) - t_end) > 1e-9 or any(x <= 0 for x in sched) or \
                (quantize is not None and any(abs(float(quantize(x)) - x) > 1e-12 for x in sched)):
            raise ValueError("schedule= does not tile [0, t_end] on the host clock")
        C = np.asarray(pr["capture"], float)
        if C.shape != (m, n) or not np.all(np.isfinite(C)) or np.any(C < 0.0):
            raise ValueError(f"capture must be a finite non-negative (chunks, n) = {(m, n)} array, got {C.shape}")
        handoff = pr.get("handoff", "lag")
        P0 = np.zeros(n) if pr.get("pending0") is None else np.asarray(pr["pending0"], float)
        rates = None if pr.get("inflow") is None else np.asarray(pr["inflow"], float)
        if rates is not None and (rates.shape != (m, n) or not np.all(np.isfinite(rates)) or np.any(rates < 0.0)):
            raise ValueError("inflow must be a finite non-negative (chunks, n) array")
        psi = {int(sid): np.asarray(v, float) for sid, v in pr["psi"].items()}
        for s in net.segments:
            if s.sid in self.subs and (s.sid not in psi or psi[s.sid].shape[0] != m or not np.all(np.isfinite(psi[s.sid]))):
                raise ValueError(f"psi for segment {s.sid} must be finite with {m} chunks")
        V = np.zeros(n) if V0 is None else np.asarray(V0, float).copy()
        V0_sum = float(V.sum())
        t = 0.0
        outlet_cum = exchange_cum = proposed_cum = gap_cum = gap_after_cum = 0.0
        wet_cum = dry_cum = far_cum = return_cum = delivered_cum = captured_cum = 0.0
        fb_flagged = fb_iters_tot = 0
        times, fulls, rets, outs, exs, infl = [t], [False], [0.0], [0.0], [0.0], [0.0]
        ews, eds, fars, gaps, Vs, rseg = [0.0], [0.0], [0.0], [0.0], [V.copy()], [np.zeros(n)]
        qvol, s_wet, s_dry, s_far, s_psi, s_wf, s_head, s_dS, s_cl = ([0.0], [np.zeros(n)], [np.zeros(n)], [np.zeros(n)], [np.zeros(n)],
                                                                      [np.zeros(n)], [np.full(n, np.nan)], [np.zeros(n)], [np.zeros(n)])
        s_psi_dry, s_ss, s_us = [np.full(n, np.nan)], [np.zeros(n)], [np.zeros(n)]
        fbi, fbr, fbf, fbo, fbs = [0], [0.0], [False], [0.0], [0.0]
        caps, s_cap, s_inf = [0.0], [np.zeros(n)], [np.zeros(n)]
        arch = self.archive_iterates
        tol_p = float(fb["tol_p"])
        for k_chunk in range(m):
            dt = sched[k_chunk]
            if rates is not None:
                inflow = rates[k_chunk].copy()
            elif handoff == "lag":
                inflow = (P0 if k_chunk == 0 else C[k_chunk - 1]) / dt
            else:
                inflow = ((C[k_chunk] + P0) if k_chunk == 0 else C[k_chunk]) / dt
            tw_fb = time.perf_counter()
            states0 = {k: (self.subs[s.sid].state(), self.dry[s.sid].state() if s.sid in self.dry else None)
                       for k, s in enumerate(net.segments) if s.sid in self.subs}
            Psi = {s.sid: psi[s.sid][k_chunk].copy() for s in net.segments if s.sid in self.subs}
            V_mid = V.copy()
            om, r_prev, E_first, converged, hist, om_used = float(fb["omega0"]), None, None, False, [], None
            for it in range(int(fb["max_iter"])):
                if it > 0:
                    self._restore_submodels(states0)
                try:
                    cts, E, Ew, Ed, F, states, wets, res = self._iterate(dt, V, inflow, V_mid, Psi)
                except RuntimeError as err:
                    self._crash_dump(err, t, dt, V, np.zeros(n), times, Vs, rseg, ews, eds, fars, [0.0] * len(times), infl, [0.0] * len(times))
                    raise
                prop = dict(E=E.copy(), Ew=Ew.copy(), Ed=Ed.copy(), F=F.copy()) if arch else None
                E, Ew, Ed, F, gap_chunk, gap_after, accepted, proposed = self._correct(dt, V_mid, cts, E, Ew, Ed, F, states, res)
                if E_first is None:
                    E_first = E.copy()
                V_end = res.V[-1]
                V_mid_out = 0.5 * (V + V_end)
                rvec = (net.h_of_V(V_mid_out) - net.h_of_V(V_mid)) / tol_p
                fb_resid = float(np.abs(rvec).max()) if rvec.size else 0.0
                hist.append(fb_resid)
                n_fb = it + 1
                if arch:
                    self._archive_iterate(k_chunk, 0, it, t, dt, inflow, V_mid, Psi, V_mid_out, Psi, rvec, tol_p, om_used,
                                          E, Ew, Ed, F, accepted, gap_chunk, wets, cts, res, None, [], proposal=prop)
                    self._iter_set(capture_prescribed_m3={str(s.sid): float(C[k_chunk, k]) for k, s in enumerate(net.segments)})
                if fb_resid <= 1.0:
                    converged = True
                    break
                if it == int(fb["max_iter"]) - 1:
                    break
                if fb.get("relax") == "aitken" and r_prev is not None:
                    om = self._aitken(om, r_prev, rvec)
                if arch:
                    self._iter_set(omega_out=float(om))
                om_used = om
                r_prev = rvec
                V_mid = V_mid + om * (V_mid_out - V_mid)
            fb_flag = not converged
            if arch and self.fb_iterates:
                self._iter_accept(fb_flag)
            fb_shift = float(np.abs(E - E_first).max())
            if fb_flag:
                self.fb_log.append(dict(t=float(t), dt=float(dt), resid=[float(x) for x in hist], iters=int(n_fb), halvings=0, omega=float(om)))
            fb_flagged += int(fb_flag); fb_iters_tot += n_fb
            psi_far = np.array([cts[k][2] if k in cts else 0.0 for k in range(n)])
            self.timing["feedback"] += time.perf_counter() - tw_fb
            proposed_cum += proposed
            V = res.V[-1]
            outlet_chunk = float(res.outlet_cum[-1].sum())
            outlet_cum += outlet_chunk
            overflow_rate = res.overflow_cum[-1] / dt
            exchange_cum += float(res.exchange_cum[-1].sum())
            gap_cum += gap_chunk
            gap_after_cum += gap_after
            wet_cum += float(Ew.sum() * dt); dry_cum += float(Ed.sum() * dt); far_cum += float(F.sum() * dt)
            ret_total = 0.0
            for k in range(n):                              # the registered return's sum (`_host_step`), booked as an exit
                if overflow_rate[k] > 0:
                    ret_total += overflow_rate[k]
            return_cum += ret_total * dt
            delivered_cum += float(inflow.sum()) * dt
            captured_cum += float(C[k_chunk].sum())
            self.timing["chunks"] += 1
            t += dt
            times.append(t)
            fulls.append(bool(np.any(V >= net.V_max() * (1 - 1e-9))))
            rets.append(ret_total); outs.append(float(res.outlet_rate[-1].sum())); exs.append(float(accepted.sum()))
            infl.append(float(inflow.sum()) * dt)
            ews.append(float(Ew.sum())); eds.append(float(Ed.sum())); fars.append(float(F.sum()))
            gaps.append(gap_chunk); Vs.append(V.copy()); rseg.append(overflow_rate.copy())
            qvol.append(outlet_chunk); s_wet.append(Ew.copy()); s_dry.append(Ed.copy()); s_far.append(F.copy()); s_psi.append(psi_far.copy())
            s_psi_dry.append(self._diag["far_dry"].copy()); s_ss.append(self._diag["s_sum"].copy()); s_us.append(self._diag["u_sum"].copy())
            s_wf.append(wets.copy()); s_head.append(self._diag["head"].copy()); s_dS.append(self._diag["dS_sub"].copy()); s_cl.append(self._diag["closure"].copy())
            fbi.append(n_fb); fbr.append(fb_resid); fbf.append(fb_flag); fbo.append(om); fbs.append(fb_shift)
            caps.append(float(C[k_chunk].sum())); s_cap.append(C[k_chunk].copy()); s_inf.append(inflow * dt)
            if arch:
                self._chunk_commit(k_chunk, times[-2], dt, t, fb_flag)
        pending = float(C[-1].sum()) if (handoff == "lag" and m) else 0.0
        if handoff == "lag" and m == 0:
            pending = float(P0.sum())
        led = dict(prescribed=True, handoff=handoff, explicit_inflow=rates is not None,
                   rain=0.0, dS_host=0.0, dS_pond=0.0, dS_network=float(V.sum()) - V0_sum, V_end=float(V.sum()), V0=V0_sum,
                   runoff_out=0.0, subsurf_out=0.0, runoff0=0.0, subsurf0=0.0, ledger_version=2,
                   Q_outlet=outlet_cum, pending=pending, pending0=float(P0.sum()), exchange=exchange_cum, spill=0.0, **{"return": return_cum},
                   delivered=delivered_cum, captured=captured_cum,
                   over_pond_on_trip=0.0, rejected=0, trips_accepted=0, t_end=t,
                   exchange_proposed=proposed_cum, exchange_accepted=exchange_cum, exchange_gap=gap_cum, exchange_gap_after=gap_after_cum,
                   exchange_wet=wet_cum, exchange_dry=dry_cum, far_field=far_cum,
                   feedback_flagged=fb_flagged, feedback_halvings=0, feedback_host_restores=0, feedback_iters_total=fb_iters_tot)
        led["resid_network"] = led["delivered"] - led["dS_network"] - led["Q_outlet"] - led["return"] - led["exchange"]
        led["capture_identity"] = led["captured"] + led["pending0"] - led["pending"] - led["delivered"]
        led["resid"] = (led["captured"] + led["pending0"] - led["pending"] - led["dS_network"] - led["Q_outlet"] - led["return"]
                        - led["exchange"])
        closure = max([mm.ledger_closure for mm in self.subs.values()] + [mm.ledger_closure for mm in self.dry.values()],
                      default=float("nan"))
        z0 = np.zeros(len(times))
        return CouplerResult(times=np.array(times), pond_sump=z0.copy(), network_full=np.array(fulls),
                             return_rate=np.array(rets), runoff_rate=z0.copy(), outlet_rate=np.array(outs),
                             ledger=led, submodel_closure=closure, exchange_rate=np.array(exs), network_inflow=np.array(infl),
                             exchange_wet=np.array(ews), exchange_dry=np.array(eds), far_rate=np.array(fars),
                             exchange_gap=np.array(gaps), V_seg=np.array(Vs), spill=z0.copy(), return_seg=np.array(rseg),
                             outlet_vol=np.array(qvol), seg_wet=np.array(s_wet), seg_dry=np.array(s_dry), seg_far=np.array(s_far),
                             seg_psi_far=np.array(s_psi), seg_wet_frac=np.array(s_wf), seg_head=np.array(s_head),
                             seg_dS_sub=np.array(s_dS), seg_closure=np.array(s_cl), seg_psi_far_dry=np.array(s_psi_dry),
                             seg_s_sum=np.array(s_ss), seg_u_sum=np.array(s_us),
                             picard_iters=np.zeros(len(times), int), picard_change=z0.copy(), picard_shift=z0.copy(),
                             fb_iters=np.array(fbi), fb_resid=np.array(fbr), fb_flag=np.array(fbf), fb_halvings=np.zeros(len(times), int),
                             fb_omega=np.array(fbo), fb_shift=np.array(fbs), fb_host_restores=np.zeros(len(times), int),
                             capture=np.array(caps), seg_capture=np.array(s_cap), seg_inflow=np.array(s_inf))
