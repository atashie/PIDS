#!/usr/bin/env python3
"""W4a gates H0-H5 (docs/plans/2026-09-25-W4a-parflow-host-prereg.md): the ParFlow host adapter on the G0
quarter-acre with the A3 skin. Serial, native ParFlow. Each gate runs in its own directory under --out and
writes <gate>.json (the registered numbers) and <gate>.npz (series, final fields).

    PARFLOW_DIR=~/parflow/install ../../.venv/bin/python w4a_host_gates.py --gates H0,H1,H2,H3,H4,H5
"""
import argparse
import json
import os
import shutil
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))
import pf_logs                                                    # noqa: E402
from pids_network.sidecar import parflow_host as ph               # noqa: E402
from pids_network.sidecar.coupler import Coupler                  # noqa: E402
from pids_network.sidecar.kernel import Kernel                    # noqa: E402
from pids_network import Segment, Network, Blocked, FreeOutfall  # noqa: E402
from pids_network.exchange.radial import RadialRichards           # noqa: E402
from pids_network.exchange.vg import VanGenuchten                 # noqa: E402

RATE, STORM, REC = 0.5, 0.6, 0.3                                  # loam_ref storm (G0)
SUMP = ((19, 5), (19, 6), (19, 7))                                # on contour, left plane, row j = 19
SPILL_TO = {(19, i): (20, i) for i in (5, 6, 7)}                  # down-valley neighbours
D_S = 0.05
G0_LOAM_A3 = dict(f_edge=0.3931003167, f_ident=0.393136575)       # the counted 1 m realization (G0 record §2)
N_STORM, N_REC_1_48 = 86, 14                                       # storm chunks at ~1/144 d; recession at ~1/48 d
N_STORM_1_48 = 29


def rain_of(t):
    return RATE if t < STORM - 1e-9 else 0.0


def chunks(n_storm, n_rec):
    """Rounded uniform chunk lengths: n_storm over the storm, n_rec over the recession."""
    return [ph.rnd(STORM / n_storm)] * n_storm + [ph.rnd(REC / n_rec)] * n_rec


def fresh(d):
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    return d


def dump(out, gate, data):
    with open(os.path.join(out, f"{gate}.json"), "w") as f:
        json.dump(data, f, indent=1, default=float)
    print(f"[{gate}] " + json.dumps({k: v for k, v in data.items() if not isinstance(v, (list, dict))}, default=float), flush=True)


# ---- H0: the builder, monolithic, exactly the G0 deck's two phases -------------------------------
def phase_totals(wd, name, nframes, cfg):
    P0, S0, _, _ = ph.read_frame(wd, name, 0)
    over = 0.0
    for i in range(1, nframes + 1):
        _, _, O, _ = ph.read_frame(wd, name, i)
        over += float(O.sum()) if O is not None else 0.0
    P1, S1, _, _ = ph.read_frame(wd, name, nframes)
    return dict(S0=ph.storage_of(cfg, S0), S1=ph.storage_of(cfg, S1), P0=float(ph.pond_of(P0).sum() * cfg.area),
                P1=float(ph.pond_of(P1).sum() * cfg.area), over=over)


def gate_H0(out):
    cfg = ph.HostConfig(soil="loam")
    wd = fresh(os.path.join(out, "H0"))
    rain_total = RATE * STORM * cfg.L * cfg.W
    t0 = time.perf_counter()
    r = ph.build_host_run("storm", cfg, wd, ic=("const", -150.0), stop=STORM, dump=STORM / 20, dt0=STORM / 20 / 5,
                          max_step=STORM / 20, top=("const", -RATE), script=__file__)
    with ph._clean_argv(__file__):
        r.run(working_directory=wd)
    assert pf_logs.phase_complete(os.path.join(wd, "storm.out.log"), STORM), "H0 storm incomplete"
    r = ph.build_host_run("rec", cfg, wd, ic=("pfb", "storm.out.press.00020.pfb"), stop=REC, dump=REC / 20,
                          dt0=REC / 20 / 5, max_step=REC / 20, top=("const", 0.0), script=__file__)
    with ph._clean_argv(__file__):
        r.run(working_directory=wd)
    assert pf_logs.phase_complete(os.path.join(wd, "rec.out.log"), REC), "H0 recession incomplete"
    wall = time.perf_counter() - t0
    a, b = phase_totals(wd, "storm", 20, cfg), phase_totals(wd, "rec", 20, cfg)
    over = a["over"] + b["over"]
    f_edge = over / rain_total
    f_ident = (rain_total - (b["S1"] - a["S0"]) - (b["P1"] - a["P0"])) / rain_total
    f_edge_storm = a["over"] / rain_total
    # H0b (hygiene sub-check, not a registered gate): the same storm with the slope and Manning fields as PFBs
    wdb = fresh(os.path.join(out, "H0b"))
    r = ph.build_host_run("storm", cfg, wdb, ic=("const", -150.0), stop=STORM, dump=STORM / 20, dt0=STORM / 20 / 5,
                          max_step=STORM / 20, top=("const", -RATE), slopes="pfb", manning="pfb", script=__file__)
    with ph._clean_argv(__file__):
        r.run(working_directory=wdb)
    ab = phase_totals(wdb, "storm", 20, cfg)
    res = dict(f_edge=f_edge, f_ident=f_ident, books=abs(f_edge - f_ident), f_edge_storm_end=f_edge_storm,
               d_edge_vs_G0_pp=100 * (f_edge - G0_LOAM_A3["f_edge"]), d_ident_vs_G0_pp=100 * (f_ident - G0_LOAM_A3["f_ident"]),
               wall_s=wall, rain_m3=rain_total, runoff_m3=over,
               H0b_pfb_fields_storm_end_delta_pp=100 * (ab["over"] - a["over"]) / rain_total,
               pass_=bool(abs(100 * (f_edge - G0_LOAM_A3["f_edge"])) <= 0.05 and abs(100 * (f_ident - G0_LOAM_A3["f_ident"])) <= 0.05
                          and abs(f_edge - f_ident) <= 1e-3))
    dump(out, "H0", res)
    return res


# ---- H1 / H2 / H5: the adapter driven directly (no network) ----------------------------------------
def drive(cfg, wd, chunk_list, drain_fn=None, psi_i=-150.0):
    """Run chunks with top = rain (- drain on the sump cells via drain_fn(k, dt, host) -> {cell: m/d})."""
    host = ph.ParFlowHost(cfg, wd, psi_i=psi_i)
    rain_total = 0.0
    q_hat = {c: 0.0 for c in cfg.sump_cells}
    series = []
    for k, dt in enumerate(chunk_list):
        r = rain_of(host.t)
        top = np.full((cfg.ny, cfg.nx), r)
        rain_total += r * dt * cfg.area * cfg.nx * cfg.ny
        drains = drain_fn(k, dt, host, q_hat) if drain_fn else {}
        for c, d in drains.items():
            top[c] = r - d
        P_before = {c: host.pond[c] for c in cfg.sump_cells}
        row = host.run_chunk(dt, top, np.zeros((cfg.ny, cfg.nx)))
        for c in cfg.sump_cells:                                   # the coupler's Q_hat estimate, for H5
            dP = (host.pond[c] - P_before[c]) * cfg.area
            captured = host.removed[c] + min(r, drains.get(c, 0.0)) * dt * cfg.area
            q_hat[c] = max((captured + dP) / (dt * cfg.area), 0.0) if host.pond[c] > 1e-12 else 0.0
        series.append(dict(t=host.t, resid=row["resid"], attempt=row["attempt"], dry_out=row["dry_out"],
                           pond_sump=row["pond_sump"], sump_storage=sump_storage(cfg, host)))
        print(f"    chunk {k:3d} t={host.t:.4f} attempt={row['attempt']} resid={row['resid']:+.2e} pond_sump={row['pond_sump']}", flush=True)
    led = host.ledger()
    f_edge = host.runoff_out / rain_total
    f_ident = (led["net_top_in"] + led["source_in"] - led["dS"] - led["dPond"]) / rain_total
    return host, series, dict(rain_m3=rain_total, runoff_m3=host.runoff_out, f_edge=f_edge, f_ident=f_ident,
                              books=abs(f_edge - f_ident), resid_over_rain=led["resid"] / rain_total, chunks=led["chunks"],
                              retried=led["retried"], dry_out=led["dry_out"], wall_s=led["wall_s"],
                              pond_sump_m3=float(sum(host.pond[c] for c in cfg.sump_cells) * cfg.area))


def sump_storage(cfg, host):
    if host.satur is None or not cfg.sump_cells:
        return 0.0
    por = ph.SOILS[cfg.soil]["theta_s"]
    tk = cfg.thick_k()
    return float(sum((por * host.satur[:, j, i] * tk).sum() * cfg.area for (j, i) in cfg.sump_cells))


def gate_H1(out, h0):
    cfg = ph.HostConfig(soil="loam")
    host, series, res = drive(cfg, fresh(os.path.join(out, "H1")), chunks(N_STORM_1_48, N_REC_1_48))
    if h0 is None:                                                     # review finding 6: no pass without the overhead comparison
        raise SystemExit("H1 needs H0's summary (H0.json) for the overhead criterion; run H0 first")
    res.update(d_edge_vs_H0_pp=100 * (res["f_edge"] - h0["f_edge"]), d_ident_vs_H0_pp=100 * (res["f_ident"] - h0["f_ident"]),
               overhead_vs_H0=res["wall_s"] / h0["wall_s"], retried_frac=res["retried"] / res["chunks"])
    res["pass_"] = bool(abs(res["d_edge_vs_H0_pp"]) <= 0.5 and abs(res["d_ident_vs_H0_pp"]) <= 0.5 and res["books"] <= 0.01
                        and res["overhead_vs_H0"] <= 3.0 and res["retried_frac"] <= 0.05)
    host.save(os.path.join(out, "H1.npz"), series=json.dumps(series))
    dump(out, "H1", res)
    return res


def gate_H2(out, h1):
    cfg = ph.HostConfig(soil="loam", sump_cells=SUMP)
    host, series, res = drive(cfg, fresh(os.path.join(out, "H2")), chunks(N_STORM, N_REC_1_48))
    v_edge_h1 = h1["runoff_m3"] if h1 else float("nan")
    ratio = (v_edge_h1 - res["runoff_m3"]) / res["pond_sump_m3"] if res["pond_sump_m3"] > 0 else float("nan")
    res.update(edge_loss_m3=v_edge_h1 - res["runoff_m3"], edge_loss_ratio=ratio)
    res["pass_"] = bool(res["books"] <= 0.01 and 0.7 <= ratio <= 1.1 and res["pond_sump_m3"] >= 0.5)
    host.save(os.path.join(out, "H2.npz"), series=json.dumps(series))
    dump(out, "H2", res)
    return res


def gate_H5(out):
    cfg = ph.HostConfig(soil="loam", sump_cells=SUMP)

    def over_drain(k, dt, host, q_hat):
        if k >= 20:
            return {}
        return {c: 3.0 * (host.pond[c] / dt + q_hat[c]) for c in cfg.sump_cells}
    try:
        host, series, res = drive(cfg, fresh(os.path.join(out, "H5")), chunks(N_STORM, N_REC_1_48)[:30], drain_fn=over_drain)
        res["stalled"] = False
        host.save(os.path.join(out, "H5.npz"), series=json.dumps(series))
    except RuntimeError as e:
        res = dict(stalled=True, error=str(e))
    res["informative_only"] = True
    dump(out, "H5", res)
    return res


# ---- H3: the coupler with the blocked-outlet segment and the spill rule ----------------------------
def gate_H3(out, h1, adaptive=None, tag="H3"):
    """adaptive = the plan §3.4 chunk-rule ratio (H3b, prereg deviation 2) or None (H3: the fixed schedule)."""
    cfg = ph.HostConfig(soil="loam", sump_cells=SUMP)
    wd = fresh(os.path.join(out, tag))
    host = ph.ParFlowHost(cfg, wd, psi_i=-150.0)
    seg = Segment(sid=0, kind="channel", L=3.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
    net = Network([seg]); net.add_outlet(0, Blocked())
    dts = chunks(N_STORM, N_REC_1_48)
    bounds = np.cumsum([0.0] + dts)
    def dt_h_fn(t):
        k = int(np.searchsorted(bounds, t + 1e-9, side="right") - 1)
        return dts[min(k, len(dts) - 1)]
    # as run 2026-09-25: the W3 drain (beta = 1), no switch snapping, no policy; the archived H3/H3b are the record.
    # (the coupler's spill is now taken after the drain -- identical here, the network being full whenever it spilled)
    c = Coupler(host, net, seg_sump_cells={0: list(SUMP)}, seg_kernel_cells={0: list(SUMP)}, z_rim={0: seg.z_bed + seg.D},
                dt_h=dts[0], spill_to=SPILL_TO, d_s=D_S, dt_h_fn=dt_h_fn, adaptive_ratio=adaptive, drain_q_hat_weight=1.0)
    t0 = time.perf_counter()
    res_c = c.run(t_end=float(bounds[-1]), rain=rain_of)
    wall = time.perf_counter() - t0
    L = res_c.ledger
    f_edge = L["runoff_out"] / L["rain"]
    pond_peak = max(max(r["pond_sump"]) for r in host.rows)
    # the registered bound is d_s + 0.3 d_s (prereg §4); the extra chunk of rain the first version added here was
    # not registered (review 2026-09-26, finding 1) -- H3/H3b are scored on the registered bound in the record
    res = dict(rain_m3=L["rain"], runoff_m3=L["runoff_out"], f_edge=f_edge, dS_network_m3=L["dS_network"], V_max_m3=seg.V_max,
               spill_m3=L["spill"], return_m3=L["return"], pending_m3=L["pending"], resid_over_rain=L["resid"] / L["rain"],
               pond_peak_m=pond_peak, d_s=D_S, chunks=len(host.rows), retried=host.ledger()["retried"], dry_out=host.dry_out,
               wall_s=wall, host_resid_over_rain=host.ledger()["resid"] / L["rain"], adaptive_ratio=adaptive,
               chunk_min_d=float(min(r["dt"] for r in host.rows)), pond_excess_max_m=pond_peak - D_S,
               d_edge_vs_H1_pp=100 * (f_edge - (h1["f_edge"] if h1 else G0_LOAM_A3["f_edge"])))
    res["pass_"] = bool(abs(res["resid_over_rain"]) <= 0.01 and abs(res["dS_network_m3"] / seg.V_max - 1) <= 0.01
                        and pond_peak <= D_S + 0.3 * D_S and abs(res["d_edge_vs_H1_pp"]) <= 1.0 and L["return"] == 0.0)
    host.save(os.path.join(out, f"{tag}.npz"), times=res_c.times, pond_sump=res_c.pond_sump, runoff_rate=res_c.runoff_rate,
              coupler_ledger=json.dumps(L))
    dump(out, tag, res)
    return res


# ---- H4: the dry-clay kernel handoff (sub-model -> host), no rain ----------------------------------
def gate_H4(out):
    cfg = ph.HostConfig(soil="clay")
    wd = fresh(os.path.join(out, "H4"))
    host = ph.ParFlowHost(cfg, wd, psi_i=-150.0)
    s = ph.SOILS["clay"]
    soil = VanGenuchten(theta_r=s["theta_r"], theta_s=s["theta_s"], alpha=s["alpha"], n=s["n"], Ks=s["Ks"], h_s=0.0)
    D, w, Lc = 0.5, 0.3, 3.0
    r_eq = (2 * D + w) / (2 * np.pi)
    rho = Kernel.rho(cfg.dx, r_eq)
    cells, wts = Kernel(cfg.nx, cfg.ny, cfg.dx, cfg.dy).cells_for_segment(5.5, 19.5, 7.5, 19.5, rho)
    cells = [tuple(x) for x in cells.tolist()]
    sub = RadialRichards(soil, r_w=r_eq, r_out=rho, n=160, geometry="cylindrical")
    psi0 = float(np.mean(host.psi_kernel(cells)))
    sub.set_initial(psi0)
    A_wall = sub.A_wall * Lc                                       # wall area of the channel [m^2]
    dt = ph.rnd(1 / 48)
    series, E_day = [], [0.0, 0.0]
    t0 = time.perf_counter()
    for k in range(96):
        psi_far = float(np.mean(host.psi_kernel(cells)))
        I0 = sub.I_wall
        sub.advance_to(sub.t + dt, wall=("head", 0.5 * D), far=("dirichlet", psi_far))
        E = (sub.I_wall - I0) * A_wall / dt                        # m^3/d into the host soil
        src = np.zeros((cfg.ny, cfg.nx))
        for (j, i), wgt in zip(cells, wts):
            src[j, i] = E * wgt
        row = host.run_chunk(dt, np.zeros((cfg.ny, cfg.nx)), src)
        E_day[0 if host.t <= 1.0 + 1e-9 else 1] += E * dt
        pmax = float(max(host.press[host.band][:, j, i].max() for (j, i) in cells))
        series.append(dict(t=host.t, psi_far=psi_far, E_m3_per_d=E, I_wall=sub.I_wall, I_far=sub.I_far,
                           closure=sub.ledger_closure, attempt=row["attempt"], resid=row["resid"], p_kernel_max=pmax))
        print(f"    chunk {k:3d} t={host.t:.4f} psi_far={psi_far:9.3f} E={E:.4f} m3/d I_wall={sub.I_wall:.4f} "
              f"far/wall={sub.I_far / max(sub.I_wall, 1e-30):+.3f} attempt={row['attempt']} resid={row['resid']:+.2e} pmax={pmax:+.3f}", flush=True)
    wall = time.perf_counter() - t0
    led = host.ledger()
    psi = np.array([r["psi_far"] for r in series])
    mono = bool(np.all(np.diff(psi) >= -0.01))
    res = dict(exchange_day1_m3=E_day[0], exchange_day2_m3=E_day[1], source_total_m3=led["source_in"], source_booked_m3=led["source_booked"],
               resid_over_source=led["resid"] / max(led["source_in"], 1e-30), psi_kernel_start=float(psi[0]), psi_kernel_end=float(psi[-1]),
               psi_monotone=mono, far_over_wall_end=sub.I_far / max(sub.I_wall, 1e-30), submodel_closure=sub.ledger_closure,
               p_kernel_max=max(r["p_kernel_max"] for r in series), chunks=led["chunks"], retried=led["retried"],
               retried_frac=led["retried"] / led["chunks"], wall_s=wall, n_kernel_cells=len(cells), r_eq=r_eq, rho=rho,
               A_wall_m2=A_wall, first_cell_mm=1000 * (sub.r_c[0] - sub.r_w) * 2)
    res["pass_"] = bool(res["retried_frac"] <= 0.10 and abs(res["resid_over_source"]) <= 0.01 and mono
                        and E_day[1] < E_day[0] and res["p_kernel_max"] <= 0.1)
    host.save(os.path.join(out, "H4.npz"), series=json.dumps(series), sub_psi=sub.psi, sub_r=sub.r_c)
    dump(out, "H4", res)
    return res


# ---- H3c / H5b: the post-review confirmation runs (prereg §8, 2026-09-27) ---------------------------------
DT_STORM, DT_REC = ph.rnd(1 / 144), ph.rnd(1 / 48)                # nominal chunk while raining / dry (quantized)
POLICY = dict(p_trip=-10.0, scales=(1.0, 0.5, 0.0))                # the registered rejection ladder (C3)
RAIN_PULSES = ((0.0, 0.3), (0.5, 0.8))                             # H5b: two 0.3 d pulses of RATE, a 0.2 d dry gap
SWITCH_5B = (0.3, 0.5, 0.8)
T_END_5B = 1.1


def rain_pulses(t):
    return RATE if any(a - 1e-9 <= t < b - 1e-9 for a, b in RAIN_PULSES) else 0.0


def rows_of(out, gate):
    """The archived host rows of a gate (its .npz)."""
    z = np.load(os.path.join(out, f"{gate}.npz"), allow_pickle=True)
    return json.loads(str(z["rows"]))


def cum_runoff(rows):
    """(chunk-end times, cumulative edge runoff) from host rows, starting at (0, 0)."""
    t = np.array([0.0] + [r["t0"] + r["dt"] for r in rows])
    v = np.concatenate([[0.0], np.cumsum([r["overland_out"] for r in rows])])
    return t, v


def _confirmation(out, tag, rain, t_end, switches, outlet, h1_rows, nominal_rain, margin=0.0):
    """The common construction of H3c and H5b: G0 loam + the sump, the 3 m segment under it, the coupler with
    one clock (C1), the schedule snapped to the rain switches and the chunk rule on the extrapolated inflow (C2),
    the pond-only drain with the rejection ladder armed (C3), the corrected ledger (C4)."""
    cfg = ph.HostConfig(soil="loam", sump_cells=SUMP)
    wd = fresh(os.path.join(out, tag))
    host = ph.ParFlowHost(cfg, wd, psi_i=-150.0)
    seg = Segment(sid=0, kind="channel", L=3.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
    net = Network([seg]); net.add_outlet(0, outlet)
    c = Coupler(host, net, seg_sump_cells={0: list(SUMP)}, seg_kernel_cells={0: list(SUMP)}, z_rim={0: seg.z_bed + seg.D},
                dt_h=DT_STORM, spill_to=SPILL_TO, d_s=D_S, dt_h_fn=lambda t: DT_STORM if rain(t) > 0 else DT_REC,
                adaptive_ratio=0.3, switch_times=switches, drain_q_hat_weight=0.0, drain_policy=POLICY,
                chunk_rule_extrapolate=True, chunk_rule_margin=margin)
    t0 = time.perf_counter()
    res_c = c.run(t_end=t_end, rain=rain)
    wall = time.perf_counter() - t0
    L, H = res_c.ledger, host.ledger()
    f_edge = L["runoff_out"] / L["rain"]
    res = dict(rain_m3=L["rain"], rain_err_m3=L["rain"] - nominal_rain, runoff_m3=L["runoff_out"], f_edge=f_edge,
               dS_network_m3=L["dS_network"], V_max_m3=seg.V_max, Q_outlet_m3=L["Q_outlet"], spill_m3=L["spill"],
               return_m3=L["return"], pending_m3=L["pending"], resid_over_rain=L["resid"] / L["rain"],
               host_resid_over_rain=H["resid"] / L["rain"], host_resid_ss_over_rain=H["resid_ss"] / L["rain"],
               ledger_gap_m3=abs(L["resid"] - H["resid"]), t_end_host=host.t, t_end_coupler=float(res_c.times[-1]),
               pond_peak_m=max(max(r["pond_sump"]) for r in host.rows), d_s=D_S, chunks=len(host.rows),
               chunk_min_d=float(min(r["dt"] for r in host.rows)), retried=H["retried"], rejected=L["rejected"],
               trips_accepted=L["trips_accepted"], over_pond_on_trip_m3=L["over_pond_on_trip"], dry_out=host.dry_out,
               p_top_min_sump=H["p_top_min_sump"], network_full_ever=bool(np.asarray(res_c.network_full).any()),
               chunk_resid_max_m3=max(abs(r["resid"]) for r in host.rows), wall_s=wall)
    if h1_rows is not None:
        t1, v1 = cum_runoff(h1_rows)
        tc, vc = cum_runoff(host.rows)
        v_on_1 = np.interp(t1, tc, vc)
        dv = v_on_1 - v1
        rate1 = np.diff(v1) / np.diff(t1)
        ratec = np.diff(v_on_1) / np.diff(t1)
        res.update(dcum_max_abs_m3=float(np.abs(dv).max()), dcum_min_m3=float(dv.min()), dcum_min_t=float(t1[int(np.argmin(dv))]),
                   dcum_final_m3=float(dv[-1]), rate_peak_H1_m3_per_d=float(rate1.max()),
                   rate_peak_on_H1_chunks_m3_per_d=float(ratec.max()), rate_peak_chunk_H1=int(np.argmax(rate1)),
                   rate_peak_chunk_this=int(np.argmax(ratec)), rate_max_abs_diff_m3_per_d=float(np.abs(ratec - rate1).max()))
    host.save(os.path.join(out, f"{tag}.npz"), times=res_c.times, pond_sump=res_c.pond_sump, runoff_rate=res_c.runoff_rate,
              network_inflow=res_c.network_inflow, outlet_rate=res_c.outlet_rate, coupler_ledger=json.dumps(L))
    return res, seg


def gate_H3c(out, h1, tag="H3c", margin=0.0):
    """H3c (prereg §8.2): H3b's construction with C1-C4; the ORIGINAL §4 criteria plus exact forcing, host/coupler
    agreement, the cumulative-runoff comparison against H1, and the policy never firing.
    H3d (prereg §8.4): the same with the chunk-rule margin C2' (margin = 0.05)."""
    h1_rows = rows_of(out, "H1")
    cfg = ph.HostConfig(soil="loam", sump_cells=SUMP)
    nominal = RATE * STORM * cfg.nx * cfg.ny * cfg.area
    res, seg = _confirmation(out, tag, rain_of, STORM + REC, [STORM], Blocked(), h1_rows, nominal, margin=margin)
    res["chunk_rule_margin"] = margin
    f_h1 = h1["f_edge"] if h1 else G0_LOAM_A3["f_edge"]
    res["d_edge_vs_H1_pp"] = 100 * (res["f_edge"] - f_h1)
    crit = dict(ledger=abs(res["resid_over_rain"]) <= 0.01, v_max=abs(res["dS_network_m3"] / seg.V_max - 1) <= 0.01,
                pond=res["pond_peak_m"] <= D_S + 0.3 * D_S, f_edge=abs(res["d_edge_vs_H1_pp"]) <= 1.0,
                ret=res["return_m3"] == 0.0, rain=abs(res["rain_err_m3"]) <= 1e-6, dcum=res["dcum_max_abs_m3"] <= 0.5,
                gap=res["ledger_gap_m3"] <= 1e-9 * res["rain_m3"] and abs(res["t_end_host"] - res["t_end_coupler"]) <= 1e-12,
                policy=res["trips_accepted"] == 0 and res["over_pond_on_trip_m3"] == 0.0)
    res["criteria"] = crit
    res["pass_"] = bool(all(crit.values()))
    dump(out, tag, res)
    return res


def gate_H5b(out):
    """H5b (prereg §8): the registered production drain (pond-only, rejection ladder armed) through two rain
    pulses and two rain-offs, with a free-outfall segment that keeps accepting water."""
    cfg = ph.HostConfig(soil="loam", sump_cells=SUMP)
    nominal = RATE * sum(b - a for a, b in RAIN_PULSES) * cfg.nx * cfg.ny * cfg.area
    res, seg = _confirmation(out, "H5b", rain_pulses, T_END_5B, list(SWITCH_5B), FreeOutfall(z_out=0.0, L_end=1.0), None, nominal)
    crit = dict(no_accepted_trip=res["trips_accepted"] == 0 and res["p_top_min_sump"] > -10.0,
                over_pond=res["over_pond_on_trip_m3"] == 0.0, ledger=abs(res["resid_over_rain"]) <= 0.01,
                rain=abs(res["rain_err_m3"]) <= 1e-6,
                gap=res["ledger_gap_m3"] <= 1e-9 * res["rain_m3"] and abs(res["t_end_host"] - res["t_end_coupler"]) <= 1e-12)
    res["criteria"] = crit
    res["pass_"] = bool(all(crit.values()))
    dump(out, "H5b", res)
    return res


def load(out, gate):
    p = os.path.join(out, f"{gate}.json")
    return json.load(open(p)) if os.path.exists(p) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gates", default="H0,H1,H2,H3,H4,H5")
    ap.add_argument("--out", default=os.path.expanduser("~/parflow-runs/w4a"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for g in a.gates.split(","):
        g = g.strip()
        print(f"=== {g} start {time.strftime('%H:%M:%S')} ===", flush=True)
        if g == "H0":
            gate_H0(a.out)
        elif g == "H1":
            gate_H1(a.out, load(a.out, "H0"))
        elif g == "H2":
            gate_H2(a.out, load(a.out, "H1"))
        elif g == "H3":
            gate_H3(a.out, load(a.out, "H1"))
        elif g == "H3b":
            gate_H3(a.out, load(a.out, "H1"), adaptive=0.3, tag="H3b")
        elif g == "H4":
            gate_H4(a.out)
        elif g == "H5":
            gate_H5(a.out)
        elif g == "H3c":
            gate_H3c(a.out, load(a.out, "H1"))
        elif g == "H3d":
            gate_H3c(a.out, load(a.out, "H1"), tag="H3d", margin=0.05)
        elif g == "H5b":
            gate_H5b(a.out)
        print(f"=== {g} done {time.strftime('%H:%M:%S')} ===", flush=True)


if __name__ == "__main__":
    main()
