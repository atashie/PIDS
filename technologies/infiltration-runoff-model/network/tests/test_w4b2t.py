"""W4b-2t (prereg docs/plans/2026-10-15-W4b-2t-contact-transition-prereg.md §2.4): M36 the contact rule as a setting
(`Coupler(contact_override=...)`), M37 the probe's rule and `detail`, the threshold's bisection, gate I's comparator and the
readings. Mock hosts and synthetic archives; no ParFlow. Written before the code.

The mock is W4b-2c's: the pad chain, loam, the responding host, WL + M34 'capped' + wet_gain_diag. It is drained from
0.8 V_max with no supply. Every channel starts with no dry band thickness (U = 0; V_thr is 0.798 V_max on the mock) and
crosses to U > 0 within chunk 0 (asserted). GOLDEN is the code before the build on this mock, computed at B before any change
to the coupler (the run's fingerprint, and the four probe records' without `detail`)."""
import json
import os

import numpy as np
import pytest

import test_w4b2w as T
from test_w4b_extensions import _ladder, HydrostaticHost                  # noqa: E402
from test_w4b1d_stability import _chain                                  # noqa: E402

F0 = 0.8                                                                 # the drain-down's start, a fraction of V_max
GOLDEN = dict(run="bb4c6367f146278f", probe=("f7c5379a273b07fb", "75e15bd4ea230ed7", "449447329feb230e", "9de4f522ad390eeb"))
PLAN_GOLDEN = ((0, False), (0, True), (2, True), (2, False))              # (loop iterate, host) of the golden probe records
D1, D2 = 1e-10, 1e-9


def _t():
    _ladder()
    import w4b2t
    return w4b2t


def _mk(prep=None, **kw):
    c, net, cfg, h = _chain("pad", "loam", T.WT, 0.21, host=T._resp(), feedback=dict(host=True), archive_iterates=True,
                            exchange_correction=True, water_limited=True, correction_wall="capped", wet_gain_diag=True, **kw)
    c.dt_h = T.DT
    if prep is not None:
        prep(c, net)
    return c, net


def _wet_dry(c, net):
    """Every dry model wetter than h_ae,f at the wall and drier outwards: a seepage wall releases water, a closed one
    redistributes it (neither test is vacuous)."""
    for s in net.segments:
        md = c.dry[s.sid]
        md.psi[:] = np.linspace(-0.01, -1.0, md.n)
        md.S0 = md.storage


def _band_top(c):
    return float(np.min(c._c - 0.5 * c._t))


def _wet_lo(c, s):
    """The physical wet fraction at the threshold: the fringe top at the band top."""
    return (2 * (s.D - _band_top(c)) + s.w) / (2 * s.D + s.w)


def _same_ct(a, b):
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if isinstance(x, np.ndarray) or isinstance(y, np.ndarray):
            if not (isinstance(x, np.ndarray) and isinstance(y, np.ndarray) and x.tobytes() == y.tobytes()):
                return False
        elif json.dumps(x, default=float) != json.dumps(y, default=float):
            return False
    return True


def _no(rec, *keys):
    r = json.loads(json.dumps(rec))
    for k in keys:
        r.pop(k, None)
    return r


@pytest.fixture(scope="module")
def loop():
    """The registered loop over chunk 0 of the drain-down: once with the default, once with contact_override='registered'."""
    out = {}
    for tag, kw in (("default", {}), ("registered", dict(contact_override="registered"))):
        c, net = _mk(**kw)
        res = c.run(t_end=T.DT, rain=lambda t: 0.0, V0=net.V_max() * F0)
        out[tag] = dict(c=c, net=net, res=res, recs=json.loads(json.dumps(c.fb_iterates)))
    return out


@pytest.fixture(scope="module")
def sweep():
    """M37's probe on the mock (the wet/dry prep), at chunk 0: segment 0 swept across its threshold under each rule, the other
    segments at the chunk start; the setting read back after every evaluation, and three failed evaluations."""
    t = _t()
    c, net = _mk(prep=_wet_dry)
    V0 = net.V_max() * F0
    got = dict(setting=[], fails=[])

    def fn(evaluate, info):
        got["info_keys"] = sorted(info)
        vt = t.v_thr(info["U_of"], 0, net.segments[0].V_max)
        got["vt"] = vt
        x, Psi = np.array(V0, float), info["Psi0"]

        def at(o):
            v = x.copy()
            v[0] = vt["V_thr"] + o
            return v
        pts = {}
        for rule in ("registered", "area"):
            for o in (-D2, -D1, D1, D2):
                pts[f"{rule} {o:+g}"] = evaluate(at(o), Psi, host=False, override=rule)
                got["setting"].append(c.contact_override)
        pts["off +1e-10"] = evaluate(at(D1), Psi, host=False, override="off")
        got["setting"].append(c.contact_override)
        pts["none +1e-10"] = evaluate(at(D1), Psi, host=False)
        for rule in ("registered", "area"):
            pts[f"{rule} U>0"] = evaluate(at(-0.1 * vt["V_thr"]), Psi, host=False, override=rule)
        pts["registered host -1e-10"] = evaluate(at(-D1), Psi, host=True, override="registered")
        pts["area host +1e-10"] = evaluate(at(D1), Psi, host=True, override="area")
        got["setting"].append(c.contact_override)
        for V_bad, ov in ((np.zeros(3), "area"), (at(D1), "bogus")):
            try:
                evaluate(V_bad, Psi, host=False, override=ov)
            except ValueError as err:
                got["fails"].append(("ValueError", str(err), c.contact_override))
        c._fb_iterate = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom"))
        try:
            evaluate(at(D1), Psi, host=True, override="off")
        except RuntimeError as err:
            got["fails"].append(("RuntimeError", str(err), c.contact_override))
        finally:
            del c._fb_iterate
        off0 = np.array(c._off_wet, float).copy()
        got["U"] = [(float(V), info["U_of"](0, V)) for V in (0.3 * net.segments[0].V_max, vt["V_thr"] - D1, vt["V_thr"], 0.9 * net.segments[0].V_max)]
        got["U_pure"] = bool(np.array_equal(off0, c._off_wet))
        return pts

    pts = c.run(t_end=T.DT, rain=lambda t: 0.0, V0=V0, probe=fn)
    got["pts"] = json.loads(json.dumps(pts))
    got.update(c=c, net=net, t=t)
    return got


# ---- 1. M36 'registered' is the code before the build ----------------------------------------------------------------------
def test_M36_registered_contacts_equal_the_default_and_off_is_refused():
    c0, net = _mk()
    c1, _ = _mk(contact_override="registered")
    assert c0.contact_override == c1.contact_override == "registered"
    for f in (0.3, 0.6, 0.79, 0.798, 0.7985, 0.8, 0.85, 0.9, 1.0):
        V = net.V_max() * f
        a, b = c0.contacts(V), c1.contacts(V)
        assert sorted(a) == sorted(b) and all(_same_ct(a[k], b[k]) for k in a), f
        if float(a[0][5].sum()) <= 0.0:
            assert a[0][1] == 1.0                                        # the override, as registered
    for bad in ("off", "bogus", None):
        with pytest.raises(ValueError, match="contact_override"):
            _chain("pad", "loam", T.WT, 0.21, contact_override=bad)


def test_M36_registered_iterates_across_U0_are_bit_identical_to_the_golden(loop):
    for tag in ("default", "registered"):
        L = loop[tag]
        assert T._coupler_fp(L["c"], L["res"]) == GOLDEN["run"], tag
    recs = loop["registered"]["recs"]
    assert recs[0]["u_sum"][0] == 0.0 and recs[0]["wet_frac"][0] == 1.0 and recs[0]["contact_dry"][0] == "noflow"   # not vacuous
    assert all(r["u_sum"][0] > 0.0 and r["contact_dry"][0] == "seepage" for r in recs[1:])
    assert all("detail" not in r for r in recs)                         # M37: loop records unchanged


# ---- 2. M36 'area' on the mock ---------------------------------------------------------------------------------------------
def test_M36_area_at_U0_keeps_the_dry_model_closed_and_the_wet_fraction_physical():
    t = _t()
    cr, net = _mk(prep=_wet_dry)
    ca, _ = _mk(prep=_wet_dry, contact_override="area")
    s = net.segments[0]
    lo = _wet_lo(ca, s)
    for f in (0.8, 0.82, 0.85, 0.88):                                    # U = 0, physical wet < 1 on the mock
        V = net.V_max() * f
        a, r = ca.contacts(V)[0], cr.contacts(V)[0]
        assert float(a[5].sum()) == 0.0 and r[1] == 1.0
        assert abs(a[1] - t.physical_wet(s, V[0], ca.h_ae_f)) <= 1e-15 and lo <= a[1] < 1.0, (f, a[1])
        assert _same_ct((a[0],) + tuple(a[2:]), (r[0],) + tuple(r[2:]))  # only the wet fraction differs
    dt = T.DT
    V = net.V_max() * 0.82
    cts = ca.contacts(V)
    S_d0 = [ca.dry[sg.sid].storage for sg in net.segments]
    psi0 = ca.dry[0].psi.copy()
    E, Ew, Ed, F, states, wets = ca._advance_submodels(dt, V, cts)
    for k, sg in enumerate(net.segments):
        o = ca.part_slices[k].start
        assert Ed[k] == 0.0 and ca._diag["part_F"][o + 1] == 0.0 and ca._diag["part_Q"][o + 1] == 0.0
        assert sg.L * (1.0 - wets[k]) * abs(ca.dry[sg.sid].storage - S_d0[k]) <= 1e-12
        assert wets[k] < 1.0 and Ew[k] != 0.0
    assert np.abs(ca.dry[0].psi - psi0).max() > 1e-3                     # the closed model redistributed


def test_M36_area_at_U_positive_equals_registered_bit_for_bit():
    cr, net = _mk(prep=_wet_dry)
    ca, _ = _mk(prep=_wet_dry, contact_override="area")
    st = {c_: {sg.sid: (c_.subs[sg.sid].state(), c_.dry[sg.sid].state()) for sg in net.segments} for c_ in (cr, ca)}
    for f in (0.3, 0.6, 0.79):
        V = net.V_max() * f
        out = []
        for c_ in (cr, ca):
            for sid, (a, b) in st[c_].items():
                c_.subs[sid].restore(a)
                c_.dry[sid].restore(b)
            cts = c_.contacts(V)
            assert all(float(cts[k][5].sum()) > 0.0 for k in cts)
            res = c_._advance_submodels(T.DT, V, cts)
            out.append((cts, res, {kk: v.copy() for kk, v in c_._diag.items()}, [c_.dry[sg.sid].psi.tobytes() for sg in net.segments]))
        (ca_, ra, da, pa), (cb, rb, db, pb) = out
        assert all(_same_ct(ca_[k], cb[k]) for k in ca_)
        for x, y in zip((ra[0], ra[1], ra[2], ra[3], ra[5]), (rb[0], rb[1], rb[2], rb[3], rb[5])):
            assert x.tobytes() == y.tobytes()
        assert all(da[kk].tobytes() == db[kk].tobytes() for kk in da) and pa == pb


def test_M36_area_Ew_is_continuous_and_the_dry_closure_switches_Ed(sweep):
    """Named test_M36_area_E_is_continuous_across_V_thr_where_registered_jumps until the W4b-2t review (record §8.1): 'area'
    removes the wet-area jump only. Here the dry model is wetter than h_ae,f at its wall, so its seepage wall releases water at
    U > 0, and the closure at U = 0 switches that Ed off: the total E jumps by |Ed(-delta)| (the review's counterexample). The
    native states had Ed = 0 on every dry wall, so their S4 reads continuity at inactive dry walls only."""
    P = sweep["pts"]
    E = lambda key: P[key]["E_proposal"][0]
    Ew = lambda key: P[key]["Ew_proposal"][0]
    Ed = lambda key: P[key]["Ed_proposal"][0]
    var = abs(E("area +1e-09") - E("area +1e-10")) + abs(E("registered -1e-09") - E("registered -1e-10"))
    var_w = abs(Ew("area +1e-09") - Ew("area +1e-10")) + abs(Ew("area -1e-09") - Ew("area -1e-10"))
    jump_area = abs(E("area +1e-10") - E("registered -1e-10"))
    jump_w = abs(Ew("area +1e-10") - Ew("area -1e-10"))
    jump_reg = abs(E("registered +1e-10") - E("registered -1e-10"))
    assert jump_w <= var_w, (jump_w, var_w)                                            # the wet exchange is continuous
    assert P["area -1e-10"]["detail"]["seg"][0]["dry_wall"] == "seepage" and Ed("area -1e-10") < 0.0   # an active dry wall
    assert abs(jump_area - abs(Ed("area -1e-10"))) <= jump_w + var, (jump_area, Ed("area -1e-10"), var)   # the jump is Ed's
    assert jump_area > 1000.0 * var, (jump_area, var)                                  # finite: the total E is not continuous
    assert abs(Ed("area -1e-10") + 3.721382977323e-4) <= 1e-15 and abs(jump_area - 3.7216497093e-4) <= 1e-14   # record §8.1
    assert abs(E("off +1e-10") - E("area -1e-10")) <= jump_w + var                     # 'off' keeps E continuous by releasing
    assert jump_reg > 10.0 * jump_area and jump_reg > 10.0 * var                     # the registered rule's jump (not vacuous)
    for o in ("+1e-10", "+1e-09"):                                                     # the closed dry model at +delta
        d = P[f"area {o}"]["detail"]["seg"][0]
        assert d["dry_wall"] == "noflow" and d["dry_far"] == "noflow" and d["Ed"] == 0.0 and d["F_dry"] == 0.0
        assert d["L"] * (1.0 - d["wet"]) * abs(d["S_d1"] - d["S_d0"]) <= 1e-12 and d["U"] == 0.0
        assert P[f"area {o}"]["Ed"][0] == 0.0 and P[f"area {o}"]["Ed_proposal"][0] == 0.0
    t = sweep["t"]
    for o in ("-1e-10", "-1e-09"):                     # U_0 > 0: segment 0 under 'area' == registered (§7 deviation 2)
        a, r = P[f"area {o}"], P[f"registered {o}"]
        assert t.seg_equal(a, r, 0)["equal"] and a["detail"]["seg"][0] == r["detail"]["seg"][0]
        assert _no(a, "probe", "detail") != _no(r, "probe", "detail")              # the other segments sit at U = 0 (not vacuous)
        assert not t.seg_equal(a, r, 1)["equal"]
    assert t.seg_equal(P["area U>0"], P["registered U>0"], 0)["equal"]
    assert t.seg_equal(P["area host +1e-10"], P["area +1e-10"], 0)["equal"]          # a proposal is the segment's own


# ---- 3. 'off' in the probe only --------------------------------------------------------------------------------------------
def test_off_in_the_probe_reproduces_deviation_6s_release(sweep):
    P = sweep["pts"]
    d = P["off +1e-10"]["detail"]["seg"][0]
    assert P["off +1e-10"]["detail"]["override"] == "off"
    assert d["U"] == 0.0 and d["dry_wall"] == "seepage" and d["dry_far"] == "noflow" and d["F_dry"] == 0.0
    assert d["Ed"] < 0.0 and P["off +1e-10"]["Ed_proposal"][0] < 0.0                  # the dry model's own water into the fill
    assert d["wet"] == P["area +1e-10"]["detail"]["seg"][0]["wet"] < 1.0              # the physical wet fraction, as 'area'
    assert P["off +1e-10"]["contact_dry"][0] == "seepage" and P["area +1e-10"]["contact_dry"][0] == "noflow"
    assert P["registered +1e-10"]["contact_dry"][0] == "noflow" and P["registered +1e-10"]["detail"]["seg"][0]["wet"] == 1.0


# ---- 4. M37 ------------------------------------------------------------------------------------------------------------------
def test_M37_the_setting_is_restored_after_every_evaluation_and_every_failure(sweep):
    assert sweep["setting"] and all(s == "registered" for s in sweep["setting"])
    kinds = [(k, s) for k, _m, s in sweep["fails"]]
    assert kinds == [("ValueError", "registered"), ("ValueError", "registered"), ("RuntimeError", "registered")]
    assert "override" in sweep["fails"][1][1] and sweep["c"].contact_override == "registered"
    assert "U_of" in sweep["info_keys"]


def test_M37_none_is_registered_and_detail_is_on_probe_records(sweep):
    P = sweep["pts"]
    assert _no(P["none +1e-10"], "probe") == dict(_no(P["registered +1e-10"], "probe"))
    assert P["none +1e-10"]["detail"]["override"] == "registered"
    for key, rec in P.items():
        d = rec["detail"]
        assert set(d) == {"override", "seg"} and len(d["seg"]) == 19
        need = {"kind", "head", "wet", "S", "U", "far_wet", "far_dry", "dry_wall", "dry_far", "S_w0", "S_w1", "S_d0", "S_d1", "L",
                "Ew", "Ed", "F_wet", "F_dry"}
        assert all(set(x) == need for x in d["seg"]), key
        assert all(x["Ew"] == rec["Ew_proposal"][k] and x["Ed"] == rec["Ed_proposal"][k] for k, x in enumerate(d["seg"])), key
        assert all(abs(x["F_wet"] + x["F_dry"] - rec["F_proposal"][k]) <= 1e-12 * max(1.0, abs(rec["F_proposal"][k]))
                   for k, x in enumerate(d["seg"])), key


def test_M37_U_of_is_layer_weights_and_pure(sweep):
    c, net = sweep["c"], sweep["net"]
    for V, U in sweep["U"]:
        assert U == float(c.layer_weights(net.segments[0], V)[1].sum())
    assert sweep["U_pure"]


def test_M37_override_none_reproduces_the_pre_build_probe_records(loop):
    recs = loop["registered"]["recs"]
    c, net = _mk()

    def fn(evaluate, info):
        return [evaluate(recs[i]["V_mid_in"], {int(k): v for k, v in recs[i]["Psi_in"].items()}, host=h) for i, h in PLAN_GOLDEN]
    got = json.loads(json.dumps(c.run(t_end=T.DT, rain=lambda t: 0.0, V0=net.V_max() * F0, probe=fn)))
    assert all("detail" in g for g in got)
    assert tuple(T._fp(_no(g, "detail")) for g in got) == GOLDEN["probe"]


# ---- 5. V_thr ----------------------------------------------------------------------------------------------------------------
def test_V_thr_meets_S0_and_the_closed_form_on_the_mock(sweep):
    vt, c, net = sweep["vt"], sweep["c"], sweep["net"]
    s = net.segments[0]
    assert vt["S0"]["pass_"] and vt["S0"]["U_left"] > 0.0 and vt["S0"]["U_right"] == 0.0 and vt["bracket_ok"]
    assert vt["hi"] - vt["lo"] <= 1e-16 and vt["V_thr"] == vt["hi"]
    cf = s.n_f * s.plan_area * (s.D - _band_top(c) + c.h_ae_f)
    assert abs(vt["V_thr"] - cf) <= 1e-15
    assert abs(vt["V_thr"] / s.V_max - 0.798) < 1e-3


def test_V_thr_on_the_FO_geometry_is_the_closed_form():
    t = _t()
    w = _ladder()
    import w4b2
    from pids_network.sidecar import parflow_host as ph
    from pids_network.sidecar.coupler import Coupler
    psi, cfg, S_eff, kw = w4b2.v4_kw("loam", "dry", "rc_fo", "L1")
    net, ss, sk, zr, sp, ff, info, rt = w.chain(cfg, "rc_fo", S_eff, profile=kw["profile"])
    c = Coupler(HydrostaticHost(cfg, 0.9), net, ss, sk, zr, submodel=dict(soil=ph.vg_of(cfg), n=8, r_out=0.5), far_field=ff, entry_gate=True,
                mapping="layers", return_to=rt, footprint_sealed=True)
    U_of = lambda k, V: float(c.layer_weights(net.segments[k], V)[1].sum())
    for j in (0, 8, 18):
        s = net.segments[j]
        assert (s.D, s.w, s.L, s.plan_area) == (0.3125, 0.25, 0.2, 0.05)
        vt = t.v_thr(U_of, j, s.V_max)
        cf = s.n_f * s.plan_area * (s.D - 0.0625 + c.h_ae_f)
        assert vt["S0"]["pass_"] and abs(vt["V_thr"] - cf) <= 1e-15 and abs(vt["V_thr"] - 2.8664079e-3) < 1e-10
        lo = t.physical_wet(s, vt["V_thr"] + 1e-10, c.h_ae_f)
        assert 6.0 / 7.0 <= lo < 6.0 / 7.0 + 1e-6
    bad = t.v_thr(lambda k, V: 0.0, 0, 1.0)
    assert not bad["bracket_ok"] and not bad["S0"]["pass_"]


# ---- 6. gate I's comparator ----------------------------------------------------------------------------------------------------
def _syn_rec(i, n=3):
    f = lambda a: [float(a + 0.1 * x) for x in range(n)]
    return dict(k=62, attempt=0, it=i, t=0.215264, dt=0.003472, retained=False, inflow=f(1), V_mid_in=f(2 + i), V_mid_out=f(3 + i),
                Psi_in={"0": f(-1 - i)}, Psi_out={"0": f(-2 - i)}, resid_raw_m=f(i), resid_scaled=f(5 * i), resid_max=float(5 * i + 2),
                limiting="far:0:0", omega_in=(None if i == 0 else 0.5), omega_out=0.5, E=f(7), Ew=f(8), Ed=f(-1), F=f(0.5), accepted=f(7),
                gap_m3=0.0, E_proposal=f(7), Ew_proposal=f(8), Ed_proposal=f(-1), F_proposal=f(0.5), wet_frac=f(0.5),
                capture_diag_m3={"0": 0.1}, host=dict(run_name=(f"c0062a0" if i == 0 else f"c0062r{i}a0")))


def _syn_gate(tmp_path, n_new=24):
    t = _t()
    arch = [_syn_rec(i) for i in range(8)]
    arch[7]["retained"], arch[7]["omega_out"] = True, None
    new = [_syn_rec(i) for i in range(n_new)]
    da, dn = tmp_path / "arch", tmp_path / "new"
    for d in (da, dn):
        d.mkdir(parents=True, exist_ok=True)
        for r in new if d == dn else arch:
            nm = r["host"]["run_name"]
            (d / f"{nm}.out.pftcl").write_bytes(f"deck {nm}\n".encode())
            (d / f"{nm}.out.press.00001.pfb").write_bytes(bytes(range(64)) + nm.encode())
    start = dict(ck_t=0.215264, t0=0.215264, header=dict(checkpoint="/x/c0063.npz", checkpoint_sha256="ab" * 32),
                 ck_path="/x/c0063.npz", ck_sha256="ab" * 32)
    return t, arch, new, str(da), str(dn), start


def _bump(v):
    if isinstance(v, bool) or v is None:
        return (not v) if isinstance(v, bool) else 0.5
    if isinstance(v, int):
        return v + 1
    if isinstance(v, float):
        return float(np.nextafter(v, np.inf))
    if isinstance(v, str):
        return v + "x"
    if isinstance(v, list):
        return [_bump(v[0])] + v[1:]
    if isinstance(v, dict):
        k0 = sorted(v)[0]
        return dict(v, **{k0: _bump(v[k0])})
    raise TypeError(type(v))


def test_gate_I_passes_on_an_identical_replay_and_excludes_retained_and_the_last_omega(tmp_path):
    t, arch, new, da, dn, start = _syn_gate(tmp_path)
    g = t.gate_I(arch, new, da, dn, start)
    assert g["passes"] and all(c["pass_"] for c in g["clauses"].values())
    assert new[7]["retained"] is False and new[7]["omega_out"] == 0.5 and arch[7]["omega_out"] is None   # compared out
    assert "retained" not in t.GATE_I_FIELDS and "omega_out" not in t.GATE_I_FIELDS and len(t.GATE_I_FIELDS) == 26


def test_gate_I_fails_on_any_one_bit_change(tmp_path):
    t, arch, new, da, dn, start = _syn_gate(tmp_path)
    for f in t.GATE_I_FIELDS:
        for i in (0, 7):
            nn = json.loads(json.dumps(new))
            nn[i][f] = _bump(nn[i][f])
            assert not t.gate_I(arch, nn, da, dn, start)["clauses"]["1_records"]["pass_"], (f, i)
    nn = json.loads(json.dumps(new))
    nn[6]["omega_out"] = float(np.nextafter(0.5, 1.0))
    assert not t.gate_I(arch, nn, da, dn, start)["passes"]
    assert not t.gate_I(arch, new[:7], da, dn, start)["passes"]
    for suffix in (".out.pftcl", ".out.press.00001.pfb"):
        p = os.path.join(dn, "c0062r3a0" + suffix)
        b = bytearray(open(p, "rb").read())
        b[-1] ^= 1
        open(p, "wb").write(bytes(b))
        g = t.gate_I(arch, new, da, dn, start)
        assert not g["passes"] and not g["clauses"]["2_native"]["pass_"], suffix
        b[-1] ^= 1
        open(p, "wb").write(bytes(b))
    assert t.gate_I(arch, new, da, dn, start)["passes"]
    os.remove(os.path.join(dn, "c0062r5a0.out.press.00001.pfb"))
    assert not t.gate_I(arch, new, da, dn, start)["clauses"]["2_native"]["pass_"]
    for key, val in (("t0", 0.2152640001), ("header", dict(checkpoint="/x/c0063.npz", checkpoint_sha256="cd" * 32)),
                     ("header", dict(checkpoint="/y/c0063.npz", checkpoint_sha256="ab" * 32))):
        t2, arch2, new2, da2, dn2, st2 = _syn_gate(tmp_path / key)
        st2[key] = val
        assert not t2.gate_I(arch2, new2, da2, dn2, st2)["clauses"]["3_start"]["pass_"], key


# ---- 7. the readings -------------------------------------------------------------------------------------------------------------
def test_R1_and_the_switch_counts():
    t = _t()
    assert t.r1_reading([3.0] * 8 + [2.0, 0.9] + [0.5] * 14)["reading"] == "converges at it 9"
    assert t.r1_reading([3.0] * 24)["reading"] == "not converged in 24"
    assert t.r1_reading([3.0] * 23)["reading"] == "not readable (short)"
    U, P = "U = 0", "physical"
    ser = [P, U, P, U, U, P, P, U] + [U, P] * 8
    sw = t.switch_counts(ser)
    assert sw["from_it2"] == sum(1 for i in range(2, 23) if ser[i] != ser[i + 1]) and sw["last8"] == 7
    assert t.switch_counts([P] * 16 + [U] * 8)["last8"] == 0 and t.switch_counts([P] * 15 + [U] * 9)["last8"] == 0
    assert t.switch_counts([P] * 17 + [U] * 7)["last8"] == 1
    assert t.switch_counts([P, P, P, "S = 0", P, U])["from_it2"] == 1    # S = 0 <-> physical is not a switch across U = 0


def test_S1_S2_S3_S4_labels():
    t = _t()
    s1 = t.s1_reading(dict(m1=10.0, p1=11.7, m2=10.0000001, p2=11.7000001), wet_m1=0.857)
    assert s1["reading"] == "discontinuous at U = 0" and abs(s1["ratio_minus_1"] - 0.17) < 1e-9 and abs(s1["inv_wet"] - 1 / 0.857) < 1e-12
    assert t.s1_reading(dict(m1=10.0, p1=10.0001, m2=9.99995, p2=10.0002), wet_m1=0.9)["reading"] == "continuous at U = 0"   # J <= 10 K
    assert t.s1_reading(dict(m1=10.0, p1=12.0, m2=9.7, p2=12.0), wet_m1=0.9)["reading"] == "continuous at U = 0"         # J < 10 K, large
    assert t.s1_reading(dict(m1=10.0, p1=10.05, m2=10.0, p2=10.0501), wet_m1=0.9)["reading"] == "not separable"     # J > 10 K, J < 1 %
    # S2: offsets signed, f the fill step
    pts = lambda fs: list(zip((-1e-5, -1e-6, -1e-7, -1e-8, -1e-9, -1e-10, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6, 1e-5), fs))
    assert t.s2_reading(pts([1.0] * 6 + [-1.0] * 6))["labels"] == ["crossing"]
    assert t.s2_reading(pts([-1.0, 1.0] + [1.0] * 4 + [-1.0] * 6))["labels"] == ["crossing", "branch root (left)"]
    assert t.s2_reading(pts([1.0] * 6 + [1.0, 1.0, -1.0, -1.0, -1.0, -1.0]))["labels"] == ["branch root (right)"]
    assert t.s2_reading(pts([-1.0] * 12))["labels"] == ["neither"]
    # S3
    tp = 2e-4
    assert t.s3_reading(dict(m1=0.0, p1=1e-3, m3=1e-6, p3=1e-3 + 1e-6), tp)["reading"] == "far discontinuous"
    assert t.s3_reading(dict(m1=0.0, p1=1e-4, m3=0.0, p3=1e-4), tp)["reading"] == "far continuous"
    assert t.s3_reading(dict(m1=0.0, p1=1e-3, m3=2e-4, p3=1e-3), tp)["reading"] == "not separable"
    # S4
    assert t.s4_reading(J_E=1.0, E_A_p1=10.005, E_m1=10.0, psi_A_p1=0.0, psi_m1=1e-5, tol_p=tp)["reading"] == "area continuous"
    assert t.s4_reading(J_E=1.0, E_A_p1=10.02, E_m1=10.0, psi_A_p1=0.0, psi_m1=1e-5, tol_p=tp)["reading"] == "area not continuous"
    assert t.s4_reading(J_E=1.0, E_A_p1=10.0, E_m1=10.0, psi_A_p1=0.0, psi_m1=3e-5, tol_p=tp)["reading"] == "area not continuous"


def _att(**kw):
    a = dict(I=True, M0=True, S0=True, X0=True, S1="discontinuous at U = 0", S3="far discontinuous", S4="area continuous",
             R1="not converged in 24", R_last8=3, X1="converges at it 4")
    a.update(kw)
    return a


def test_the_combined_and_overall_readings():
    t = _t()
    cr = t.combined_reading
    assert cr(_att()) == "the transition"
    assert cr(_att(R1="converges at it 12")) == "the transition (slow)"
    assert cr(_att(X1="converges at it 15")) == "partly the transition"
    assert cr(_att(R1="converges at it 12", X1="converges at it 8")) == "partly the transition"
    for bad in (dict(X1="not converged in 24"), dict(S1="continuous at U = 0"), dict(S1="not separable"), dict(S3="far continuous"),
                dict(S3="not separable"), dict(S4="area not continuous")):
        assert cr(_att(**bad)) == "not the transition", bad
    assert cr(_att(I=False)) == "not readable (identity)"
    assert cr(_att(M0=False)) == "not readable (probe identity)" and cr(_att(S0=False)) == "not readable (probe identity)"
    assert cr(_att(X0=False)) == "not readable (construction)"
    assert cr(_att(I=False, X0=False)) == "not readable (identity)"
    assert cr(_att(R_last8=1)) == "unlabelled (R stalled without switching)"                      # §7 deviation 1
    assert cr(_att(R_last8=1, X1="converges at it 9")) == "unlabelled (R stalled without switching)"
    assert cr(_att(X1="not readable (run)")) == "not readable (run)" and cr(_att(R1="not readable (run)")) == "not readable (run)"
    assert cr(_att(S1="continuous at U = 0", X1="not readable (run)")) == "not the transition"      # S decides before X's run
    ov = t.overall_reading
    assert ov(["the transition"] * 3 + ["the transition (slow)"] * 2) == "supports a continuity correction"
    assert ov(["the transition"] * 4 + ["not the transition"]) == "cause unresolved"
    assert ov(["the transition", "partly the transition"]) == "partial"
    assert ov(["the transition", "not readable (identity)"]) == "partial"
    assert ov(["not readable (identity)", "not the transition"]) == "cause unresolved"


def test_combined_reading_v2_enforces_the_registered_iteration_ranges():
    """Record §8.5 (the W4b-2t review's finding 5): the registered reader reads an R that converges within the registered budget
    (it <= 7) as 'the transition (slow)', which §3.4 reserves for it 8-23. v2 labels it, and changes no other label."""
    t = _t()
    early = _att(R1="converges at it 3", X1="converges at it 4")
    assert t.combined_reading(early) == "the transition (slow)"                                  # the registered reader's defect
    U = "unlabelled (R converges within the registered budget)"
    v2 = t.combined_reading_v2
    assert v2(early) == U and v2(_att(R1="converges at it 7")) == U and v2(_att(R1="converges at it 0")) == U
    assert v2(_att(R1="converges at it 7", X1="converges at it 12")) == U
    assert v2(_att(R1="converges at it 8")) == "the transition (slow)" and v2(_att(R1="converges at it 23")) == "the transition (slow)"
    assert v2(_att(R1="converges at it 10", X1="converges at it 3")) == "the transition (slow)"   # C64 as landed
    assert v2(_att(R1="converges at it 24")) == "not readable (run)" and v2(_att(X1="converges at it 24")) == "not readable (run)"
    assert v2(_att(X1="converges at it 7")) == "the transition" and v2(_att(X1="converges at it 8")) == "partly the transition"
    assert v2(_att(X1="converges at it 23")) == "partly the transition"
    cases = [dict(), dict(R1="converges at it 12"), dict(X1="converges at it 15"), dict(R1="converges at it 12", X1="converges at it 8"),
             dict(X1="not converged in 24"), dict(S1="continuous at U = 0"), dict(S1="not separable"), dict(S3="far continuous"),
             dict(S3="not separable"), dict(S4="area not continuous"), dict(I=False), dict(M0=False), dict(S0=False), dict(X0=False),
             dict(I=False, X0=False), dict(R_last8=1), dict(R_last8=1, X1="converges at it 9"), dict(X1="not readable (run)"),
             dict(R1="not readable (run)"), dict(S1="continuous at U = 0", X1="not readable (run)"), dict(R1="converges at it 3", I=False),
             dict(R1="converges at it 3", S4="area not continuous")]
    for kw in cases:                                                       # the registered labels, unchanged
        assert v2(_att(**kw)) == t.combined_reading(_att(**kw)), kw
    assert t.overall_reading(["the transition"] * 4 + [U]) == "partial"
    assert t.READER_VERSION == 2


def test_dry_wall_activity_on_iterate_and_probe_records():
    """Record §8.1: how many dry walls the archive's states put in seepage, and how many carried any dry exchange."""
    t = _t()
    rec = lambda ed, edp, cd: dict(Ed=ed, Ed_proposal=edp, contact_dry=cd)
    recs = [rec([0.0, 0.0, 0.0], [0.0, 0.0, 0.0], ["seepage", "noflow", None]),
            rec([0.0, -2e-4, 0.0], [-3e-4, 0.0, 0.0], ["seepage", "seepage", None])]
    a = t.dry_wall_activity(recs)
    assert a == dict(segment_iterates=4, seepage=3, noflow=1, active=2, active_seepage=2, max_abs_Ed=2e-4, max_abs_Ed_proposal=3e-4)
    assert t.dry_wall_activity(recs[:1])["active"] == 0 and t.dry_wall_activity([])["segment_iterates"] == 0
    seg = lambda ed, w: dict(Ed=ed, dry_wall=w)
    probe = dict(info={}, local=dict(a=dict(detail=dict(override="area", seg=[seg(0.0, "seepage"), seg(0.0, "noflow")])),
                                     b=[dict(detail=dict(override="off", seg=[seg(-1e-5, "seepage")]))]),
                 coupled=dict(c=dict(detail=dict(override="registered", seg=[seg(0.0, "noflow")]))))
    p = t.probe_dry_activity(probe)
    assert p == dict(segment_points=4, seepage=2, noflow=2, active=1, active_seepage=1, max_abs_Ed=1e-5,
                     by_override=dict(area=dict(segment_points=2, active=0), off=dict(segment_points=1, active=1),
                                      registered=dict(segment_points=1, active=0)))


def test_the_predictions_are_scored_from_the_readings():
    t = _t()
    tp = 2e-4
    att = {a: dict(I=True, M0=True, S0=True, X0=True, S1="discontinuous at U = 0", ratio_minus_1=0.167, S2_labels=["crossing"],
                   S3="far discontinuous", J_psi=5e-4, S4="area continuous", R1="not converged in 24", X1="converges at it 3",
                   combined="the transition") for a in ("K62", "K68", "C64", "C66", "C71")}
    p = t.score_predictions(att, "supports a continuity correction", tp)
    assert all(p[k]["hit"] for k in p) and sorted(p) == [f"P{i}" for i in range(1, 10)]
    att["C66"].update(ratio_minus_1=0.18, J_psi=3e-4, R1="converges at it 11", combined="the transition (slow)")
    p = t.score_predictions(att, "supports a continuity correction", tp)
    assert not p["P3"]["hit"] and not p["P5"]["hit"] and not p["P7"]["hit"] and not p["P9"]["hit"] and p["P8"]["hit"]


def test_the_loop_under_area_closes_every_U0_dry_model_and_the_ladder_passes_the_setting():
    t = _t()
    c, net = _mk(prep=_wet_dry, contact_override="area")
    c.run(t_end=T.DT, rain=lambda t_: 0.0, V0=net.V_max() * F0)
    recs = json.loads(json.dumps(c.fb_iterates))
    dc = t.dry_closures(recs)
    assert dc["passes"] and dc["checked"] >= 19 and dc["closed_physical_wet"] == dc["checked"]      # it 0: every channel at U = 0
    assert all("detail" not in r for r in recs)
    import inspect
    w = _ladder()
    for f in (w.run_coupled, w.coupler_for):
        assert inspect.signature(f).parameters["contact_override"].default == "registered"
    bad = [dict(r, Ed=[0.5] + r["Ed"][1:]) for r in recs[:1]]
    assert not t.dry_closures(bad)["passes"]
