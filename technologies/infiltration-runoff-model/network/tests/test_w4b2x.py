"""W4b-2x (prereg docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md, §9 governs): the cells and their construction (U1), the deck,
input and post-run gates (U2), the identity controls and the meter adapter (U3), the effects (U4), the reading (U5), the order, the power
gate, the binding to B and the provenance (U6), X's launch deadline and the process-group kill (U7), the reported quantities, the
completeness predicates and EX's wiring (U8), the clause-level scoring (U9).

The expected seeds, caps, step divisors and corner mapping are given here from the registration (§0, §2, §9-2), not computed by the code
under test. Synthetic inputs, fake children, synthetic stage records; no ParFlow. Written before the code (§9-11).

U10-U15 (the integration of Codex's landed review, 2026-11-05) were written before their code: the deadline read just before each launch
(U10), a failed gate driven through X's loop (U11), both floats at every reading boundary (U12), P1 unread without a pass flag (U13), the
carry audit (U14), and the raw early histories, rates, contrasts and deck differences of the review stage (U15)."""
import json
import os
import shutil
import sys
import textwrap
from pathlib import Path

import numpy as np
import pytest

import test_w4b2i as I
import test_w4b2k as K
from test_w4b_extensions import _ladder                                  # noqa: E402

quiet = lambda *a, **k: None
TOLK = "Solver.Nonlinear.ResidualTol"
NAME = "c0073r2a0"
START, SOURCE = "c0072r2a0.out.press.00001.pfb", "src0073r2.pfb"
FIXED_T = ("fbx.pfb", "fby.pfb", "fbz.pfb", "manning.pfb", "slope_x.pfb", "slope_y.pfb")
STEP_KEYS = ("TimeStep.InitialStep", "TimeStep.MaxStep")
REPLAY_KEYS = ("TimingInfo.DumpInterval", "Solver.PrintVelocities", "Solver.PrintQxOverland", "Solver.PrintQyOverland")
ARCH = {16: ("0.000205", "0.000254"), 32: ("1.7e-05", "0.000127")}          # F2: the twins' booked chunk-73 InitialStep, MaxStep
EXPECT = {("C32", 16): (0.0001025, 0.000127), ("C32", 32): (1.7e-05, 0.000127),     # (seed, cap) by (cap, I): §0's table, §9-2
          ("C64", 16): (5.125e-05, 6.35e-05), ("C64", 32): (8.5e-06, 6.35e-05)}
SD = {("C32", 16): 2, ("C32", 32): 1, ("C64", 16): 4, ("C64", 32): 2}          # §2: sd brings the seed twin's MaxStep to the cap
CORNERS = {("C32", "S32F32I32"): ("W32", 1), ("C32", "S16F16I16"): ("W16", 2),  # F6: the native corners are W4b-2m replays
           ("C64", "S32F32I32"): ("W32", 2), ("C64", "S16F16I16"): ("W16", 4)}
LABELS = [f"S{s}F{f}I{i}" for s in (16, 32) for f in (16, 32) for i in (16, 32)]
X_ = lambda v: 1.0 if v == 32 else -1.0


def _m():
    _ladder()
    import w4b2x
    return w4b2x


def _deck(lvl, **o):
    db = {"Geom.domain.ICPressure.FileName": START, "Solver.EvapTrans.FileName": SOURCE, "TimingInfo.DumpInterval": "0.004066",
          "Solver.PrintVelocities": "False", "Solver.PrintQxOverland": "False", "Solver.PrintQyOverland": "False", TOLK: "1e-09",
          "TimeStep.InitialStep": ARCH[lvl][0], "TimeStep.MaxStep": ARCH[lvl][1], "TimeStep.MinStep": "1e-06", "TimeStep.GrowthFactor": "1.3",
          "TimingInfo.StartTime": "0.0", "TimingInfo.StopTime": "0.004066"}
    for n_, f in enumerate(FIXED_T):
        db[f"Fixed{n_}.FileName"] = f
    db.update(o)
    return db


def _twins(root):
    """Two twin run directories: the start and source files (and their .dist) differ between them, the six fixed inputs do not; each also
    holds a file the deck does not name."""
    import w4b2q as q
    src = {}
    for lvl in (16, 32):
        d = Path(root) / f"H{lvl}p"
        d.mkdir(parents=True)
        q.write_db(str(d / f"{NAME}.pfidb"), _deck(lvl))
        for f in (START, SOURCE):
            (d / f).write_bytes(f"{f}-{lvl}|".encode() * 8)
            (d / (f + ".dist")).write_bytes(f"dist-{f}-{lvl}".encode())
        for f in FIXED_T:
            (d / f).write_bytes(f"{f}-fixed|".encode() * 8)
            (d / (f + ".dist")).write_bytes(b"dist-fixed")
        (d / "c0073r2a0.out.press.00001.pfb").write_bytes(b"an output, not an input")
        src[lvl] = str(d)
    return src


def _cell(m, cap, lab):
    return next(c for c in m.cells() if c["cap"] == cap and c["label"] == lab)


# ---- U1. the cells and their construction ---------------------------------------------------------------------------------------------
def test_U1_sixteen_cells_with_the_registered_seeds_caps_and_files_staged_from_their_twins(tmp_path):
    m = _m()
    import pf_logs
    import w4b2q as q
    C = m.cells()
    assert len(C) == 16 and len({(c["cap"], c["label"]) for c in C}) == 16 and len({(c["cap"], c["S"], c["F"], c["I"]) for c in C}) == 16
    assert [c["cap"] for c in C] == ["C32"] * 8 + ["C64"] * 8                         # §9-8: C32 before C64
    assert sorted(c["label"] for c in C if c["cap"] == "C32") == sorted(LABELS)
    for c in C:
        assert c["label"] == f"S{c['S']}F{c['F']}I{c['I']}"
        assert (c["seed"], c["max_step"]) == EXPECT[(c["cap"], c["I"])] and c["sd"] == SD[(c["cap"], c["I"])]
    assert m.CORNERS == CORNERS and m.GATED == ("C32", "S32F32I32") and m.CHUNK == 73 and m.NROW == 19
    assert m.CAPS == dict(C32=0.000127, C64=6.35e-05) and m.STOP_D == 0.004066 and m.X_DEADLINE_S == 600.0
    src = _twins(tmp_path / "src")
    want = sorted([f"{NAME}.pfidb"] + [x for f in (START, SOURCE) + FIXED_T for x in (f, f + ".dist")])
    for c in C:
        d = tmp_path / "x" / c["cap"] / c["label"]
        m.stage_cell(c, src, NAME, str(d))
        db = pf_logs.read_pfidb(str(d / f"{NAME}.pfidb"))
        seed, cap = EXPECT[(c["cap"], c["I"])]
        assert float(db["TimeStep.InitialStep"]) == seed and float(db["TimeStep.MaxStep"]) == cap
        assert db == q.replay_db(_deck(c["I"]), 1.0, float(SD[(c["cap"], c["I"])]))[0]               # §9-4: replay_db(D_I, 1, sd)[0]
        keep = lambda x: {kk: v for kk, v in x.items() if kk not in STEP_KEYS + REPLAY_KEYS}
        assert keep(db) == keep(_deck(c["I"])) and db[TOLK] == "1e-09"                              # nothing else changes
        assert sorted(os.listdir(d)) == want                                                       # the manifest: nothing else staged
        for f, lvl in ((START, c["S"]), (SOURCE, c["F"])):
            for suf in ("", ".dist"):
                assert (d / (f + suf)).read_bytes() == (Path(src[lvl]) / (f + suf)).read_bytes(), (c["label"], f + suf)
        for f in FIXED_T:
            assert (d / f).read_bytes() == (Path(src[16]) / f).read_bytes() == (Path(src[32]) / f).read_bytes()
        assert m.deck_gate(db, _deck(c["I"]), c)["pass_"]
    with pytest.raises(FileExistsError):                                                         # fresh directories
        m.stage_cell(C[0], src, NAME, str(tmp_path / "x" / "C32" / C[0]["label"]))


def _crec(c, pond=0.4, **o):
    """A complete cell record in X's schema (§9-8's predicates 2-8 all hold)."""
    x = dict(cap=c["cap"], label=c["label"], S=c["S"], F=c["F"], I=c["I"], sd=c["sd"], seed=c["seed"], max_step=c["max_step"], name=NAME,
             deck_gate=dict(pass_=True), input_gate=dict(pass_=True), launched=True, launch=dict(before_deadline=True), rc=0, capped=False,
             run_complete=True, meter_error=None, norms=dict(state="pass"), tables_equal=False,
             post=dict(start_equal=True, shapes_ok=True, rows_ok=True, source_ok=True, clock_ok=True, dumps_ok=True),
             pond_L=pond, pond_rows_end_L=[pond / 19.0] * 19, storage_rows_end_L=[1.0] * 19)
    x.update(o)
    return x


def test_U1_the_factor_tuples_missing_duplicate_mislabelled_and_extra_cells(tmp_path):
    m = _m()
    C32 = [c for c in m.cells() if c["cap"] == "C32"]
    recs = [_crec(c) for c in C32]
    ok = m.cap_check(recs, "C32")
    assert ok["why"] == [] and sorted(ok["by_label"]) == sorted(LABELS)
    assert m.cap_check(recs[1:], "C32")["why"]                                                    # missing
    dup = m.cap_check(recs + [dict(recs[0])], "C32")
    assert dup["why"] and recs[0]["label"] not in dup["by_label"]                                 # duplicate: neither copy is read
    bad = [dict(r_) for r_ in recs]
    bad[0]["I"] = 32                                                                             # label S16F16I16 with I = 32
    assert m.cap_check(bad, "C32")["why"]
    bad = [dict(r_) for r_ in recs]
    bad[1]["seed"] = 0.0001                                                                      # the wrong seed for its tuple
    assert m.cap_check(bad, "C32")["why"]
    assert m.cap_check(recs + [dict(recs[0], label="S16F16I64", I=64)], "C32")["why"]              # extra
    assert m.cap_check(recs + [dict(recs[0], cap="C128")], "C32")["why"] == []                     # another cap's records are not this cap's


# ---- U2. the deck, input and post-run gates ----------------------------------------------------------------------------------------
def test_U2_the_deck_gate_passes_the_registered_deck_and_fails_every_other(tmp_path):
    m = _m()
    import w4b2q as q
    c = _cell(m, "C32", "S16F16I16")
    D = _deck(16)
    good = q.replay_db(D, 1.0, 2.0)[0]
    assert m.deck_gate(good, D, c)["pass_"]
    for bad in (dict(good, **{"TimeStep.InitialStep": "0.0001"}),                                 # a wrong seed
                dict(good, **{"TimeStep.MaxStep": "0.0001"}),                                     # a wrong cap
                dict(good, **{"Solver.Extra": "1"}),                                              # an extra key
                dict(good, **{"TimeStep.MinStep": "1e-07"}),                                      # a changed key
                dict(good, **{TOLK: "1e-10"}),                                                    # a changed tolerance
                q.replay_db(D, 1.0, 4.0)[0]):                                                     # the other cap's deck
        assert not m.deck_gate(bad, D, c)["pass_"]
    assert not m.deck_gate(q.replay_db(_deck(32), 1.0, 1.0)[0], _deck(32), c)["pass_"]            # the other twin's deck for an I16 cell
    D2 = _deck(16, **{"Extra.FileName": "extra.pfb"})
    assert not m.deck_gate(q.replay_db(D2, 1.0, 2.0)[0], D2, c)["pass_"]                           # an unexpected file name in the deck
    D3 = _deck(16, **{"TimeStep.InitialStep": "0.0002"})
    assert not m.deck_gate(q.replay_db(D3, 1.0, 2.0)[0], D3, c)["pass_"]                           # an archive whose seed is not F2's


def test_U2_the_input_gate_checks_the_manifest_and_every_hash_against_independent_references(tmp_path):
    m = _m()
    src = _twins(tmp_path / "src")
    refs = m.references(src, m.input_names(_deck(16)))
    assert set(refs) == {16, 32} and set(refs[16]) == {x for f in (START, SOURCE) + FIXED_T for x in (f, f + ".dist")}
    c = _cell(m, "C32", "S32F16I32")

    def staged(tag):
        d = tmp_path / tag
        m.stage_cell(c, src, NAME, str(d))
        return d
    assert m.input_gate(c, str(staged("ok"), ), NAME, refs)["pass_"]
    cases = dict(dist=lambda d: (d / (SOURCE + ".dist")).write_bytes(b"another dist"),                           # a wrong .dist
                 start=lambda d: shutil.copy2(Path(src[16]) / START, d / START),                                 # the start from F's twin
                 source=lambda d: shutil.copy2(Path(src[32]) / SOURCE, d / SOURCE),                              # the source from S's twin
                 fixed=lambda d: (d / "fbx.pfb").write_bytes(b"changed"),                                        # a fixed input differs
                 extra=lambda d: (d / "extra.pfb").write_bytes(b"x"),                                            # a file not in the manifest
                 missing=lambda d: os.remove(d / "fbz.pfb.dist"))                                                # a .dist missing
    for tag, f in cases.items():
        d = staged(tag)
        f(d)
        assert not m.input_gate(c, str(d), NAME, refs)["pass_"], tag
    # a crossed-only S/F swap: the native corner cannot show it, the crossed cell does
    for lab, ok in (("S32F32I32", True), ("S32F16I32", False)):
        cc = _cell(m, "C32", lab)
        d = tmp_path / f"swap_{lab}"
        m.stage_cell(cc, src, NAME, str(d))
        shutil.copy2(Path(src[cc["F"]]) / START, d / START)
        shutil.copy2(Path(src[cc["F"]]) / (START + ".dist"), d / (START + ".dist"))
        shutil.copy2(Path(src[cc["S"]]) / SOURCE, d / SOURCE)
        shutil.copy2(Path(src[cc["S"]]) / (SOURCE + ".dist"), d / (SOURCE + ".dist"))
        assert m.input_gate(cc, str(d), NAME, refs)["pass_"] is ok, lab


def _g_reg():
    """A small domain: 2 layers x 1 x 2 columns; the meter region R has two rows, each one column (both layers), its top cell in layer 1."""
    shape = (2, 1, 2)
    rowmap = np.zeros(shape, int)
    rowmap[:, 0, 1] = 1
    g = dict(shape=shape, por=np.full(shape, 0.4), vol=np.full(shape, 0.003125), ss=np.full(shape, 1e-4), dx=0.25, dy=0.2, dz_nom=0.0625)
    reg = dict(top=1, tops=[(0, 0), (0, 1)], rowmap=rowmap, masks=[rowmap == 0, rowmap == 1], nrow=2)
    return g, reg


def _write_cell(d, n, press, stop="0.004066", source=None, skip=()):
    from pids_network.sidecar.pfb import write_pfb
    import w4b2q as q
    d.mkdir(parents=True, exist_ok=True)
    q.write_db(str(d / f"{NAME}.pfidb"), _deck(32, **{"TimingInfo.StopTime": stop}))
    for s_ in range(n + 1):
        for kind in ("press", "satur"):
            if (kind, s_) in skip:
                continue
            arr = press[s_] if kind == "press" else np.full_like(press[s_], 0.5)
            write_pfb(str(d / f"{NAME}.out.{kind}.{s_:05d}.pfb"), arr, 0.25, 0.2, 0.0625)
    if source is not None:
        write_pfb(str(d / SOURCE), source, 0.25, 0.2, 0.0625)


def test_U2_the_post_run_gate_start_array_shapes_rows_source_reconciliation_clock_and_dumps(tmp_path):
    m = _m()
    g, reg = _g_reg()
    p0 = np.array([[[-1.0, -2.0]], [[0.004, 0.002]]])
    frames = [p0, p0 * 0.5, p0 * 0.25]
    d = tmp_path / "c"
    _write_cell(d, 2, frames)
    fields = dict(seq_ok=True, dt_vs_evaptranssum=2.220446049250313e-16, end=dict(R_pond=np.array([1e-4, 2e-4]), R_storage=np.array([1.0, 2.0])))
    mm = dict(n=2, t=[0.002, 0.004066], end_press=frames[2], end_satur=np.full((2, 1, 2), 0.5))
    ok = m.post_gate(str(d), NAME, fields, mm, p0, g, reg)
    assert all(ok[x] for x in ("start_equal", "shapes_ok", "rows_ok", "source_ok", "clock_ok", "dumps_ok")), ok
    p1 = p0.copy()
    p1[0, 0, 0] = np.nextafter(p1[0, 0, 0], 0.0)
    assert m.post_gate(str(d), NAME, fields, mm, p1, g, reg)["start_equal"] is False                          # press.00000 is the S array exactly
    assert m.post_gate(str(d), NAME, fields, dict(mm, end_press=np.zeros((2, 2, 2))), p0, g, reg)["shapes_ok"] is False
    assert m.post_gate(str(d), NAME, fields, dict(mm, end_press=frames[2] * np.nan), p0, g, reg)["shapes_ok"] is False
    assert m.post_gate(str(d), NAME, dict(fields, end=dict(R_pond=np.zeros(3), R_storage=np.ones(2))), mm, p0, g, reg)["rows_ok"] is False
    assert m.post_gate(str(d), NAME, dict(fields, end=dict(R_pond=np.array([np.inf, 0.0]), R_storage=np.ones(2))), mm, p0, g, reg)["rows_ok"] is False
    assert m.SRC_REL == 1e-12
    assert m.post_gate(str(d), NAME, dict(fields, dt_vs_evaptranssum=1e-12), mm, p0, g, reg)["source_ok"] is True          # inclusive
    assert m.post_gate(str(d), NAME, dict(fields, dt_vs_evaptranssum=2e-12), mm, p0, g, reg)["source_ok"] is False
    assert m.post_gate(str(d), NAME, dict(fields, seq_ok=False), mm, p0, g, reg)["clock_ok"] is False
    assert m.post_gate(str(d), NAME, fields, dict(mm, t=[0.002, 0.004]), p0, g, reg)["clock_ok"] is False                   # short of the stop
    for skip in (("press", 0), ("press", 1), ("satur", 2)):                                                        # start, intermediate, end
        e = tmp_path / f"skip_{skip[0]}{skip[1]}"
        _write_cell(e, 2, frames, skip=(skip,))
        assert m.dumps(str(e), NAME, 2)["ok"] is False
        assert m.post_gate(str(e), NAME, fields, mm, p0, g, reg)["dumps_ok"] is False
    assert m.dumps(str(d), NAME, 2)["ok"] is True and m.dumps(str(d), NAME, 3)["ok"] is False


# ---- U3. the identity controls and the meter adapter ----------------------------------------------------------------------------------
def _wdir(root, n, end, ones, log_rows, deck=None, inputs=None):
    """A W4b-2m-like replay directory: the deck, the inputs, the step table and per-step dumps; dump 1 differs from dump n."""
    from pids_network.sidecar.pfb import write_pfb
    import w4b2q as q
    root.mkdir(parents=True)
    q.write_db(str(root / f"{NAME}.pfidb"), deck or _deck(32))
    for f, b in (inputs or {f: f.encode() for f in (START, SOURCE) + FIXED_T}).items():
        (root / f).write_bytes(b)
        (root / (f + ".dist")).write_bytes(b"dist")
    lines = ["Sequence # Time dt", "-" * 20, "0 0.000000e+00 0.000000e+00"] + [f"{s_ + 1} {t_} {dt}" for s_, (t_, dt) in enumerate(log_rows)] + [""]
    (root / f"{NAME}.out.log").write_text("\n".join(lines) + "\n")
    for s_ in range(n + 1):
        write_pfb(str(root / f"{NAME}.out.press.{s_:05d}.pfb"), end if s_ == n else ones * s_, 0.25, 0.2, 0.0625)
    return root


def test_U3_identity_uses_the_final_dump_and_each_check_fails_alone(tmp_path):
    m = _m()
    rows = [("1.000000e-04", "1.000000e-04"), ("2.000000e-04", "1.000000e-04"), ("3.000000e-04", "1.000000e-04")]
    end, ones = np.full((2, 1, 2), 7.0), np.ones((2, 1, 2))
    ref = m.ref_facts(str(_wdir(tmp_path / "ref", 3, end, ones, rows)), NAME)
    assert ref["n"] == 3 and np.array_equal(ref["end_press"], end) and not np.array_equal(ref["end_press"], ones)   # dump 3, not 00001
    cf = m.ref_facts(str(_wdir(tmp_path / "cell", 3, end, ones, rows)), NAME)
    good = m.identity(cf, ref, 0.4369, 0.4369 + 5e-10)
    assert good["pass_"] is True and set(good["clauses"]) == {"deck", "inputs", "steps", "end_pressure", "pond"}
    e1 = end.copy()
    e1[1, 0, 1] = np.nextafter(7.0, 8.0)
    cases = dict(deck=m.ref_facts(str(_wdir(tmp_path / "c_deck", 3, end, ones, rows, deck=_deck(32, **{"TimeStep.MinStep": "1e-07"}))), NAME),
                 inputs=m.ref_facts(str(_wdir(tmp_path / "c_in", 3, end, ones, rows, inputs={f: (b"x" if f == SOURCE else f.encode()) for f in (START, SOURCE) + FIXED_T})), NAME),
                 steps=m.ref_facts(str(_wdir(tmp_path / "c_st", 3, end, ones, rows[:2] + [("3.000000e-04", "1.100000e-04")])), NAME),
                 end_pressure=m.ref_facts(str(_wdir(tmp_path / "c_p", 3, e1, ones, rows)), NAME))
    for key, f in cases.items():
        r_ = m.identity(f, ref, 0.4369, 0.4369)
        assert r_["pass_"] is False and r_["clauses"][key] is False and all(v is True for kk, v in r_["clauses"].items() if kk != key), key
    assert m.identity(cf, ref, 0.4369, 0.4369 + 2e-9)["clauses"]["pond"] is False
    assert m.identity(cf, ref, None, 0.4369)["clauses"]["pond"] is None and m.identity(cf, ref, None, 0.4369)["pass_"] is not True
    g_ = m.identity(cf, ref, 0.4369, 0.4369, gated=True, I1=dict(pass_=True, exact=True), I2=dict(pass_=True))
    assert g_["pass_"] is True and g_["clauses"]["M-I1"] is True and g_["clauses"]["M-I2"] is True
    assert m.identity(cf, ref, 0.4369, 0.4369, gated=True, I1=dict(pass_=False, exact=False), I2=dict(pass_=True))["clauses"]["M-I1"] is False
    assert m.identity(cf, ref, 0.4369, 0.4369, gated=True, I1=dict(pass_=True, exact=True), I2=dict(pass_=False))["clauses"]["M-I2"] is False
    assert m.identity(cf, ref, 0.4369, 0.4369, gated=True, I1=None, I2=None)["clauses"]["M-I1"] is None
    # one control failing makes its cap incomplete; the other cap stands
    C = m.cells()
    recs = [_crec(c) for c in C]
    ids = {f"{cap} {lab}": dict(pass_=True) for (cap, lab) in CORNERS}
    assert m.cap_status(recs, "C32", ids)["complete"] is True
    ids["C32 S16F16I16"] = dict(pass_=False)
    st = m.cap_status(recs, "C32", ids)
    assert st["complete"] is False and any("identity" in x for x in st["why"]) and m.cap_status(recs, "C64", ids)["complete"] is True
    ids["C32 S16F16I16"] = dict(pass_=None)
    assert m.cap_status(recs, "C32", ids)["complete"] is False


def test_U3_the_meter_adapter_gates_only_the_native_C32_corner_against_H32p(tmp_path, monkeypatch):
    m = _m()
    import w4b2k as k
    seen = []
    monkeypatch.setattr(k, "_meter_chunk", lambda d, name, g, reg, src_dir, rows, k_, gates, booked: seen.append((d, src_dir, rows, k_, gates, booked)) or ({}, {}))
    src, rows = {16: "/a/H16p", 32: "/a/H32p"}, {16: ["rows16"], 32: ["rows32"]}
    for c in m.cells():
        m.meter_cell(f"/x/{c['cap']}/{c['label']}", NAME, c, src, rows, None, None)
    assert len(seen) == 16 and all(x[3] == 73 and x[5] is False for x in seen)
    gated = [x for x in seen if x[4]]
    assert gated == [("/x/C32/S32F32I32", "/a/H32p", ["rows32"], 73, True, False)]                 # M-I1 / M-I2 against H32''s archive only
    assert ("/x/C32/S16F32I32", "/a/H32p", ["rows32"], 73, False, False) in seen                     # a crossed I32 cell at C32: no s = 1 gates
    assert ("/x/C32/S32F32I16", "/a/H16p", ["rows16"], 73, False, False) in seen                     # tables_equal against the deck's twin
    # the expected inequality of tables_equal does not fail a crossed cell; the ledger rows do not validate changed cells
    c = _cell(m, "C32", "S16F32I32")
    assert m.cell_complete(_crec(c, tables_equal=False))[0] is True
    assert m.cell_complete(_crec(c, I1=None, I2=None))[0] is True


def test_U3_the_source_and_its_removal_are_read_from_the_staged_directory(tmp_path):
    m = _m()
    g, reg = _g_reg()
    p0 = np.array([[[-1.0, -2.0]], [[0.004, 0.002]]])
    et = np.zeros((2, 1, 2))
    et[1, 0, 0], et[1, 0, 1] = -2.0, -4.0
    d = tmp_path / "cell"
    _write_cell(d, 0, [p0], source=et)
    twin = tmp_path / "twin"
    _write_cell(twin, 0, [p0], source=et * 10.0)                                                    # another twin's source: not read
    rm = m.removal_rows(str(d), NAME, g, reg)
    vol = 0.25 * 0.2 * 0.0625
    assert rm == pytest.approx([-2.0 * vol * 0.004066 / 1e-3, -4.0 * vol * 0.004066 / 1e-3], rel=1e-12)


# ---- U4. the effects ---------------------------------------------------------------------------------------------------------------
def _y(mu=0.42, **E):
    """y = mu + (1/2) sum E x for the seven contrasts (+1 for 32, -1 for 16)."""
    E = dict(dict(E_S=0.0, E_F=0.0, E_I=0.0, E_SF=0.0, E_SI=0.0, E_FI=0.0, E_SFI=0.0), **E)
    y = {}
    for s in (16, 32):
        for f in (16, 32):
            for i in (16, 32):
                a, b, c = X_(s), X_(f), X_(i)
                y[(s, f, i)] = mu + 0.5 * (E["E_S"] * a + E["E_F"] * b + E["E_I"] * c + E["E_SF"] * a * b + E["E_SI"] * a * c + E["E_FI"] * b * c
                                          + E["E_SFI"] * a * b * c)
    return y


def test_U4_the_seven_contrasts_G_and_the_conditional_effects():
    m = _m()
    E = dict(E_S=0.004, E_F=-0.001, E_I=0.03, E_SF=0.002, E_SI=-0.003, E_FI=0.0015, E_SFI=0.0005)
    y = _y(**E)
    eff = m.effects(y)
    for kk, v in E.items():
        assert eff[kk] == pytest.approx(v, abs=1e-14), kk
    assert eff["G"] == y[(32, 32, 32)] - y[(16, 16, 16)] and eff["g_ok"] is True
    assert eff["G"] == pytest.approx(E["E_S"] + E["E_F"] + E["E_I"] + E["E_SFI"], abs=1e-14)
    assert set(eff["terms"]) == {"E_S", "E_F", "E_I", "E_SFI"} and eff["shares"]["E_I"] == pytest.approx(eff["E_I"] / eff["G"])
    assert m.effects(_y(**dict(E, E_SF=0.02, E_FI=-0.01)))["G"] == pytest.approx(eff["G"], abs=1e-14)           # two-way terms cancel in G
    ci = eff["conditional"]["E_I"]
    assert len(ci) == 4 and np.mean(list(ci.values())) == pytest.approx(eff["E_I"], abs=1e-14)
    assert ci["S16F16"] == pytest.approx(y[(16, 16, 32)] - y[(16, 16, 16)], abs=1e-15)
    assert m.effects({kk: v for kk, v in y.items() if kk != (16, 16, 16)}) is None                          # all eight or nothing
    assert m.effects({**y, (16, 16, 16): float("nan")}) is None


# ---- U5. the reading ---------------------------------------------------------------------------------------------------------------
def _eff(G, **E):
    e = dict(E_S=0.0, E_F=0.0, E_I=0.0, E_SF=0.0, E_SI=0.0, E_FI=0.0, E_SFI=0.0, G=G, g_ok=True)
    e.update(E)
    return e


def test_U5_the_states_the_boundaries_and_the_sign_rule():
    m = _m()
    g = 0.03
    assert m.reading_of(_eff(g, E_I=0.025, E_S=0.001)) == "seed-led"
    assert m.reading_of(_eff(g, E_S=0.025)) == "start-led" and m.reading_of(_eff(g, E_F=0.025)) == "forcing-led"
    two, one = 2.0 / 3.0 * g, 1.0 / 3.0 * g
    assert m.reading_of(_eff(g, E_I=two)) == "seed-led"                                                     # >= (2/3) g inclusive
    assert m.reading_of(_eff(g, E_I=float(np.nextafter(two, 0.0)))) == "shared"
    assert m.reading_of(_eff(g, E_I=0.025, E_S=one)) == "seed-led"                                          # <= (1/3) g inclusive
    assert m.reading_of(_eff(g, E_I=0.025, E_S=float(np.nextafter(one, 1.0)))) == "shared"
    assert m.reading_of(_eff(g, E_I=0.025, E_SF=one)) == "seed-led"
    assert m.reading_of(_eff(g, E_I=0.025, E_SF=float(np.nextafter(one, 1.0)))) == "interacting"
    assert m.reading_of(_eff(g, E_I=0.025, E_SFI=-float(np.nextafter(one, 1.0)))) == "interacting"
    assert m.reading_of(_eff(g, E_I=-0.025)) == "shared"                                                    # the sign rule
    assert m.reading_of(_eff(-g, E_I=-0.025)) == "seed-led"                                                 # a negative G
    assert m.reading_of(_eff(g, E_S=0.03, E_I=-0.02)) == "shared"                                           # opposing main effects
    assert m.reading_of(_eff(5e-7, E_I=0.02, E_S=-0.02)) == "no diagonal gap"                              # a tiny G with large effects
    assert m.reading_of(_eff(0.0)) == "no diagonal gap"
    assert m.reading_of(_eff(1e-6, E_I=1e-6)) == "seed-led"                                                 # g < 1e-6 L only
    # two-way interactions that cancel in G: 'interacting', not 'seed-led'
    assert m.reading_of(m.effects(_y(E_I=0.03, E_SF=0.02))) == "interacting"
    # a conditional sign reversal under a leading average: still 'seed-led', the reversal reported
    eff = m.effects(_y(E_S=0.008, E_F=0.008, E_I=0.02, E_SI=0.008, E_FI=0.008, E_SFI=-0.008))
    assert m.reading_of(eff) == "seed-led" and eff["sign_reversal"]["E_I"] is True and min(eff["conditional"]["E_I"].values()) < 0
    assert m.cap_reading(False, eff) == "incomplete" and m.cap_reading(True, None) == "incomplete"
    assert m.cap_reading(True, dict(eff, g_ok=False)) == "incomplete" and m.cap_reading(True, eff) == "seed-led"


# ---- U6. the order, the power gate, the binding to B, main and the provenance -------------------------------------------------------
def _fake_inputs(m, monkeypatch, tmp_path):
    monkeypatch.setattr(m, "_sources", lambda: ({16: str(tmp_path / "H16p"), 32: str(tmp_path / "H32p")}, NAME, {16: [], 32: []}, 0.249984))
    monkeypatch.setattr(m, "_geom", lambda: (dict(shape=(2, 1, 2)), dict(nrow=19)))
    monkeypatch.setattr(m, "references", lambda src, names: {16: {}, 32: {}})
    monkeypatch.setattr(m, "_s_arrays", lambda src, name: {16: None, 32: None})
    monkeypatch.setattr(m, "_names", lambda src, name: list((START, SOURCE) + FIXED_T))


def test_U6_X_needs_B_and_its_code_EX_needs_X_battery_refused_without_a_deviation_main_forwards_it(tmp_path, monkeypatch):
    m = _m()
    prov = dict(git_head="abc", run_path_status=[])
    monkeypatch.setattr(m, "provenance", lambda: dict(prov))
    monkeypatch.setattr(m, "power", lambda: dict(source="AC", text="Now drawing from 'AC Power'", at="t"))
    _fake_inputs(m, monkeypatch, tmp_path)
    runs = []
    monkeypatch.setattr(m, "x_run", lambda *a, **kw: runs.append(kw.get("deviation")) or ([], dict(deadline_hit=False, errors=[])))
    out = str(tmp_path / "o")
    os.makedirs(out)
    with pytest.raises(SystemExit, match="B"):
        m.stage_X(out, log=quiet)
    I._jw(out, "W4b2x_B", dict(all_pass=True, provenance=dict(git_head="abd", run_path_status=[])))
    with pytest.raises(SystemExit, match="HEAD"):                                                  # §9-12: X bound to B's code
        m.stage_X(out, log=quiet)
    o2 = str(tmp_path / "o2")
    I._jw(o2, "W4b2x_B", dict(all_pass=True, provenance=dict(git_head="abc", run_path_status=[" M parflow/cases/w4b2x.py"])))
    with pytest.raises(SystemExit, match="HEAD"):
        m.stage_X(o2, log=quiet)
    o3 = str(tmp_path / "o3")
    I._jw(o3, "W4b2x_B", dict(all_pass=False, provenance=prov))
    with pytest.raises(SystemExit, match="B"):
        m.stage_X(o3, log=quiet)
    o4 = str(tmp_path / "o4")
    I._jw(o4, "W4b2x_B", dict(all_pass=True, provenance=prov))
    with pytest.raises(SystemExit, match="X has not run"):
        m.stage_EX(o4, log=quiet)
    monkeypatch.setattr(m, "power", lambda: dict(source="battery", text="Now drawing from 'Battery Power'", at="t"))
    with pytest.raises(SystemExit, match="AC"):
        m.stage_X(o4, log=quiet)
    with pytest.raises(SystemExit, match="AC"):
        m.stage_B(str(tmp_path / "b"), log=quiet)
    assert runs == [] and not os.path.exists(os.path.join(o4, "W4b2x_X.json"))
    m.stage_X(o4, log=quiet, deviation="8-2")
    X = json.load(open(os.path.join(o4, "W4b2x_X.json")))
    assert runs == ["8-2"] and X["power"]["deviation"] == "8-2" and X["provenance"]["git_head"] == "abc" and X["power_end"]
    with pytest.raises(SystemExit, match="exists"):
        m.stage_X(o4, log=quiet, deviation="8-2")
    assert "parflow/cases/w4b2x.py" in m.RUN_PATH and "parflow/cases/w4b2m.py" in m.RUN_PATH and "parflow/cases/w4b2k.py" in m.RUN_PATH
    assert m.TESTS == ("tests/test_w4b2x.py", "tests/test_w4b2m.py", "tests/test_w4b2k.py", "tests/test_w4b2h.py", "tests/test_w4b2j.py")
    seen = []
    for stage, fn in (("B", "stage_B"), ("X", "stage_X")):
        monkeypatch.setattr(m, fn, lambda *a, deviation=None, **kw: seen.append(deviation))
        monkeypatch.setattr(sys, "argv", ["w4b2x.py", "--stage", stage, "--out", str(tmp_path / "x"), "--battery-deviation", f"d-{stage}"])
        m.main()
    assert seen == ["d-B", "d-X"]


def _fakes(m, k, monkeypatch, now, launches, advance=0.0, cap_short=True):
    """X's loop with fake staging, gates, launcher and meter; `now` is a one-element list the fakes advance."""
    monkeypatch.setattr(m, "stage_cell", lambda c, src, name, d: os.makedirs(d) or dict(db={}, staged=[]))
    monkeypatch.setattr(m, "cell_gates", lambda c, src, name, d, refs: (dict(pass_=True), dict(pass_=True)))

    def run(d, name, limit_s):
        launches.append((os.path.basename(d), limit_s))
        cap = bool(cap_short and limit_s < k.CHILD_CAP_S)
        return dict(rc=(-9 if cap else 0), capped=cap, wall_s=1.0, complete=not cap)
    monkeypatch.setattr(k, "run_replay_bounded", run)

    def meter(d, name, c, src, rows, g, reg):
        now[0] += advance
        return (dict(steps=2, seq_ok=True, failures=[0, 0], dt_vs_evaptranssum=0.0, totals={}, resid_ss_meter=0.0, c_R=0.0, tables_equal=False,
                     norms=dict(state="pass"), rows=[["0.002", "0.002"], ["0.004066", "0.002066"]],
                     end=dict(R_pond=np.full(19, 2e-5), R_storage=np.ones(19), pond=4e-4, storage=19.0)),
                dict(n=2, t=[0.002, 0.004066], end_press=None, end_satur=None))
    monkeypatch.setattr(m, "meter_cell", meter)
    monkeypatch.setattr(m, "post_gate", lambda *a, **kw: dict(start_equal=True, shapes_ok=True, rows_ok=True, source_ok=True, clock_ok=True, dumps_ok=True, why=[]))
    monkeypatch.setattr(m, "trajectory", lambda d, name, g, reg, n: dict(pond_L=[0.5, 0.45, 0.38], rows_L=[[0.5 / 19] * 19, [0.45 / 19] * 19, [0.38 / 19] * 19],
                                                                          pond0_rows_L=[0.5 / 19] * 19, storage0_rows_L=[1.0] * 19))
    monkeypatch.setattr(m, "removal_rows", lambda d, name, g, reg: [-0.5 / 19] * 19)
    monkeypatch.setattr(m, "_deck_of", lambda d, name: {"TimeStep.InitialStep": "1.7e-05", "TimeStep.MaxStep": "0.000127"})


def test_U6_power_is_read_before_and_after_every_replay_launch_and_a_battery_launch_needs_the_deviation(tmp_path, monkeypatch):
    m = _m()
    import w4b2k as k
    now, launches, reads = [0.0], [], []
    _fakes(m, k, monkeypatch, now, launches)
    src = {16: "/a", 32: "/b"}
    monkeypatch.setattr(m, "power", lambda: reads.append(1) or dict(source="AC", text="AC Power", at="t"))
    recs, info = m.x_run(str(tmp_path / "o"), m.cells(), src, NAME, {16: [], 32: []}, None, None, {}, {16: None, 32: None}, deadline=600.0,
                         clock=lambda: now[0], log=quiet)
    assert len(launches) == 16 and len(reads) == 32 and all(r_["launch"]["power_before"]["source"] == "AC" and r_["launch"]["power_after"] for r_ in recs)
    seq = iter([dict(source="AC", text="", at="t")] * 4 + [dict(source="battery", text="", at="t")] * 40)
    monkeypatch.setattr(m, "power", lambda: next(seq))
    launches.clear()
    recs, info = m.x_run(str(tmp_path / "o2"), m.cells(), src, NAME, {16: [], 32: []}, None, None, {}, {16: None, 32: None}, deadline=600.0,
                         clock=lambda: now[0], log=quiet)
    assert len(launches) == 2 and info["power_stop"] is True and len(recs) == 16 and recs[2]["launched"] is False and "power" in recs[2]["why"]
    seq = iter([dict(source="battery", text="", at="t")] * 40)
    launches.clear()
    recs, info = m.x_run(str(tmp_path / "o3"), m.cells(), src, NAME, {16: [], 32: []}, None, None, {}, {16: None, 32: None}, deadline=600.0,
                         clock=lambda: now[0], deviation="8-2", log=quiet)
    assert len(launches) == 16 and recs[0]["launch"]["power_before"]["deviation"] == "8-2"


# ---- U7. the launch deadline, the child's environment and the process-group kill ----------------------------------------------------
def test_U7_the_launch_deadline_consumed_by_staging_meters_and_exceptions(tmp_path, monkeypatch):
    m = _m()
    import w4b2k as k
    now, launches = [0.0], []
    _fakes(m, k, monkeypatch, now, launches, advance=590.0)
    args = lambda tag: (str(tmp_path / tag), m.cells(), {16: "/a", 32: "/b"}, NAME, {16: [], 32: []}, None, None, {}, {16: None, 32: None})
    monkeypatch.setattr(m, "power", lambda: dict(source="AC", text="", at="t"))
    recs, info = m.x_run(*args("a"), deadline=600.0, clock=lambda: now[0], log=quiet)
    assert launches == [("S16F16I16", 600.0), ("S16F16I32", 10.0)] and info["deadline_hit"] is True
    assert len(recs) == 16 and recs[1]["why"] == "deadline" and all(r_["launched"] is False and "deadline" in r_["why"] for r_ in recs[2:])
    # a staging exception consumes the same deadline: the next launch has the time that is left
    now[0], launches[:] = 0.0, []
    calls = []

    def stage(c, src, name, d):
        calls.append(c["label"])
        if len(calls) == 1:
            now[0] += 100.0
            raise OSError("staging failed")
        os.makedirs(d)
        return dict(db={}, staged=[])
    monkeypatch.setattr(m, "stage_cell", stage)
    _ = m.x_run(*args("b"), deadline=600.0, clock=lambda: now[0], log=quiet)
    assert launches[0] == ("S16F16I32", 500.0)
    # a meter exception after a successful child is recorded, and the clock is still read after it
    _fakes(m, k, monkeypatch, now, launches)
    now[0], launches[:] = 0.0, []

    def meter_fail(d, name, c, src, rows, g, reg):
        now[0] += 700.0
        raise RuntimeError("required meter missing")
    monkeypatch.setattr(m, "meter_cell", meter_fail)
    recs, info = m.x_run(*args("c"), deadline=600.0, clock=lambda: now[0], log=quiet)
    assert len(launches) == 1 and recs[0]["rc"] == 0 and "RuntimeError" in recs[0]["meter_error"] and info["deadline_hit"] is True
    assert m.cell_complete(recs[0])[0] is False and recs[0]["over_deadline_s"] == 100.0
    # a C64 deadline does not erase valid C32 evidence
    _fakes(m, k, monkeypatch, now, launches, cap_short=False)
    now[0], launches[:] = 0.0, []
    ticks = {"n": 0}

    def meter_c(d, name, c, src, rows, g, reg):
        ticks["n"] += 1
        now[0] = 601.0 if ticks["n"] == 8 else now[0] + 1.0
        return (dict(steps=2, seq_ok=True, failures=[0, 0], dt_vs_evaptranssum=0.0, totals={}, resid_ss_meter=0.0, c_R=0.0, tables_equal=False,
                     norms=dict(state="pass"), rows=[["0.002", "0.002"], ["0.004066", "0.002066"]],
                     end=dict(R_pond=np.full(19, 2e-5), R_storage=np.ones(19), pond=4e-4, storage=19.0)),
                dict(n=2, t=[0.002, 0.004066], end_press=None, end_satur=None))
    monkeypatch.setattr(m, "meter_cell", meter_c)
    recs, info = m.x_run(*args("d"), deadline=600.0, clock=lambda: now[0], log=quiet)
    c32, c64 = recs[:8], recs[8:]
    assert all(m.cell_complete(r_)[0] for r_ in c32[:7]) and len(launches) == 8 and all(r_["launched"] is False for r_ in c64)
    assert m.cell_complete(c32[7])[0] is True                                                        # launched before the deadline, metered after it
    ids = {f"{cap} {lab}": dict(pass_=True) for (cap, lab) in CORNERS}
    assert m.cap_status(c32, "C32", ids)["complete"] is True and m.cap_status(recs, "C64", ids)["complete"] is False


def test_U7_the_childs_environment_and_executable_are_recorded_and_the_kill_reaches_a_grandchild(tmp_path, monkeypatch):
    m = _m()
    import w4b2k as k
    pf = tmp_path / "pf" / "bin"
    pf.mkdir(parents=True)
    (pf / "run").write_text("#!/bin/sh\n")
    (pf / "parflow").write_bytes(b"\x7fELF fake")
    monkeypatch.setenv("PARFLOW_DIR", str(tmp_path / "pf"))
    monkeypatch.setenv("OMP_NUM_THREADS", "8")
    f = m.launcher_facts(NAME)
    import hashlib
    assert f["cmd"][-2:] == [NAME, "1"] and f["env"]["OMP_NUM_THREADS"] == "1"                     # the child's effective environment
    assert f["exe"]["parflow_sha256"] == hashlib.sha256(b"\x7fELF fake").hexdigest() and f["exe"]["parflow"].endswith("bin/parflow")
    monkeypatch.delenv("PARFLOW_DIR")
    assert m.launcher_facts(NAME)["parflow_dir"] == os.path.expanduser("~/parflow/install")           # PARFLOW_DIR defaulted as the launcher does
    # the process-group kill reaches a descendant two levels down (sh -> python -> sleep)
    pidf = tmp_path / "gc.pid"
    script = tmp_path / "child.py"
    script.write_text(textwrap.dedent(f"""
        import subprocess, time
        p = subprocess.Popen(["sleep", "60"])
        open({str(pidf)!r}, "w").write(str(p.pid))
        time.sleep(60)
    """))
    rr = k.run_child(["sh", "-c", f"{sys.executable} {script}"], str(tmp_path), dict(os.environ), 1.5, str(tmp_path / "out.txt"))
    assert rr["capped"] is True and K._gone(int(pidf.read_text()))


# ---- U8. the reported quantities, the completeness predicates and EX's wiring ----------------------------------------------------------
def test_U8_the_drain_down_from_the_per_step_dumps_on_elapsed_times(tmp_path):
    m = _m()
    g, reg = _g_reg()
    frames = [np.array([[[-1.0, -1.0]], [[0.004, 0.002]]]), np.array([[[-1.0, -1.0]], [[0.002, 0.0]]]), np.array([[[-1.0, -1.0]], [[0.001, -0.1]]])]
    d = tmp_path / "c"
    _write_cell(d, 2, frames)
    tr = m.trajectory(str(d), NAME, g, reg, 2)
    a = 0.25 * 0.2 / 1e-3
    assert tr["pond_L"] == pytest.approx([0.006 * a, 0.002 * a, 0.001 * a]) and tr["rows_L"][1] == pytest.approx([0.002 * a, 0.0])
    assert tr["pond0_rows_L"] == pytest.approx([0.004 * a, 0.002 * a]) and len(tr["storage0_rows_L"]) == 2
    assert m.drying(tr["rows_L"]) == [dict(row=1, frame=1)]                                          # a sump cell that dries out
    t, y = [0.0, 0.001, 0.003, 0.004066], [1.0, 0.8, 0.4, 0.2]
    assert m.at_times(t, y, (0.0, 0.0005, 0.004066)) == pytest.approx([1.0, 0.9, 0.2])               # frame 0 and the exact endpoint
    assert m.at_times(t, y, (0.005,)) == [None]                                                      # no bracket: unread, not extrapolated
    assert m.at_times([0.0, 0.002, 0.002, 0.004066], y, (0.001,)) == [None]                          # not strictly increasing
    assert m.at_times([0.001, 0.002, 0.003, 0.004066], y, (0.0015,)) == [None]                       # not elapsed from the replay's zero
    # the contrasts are formed after each cell is interpolated onto the common times (cells with different steps)
    traj = {}
    for s in (16, 32):
        for f in (16, 32):
            for i in (16, 32):
                tt = [0.0, 0.002, 0.004066] if i == 16 else [0.0, 0.001, 0.003, 0.004066]
                traj[(s, f, i)] = (tt, [1.0, 0.6, 0.4] if i == 16 else [1.0, 0.9, 0.6, 0.5])
    dc = m.drain_contrasts(traj, (0.001, 0.004066))
    assert dc["E_I"] == pytest.approx([0.9 - 0.8, 0.5 - 0.4]) and dc["E_S"] == pytest.approx([0.0, 0.0])
    traj[(16, 16, 16)] = ([0.0, 0.002], [1.0, 0.6])                                                  # one cell short of a common time
    assert m.drain_contrasts(traj, (0.001, 0.004066))["E_I"][1] is None


def test_U8_rowwise_contrasts_ratios_across_caps_and_the_first_accepted_step():
    m = _m()
    ya, yb = _y(E_I=0.03, E_S=0.002), _y(0.3, E_I=0.03, E_S=-0.001)
    rows = {kk: [ya[kk], yb[kk]] for kk in ya}
    rc = m.row_contrasts(rows)
    assert rc["E_I"]["rows"] == pytest.approx([0.03, 0.03]) and rc["E_I"]["total"] == pytest.approx(0.06) and rc["E_I"]["opposite"] == []
    assert rc["E_S"]["opposite"] == [1] and rc["E_S"]["rows"][1] < 0 < rc["E_S"]["total"]
    e32 = dict(_eff(0.03, E_I=0.03, E_S=0.002, E_F=0.0, E_SF=-0.001), G=0.03)
    e64 = dict(_eff(0.012, E_I=0.012, E_S=-0.001, E_F=0.0005, E_SF=0.0005), G=0.012)
    r_ = m.ratios(e32, e64)
    assert r_["E_I"]["ratio"] == pytest.approx(0.4) and r_["E_I"]["sign_change"] is False
    assert r_["E_S"]["ratio"] == pytest.approx(-0.5) and r_["E_S"]["sign_change"] is True                  # reported, not an improvement
    assert r_["E_F"]["ratio"] is None and r_["E_F"]["read"] is False                                     # denominator below 1e-9 L
    assert r_["G"]["ratio"] == pytest.approx(0.4)
    assert m.p8_ratio(e32, e64) == pytest.approx(0.4) and m.p8_ratio(dict(e32, E_I=5e-10), e64) is None
    assert m.p8_ratio(e32, dict(e64, E_I=-0.012)) == pytest.approx(0.4)                                  # P8 is a magnitude ratio
    import w4b2m as w
    su = w.startup([("2.210000e-05", "2.210000e-05"), ("5.083000e-05", "2.873000e-05")], {"TimeStep.InitialStep": "1.7e-05", "TimeStep.MaxStep": "0.000127"})
    assert su["seed_d"] == 1.7e-05 and su["first_steps_d"][0] == 2.21e-05                                   # the seed and the first accepted step apart


def test_U8_completeness_fails_closed_on_every_missing_or_invalid_piece_of_evidence():
    m = _m()
    c = _cell(m, "C32", "S16F32I16")
    assert m.cell_complete(_crec(c)) == (True, [])
    bad = dict(rc_without_coverage=dict(rc=0, run_complete=False), capped=dict(capped=True), rc=dict(rc=1), clock=dict(post=dict(_crec(c)["post"], clock_ok=False)),
               dumps=dict(post=dict(_crec(c)["post"], dumps_ok=False)), start=dict(post=dict(_crec(c)["post"], start_equal=False)),
               shapes=dict(post=dict(_crec(c)["post"], shapes_ok=False)), source=dict(post=dict(_crec(c)["post"], source_ok=False)),
               rows_post=dict(post=dict(_crec(c)["post"], rows_ok=False)), no_post=dict(post=None),
               deck=dict(deck_gate=dict(pass_=False)), inputs=dict(input_gate=dict(pass_=False)), meter=dict(meter_error="RuntimeError('x')"),
               no_meter=dict(meter_error="absent"), history=dict(norms=dict(state="incomplete (history)")), clock_norm=dict(norms=dict(state="incomplete (clock)")),
               rebuild=dict(norms=dict(state="fails")), no_norms=dict(norms=None), pond_none=dict(pond_L=None), pond_nan=dict(pond_L=float("nan")),
               pond_inf=dict(pond_L=float("inf")), short_rows=dict(pond_rows_end_L=[0.0] * 18), row_none=dict(storage_rows_end_L=[1.0] * 18 + [None]),
               row_nan=dict(pond_rows_end_L=[0.0] * 18 + [float("nan")]), not_launched=dict(launched=False), after_deadline=dict(launch=dict(before_deadline=False)))
    for tag, o in bad.items():
        r_ = _crec(c, **o)
        if tag == "no_meter":
            r_.pop("meter_error")
        ok, why = m.cell_complete(r_)
        assert ok is False and why, tag
    ok, why = m.cell_complete(_crec(c, failures=[1, 0, 0]))                                                # failed attempts before valid steps are allowed
    assert ok is True


def test_U8_EX_reads_the_archive_into_the_caps_and_one_failed_identity_leaves_the_other_cap(tmp_path, monkeypatch):
    m = _m()
    out, srcm = tmp_path / "o", tmp_path / "w4b2m"
    E32 = dict(E_S=0.001, E_F=0.0002, E_I=0.03, E_SF=0.0005, E_SI=0.001, E_FI=-0.0003, E_SFI=0.0004)
    E64 = dict(E_S=0.0005, E_F=0.0001, E_I=0.011, E_SF=0.0002, E_SI=0.0004, E_FI=-0.0001, E_SFI=0.0002)
    ys = dict(C32=_y(0.42, **E32), C64=_y(0.45, **E64))
    recs = []
    for c in m.cells():
        y = ys[c["cap"]][(c["S"], c["F"], c["I"])]
        recs.append(_crec(c, pond=y, dir=str(out / c["cap"] / c["label"]), traj=dict(t=[0.0, 0.002, 0.004066], pond_L=[0.6, 0.5, y]),
                          pond_rows_start_L=[0.6 / 19] * 19, storage_rows_start_L=[1.0 + (c["S"] == 32) * 1e-6] * 19,
                          removal_rows_L=[-0.6 / 19] * 19, start_pond_plus_removal_L=[0.0] * 19, drying=[], rows=[["0.002", "0.002"], ["0.004066", "0.002066"]],
                          startup=dict(seed_d=c["seed"], max_step_d=c["max_step"], first_steps_d=[0.002]), steps=2, resid_ss_meter=0.0, c_R=0.0,
                          dt_vs_evaptranssum=0.0, I1=dict(pass_=True, exact=True) if (c["cap"], c["label"]) == m.GATED else None,
                          I2=dict(pass_=True) if (c["cap"], c["label"]) == m.GATED else None))
    I._jw(str(out), "W4b2x_X", dict(cells=recs, info=dict(deadline_hit=False)))
    W = dict(sets={lab: dict(name=NAME, recs=[dict(s=s_, pond_L=None) for s_ in (1, 2, 4, 8)]) for lab in ("W32", "W16")})
    for (cap, lab), (wl, s_) in CORNERS.items():
        next(x for x in W["sets"][wl]["recs"] if x["s"] == s_)["pond_L"] = ys[cap][(int(lab[1:3]), int(lab[4:6]), int(lab[7:9]))]
    I._jw(str(srcm), "W4b2m_W", W)
    monkeypatch.setattr(m, "SRC_M", str(srcm))
    end = np.zeros((2, 1, 2))
    facts = lambda d, name: dict(deck={"k": "v"}, inputs={"f": "h"}, rows=[["0.002", "0.002"]], n=1,
                                 end_press=(end + (1e-3 if "C64/S16F16I16" in d.replace(os.sep, "/") else 0.0)))
    monkeypatch.setattr(m, "ref_facts", facts)
    m.stage_EX(str(out), log=quiet)
    EX = json.load(open(out / "W4b2x_EX.json"))
    c32, c64 = EX["caps"]["C32"], EX["caps"]["C64"]
    assert c32["complete"] is True and c32["effects_valid"] is True and c32["state"] == "seed-led"
    assert c32["effects"]["E_I"] == pytest.approx(0.03, abs=1e-12) and c32["effects"]["G"] == pytest.approx(0.0316, abs=1e-12)
    assert c32["drain"]["E_I"][-1] == pytest.approx(0.03, abs=1e-12) and c32["rows"]["E_I"]["total"] == pytest.approx(0.03, abs=1e-12)
    assert EX["identity"]["C32 S32F32I32"]["clauses"]["M-I1"] is True and EX["identity"]["C32 S32F32I32"]["pass_"] is True
    assert c64["complete"] is False and EX["identity"]["C64 S16F16I16"]["clauses"]["end_pressure"] is False and c64["state"] == "incomplete"
    assert EX["across"]["ratios"] is None and set(EX["package"]["lines"]) == {"C32", "C64"}
    assert EX["cells"]["C32 S16F16I16"]["complete"] is True and EX["starts"]["32"]["consistent"] is True
    with pytest.raises(SystemExit, match="exists"):
        m.stage_EX(str(out), log=quiet)
    m.stage_summary(str(out), log=quiet)
    S = json.load(open(out / "W4b2x_gates.json"))
    assert S["predictions"]["P3"]["hit"] is True and S["predictions"]["P2"]["hit"] is False and S["predictions"]["P7"]["hit"] is None


# ---- U9. the clause-level scoring --------------------------------------------------------------------------------------------------
def _EX(e32=None, e64=None, s32="seed-led", s64="seed-led", ok32=True, ok64=True, ids=None):
    e32 = e32 or _eff(0.0373, E_I=0.03, E_S=0.004, E_F=0.001, E_SF=0.002, E_SI=-0.003, E_FI=0.001, E_SFI=0.0023)
    e64 = e64 or _eff(0.0121, E_I=0.012, E_S=0.0001, E_F=0.0, E_SFI=0.0)
    checks = ("deck", "inputs", "steps", "end_pressure", "pond")
    I_ = {f"{cap} {lab}": dict(clauses={x: True for x in checks + (("M-I1", "M-I2") if (cap, lab) == ("C32", "S32F32I32") else ())}) for (cap, lab) in CORNERS}
    for kk, v in (ids or {}).items():
        I_[kk[0]]["clauses"][kk[1]] = v
    return dict(identity=I_, caps=dict(C32=dict(complete=ok32, effects_valid=ok32, state=(s32 if ok32 else "incomplete"), effects=(e32 if ok32 else None)),
                                       C64=dict(complete=ok64, effects_valid=ok64, state=(s64 if ok64 else "incomplete"), effects=(e64 if ok64 else None))))


def test_U9_each_prediction_is_scored_by_its_clauses():
    m = _m()
    B = dict(all_pass=True)
    P = m.score_predictions(B, _EX())
    assert m.ORDER == ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
    assert all(P[x]["hit"] is True for x in m.ORDER), {x: (P[x]["hit"], P[x]["clauses"]) for x in m.ORDER}
    assert len(P["P2"]["clauses"]) == 22 and len(P["P5"]["clauses"]) == 2 and len(P["P6"]["clauses"]) == 4
    assert m.score_predictions(dict(all_pass=False), _EX())["P1"]["hit"] is False
    assert m.score_predictions(B, _EX(ids={("C64 S16F16I16", "pond"): False}))["P2"]["hit"] is False
    assert m.score_predictions(B, _EX(ids={("C64 S16F16I16", "pond"): None}))["P2"]["hit"] is None               # partial evidence
    assert m.score_predictions(B, _EX(ids={("C64 S16F16I16", "pond"): None, ("C32 S32F32I32", "M-I2"): False}))["P2"]["hit"] is False   # a miss stays
    assert m.score_predictions(B, _EX(s32="shared"))["P3"]["hit"] is False
    assert m.score_predictions(B, _EX(ok32=False))["P3"]["hit"] is None
    assert m.score_predictions(B, _EX(e32=_eff(0.05, E_I=0.041)))["P4"]["hit"] is False
    assert m.score_predictions(B, _EX(e32=_eff(0.03, E_I=0.020)))["P4"]["hit"] is True                             # inclusive
    P5 = m.score_predictions(B, _EX(e32=_eff(0.0373, E_I=0.03, E_S=-0.0081, E_F=0.002)))["P5"]
    assert P5["hit"] is False and P5["clauses"]["|E_F| <= 0.002"] is True
    assert m.score_predictions(B, _EX(e32=_eff(0.0373, E_I=0.03, E_SFI=-0.0061)))["P6"]["hit"] is False
    assert m.score_predictions(B, _EX(s64="interacting"))["P7"]["hit"] is False and m.score_predictions(B, _EX(ok64=False))["P7"]["hit"] is None
    assert m.score_predictions(B, _EX(e64=_eff(0.02, E_I=0.019)))["P8"]["hit"] is False                            # 0.633
    assert m.score_predictions(B, _EX(e32=_eff(0.04, E_I=0.03125), e64=_eff(0.006, E_I=-0.00625)))["P8"]["hit"] is True   # |.| / |.| = 0.2 exactly, inclusive
    assert m.score_predictions(B, _EX(ok64=False))["P8"]["hit"] is None
    assert m.score_predictions(B, _EX(e32=_eff(0.0373, E_I=5e-10)))["P8"]["hit"] is None                           # denominator below 1e-9 L
    Pn = m.score_predictions(None, None)
    assert all(Pn[x]["hit"] is None for x in m.ORDER)


# ==== the review integration (Codex's landed review, 2026-11-05: validation/sanity/W4b-2x_critical_review__2026-11-05.md, untracked) ======
def _xargs(m, tmp_path, tag, cells_=None):
    return (str(tmp_path / tag), cells_ if cells_ is not None else m.cells(), {16: "/a", 32: "/b"}, NAME, {16: [], 32: []}, None, None, {},
            {16: None, 32: None})


def test_U10_the_deadline_is_read_again_after_the_power_and_provenance_reads_just_before_the_launch(tmp_path, monkeypatch):
    """Review §9: the time left was computed before the power read, the executable hash and the git call, and not read again."""
    m = _m()
    import w4b2k as k
    now, launches = [599.0], []
    _fakes(m, k, monkeypatch, now, launches)

    def pw():
        now[0] += 2.0
        return dict(source="AC", text="", at="t")
    monkeypatch.setattr(m, "power", pw)
    recs, info = m.x_run(*_xargs(m, tmp_path, "a"), deadline=600.0, clock=lambda: now[0], log=quiet)
    assert launches == [] and info["deadline_hit"] is True and info["n_launched"] == 0                # 601 s: not launched
    assert recs[0]["launched"] is False and "deadline" in recs[0]["why"] and all(r_["launched"] is False for r_ in recs)
    assert m.cell_complete(recs[0])[0] is False
    # the child's allowance and the recorded time left come from the read just before the launch
    now[0], launches[:] = 100.0, []
    n = {"p": 0}

    def pw2():
        n["p"] += 1
        if n["p"] == 1:
            now[0] += 50.0
        return dict(source="AC", text="", at="t")
    monkeypatch.setattr(m, "power", pw2)
    facts = m.launcher_facts
    monkeypatch.setattr(m, "launcher_facts", lambda name: (now.__setitem__(0, now[0] + 25.0), facts(name))[1])
    recs, info = m.x_run(*_xargs(m, tmp_path, "b", m.cells()[:1]), deadline=600.0, clock=lambda: now[0], log=quiet)
    assert launches == [("S16F16I16", 425.0)]
    L = recs[0]["launch"]
    assert L["deadline_left_s"] == 425.0 and L["limit_s"] == 425.0 and L["before_deadline"] is True


def test_U11_a_cell_that_fails_its_deck_or_input_gate_is_not_launched_and_no_power_is_read_for_it(tmp_path, monkeypatch):
    """Review §10 (§9-11 U1: 'no launch after a failed input gate'), driven through x_run."""
    m = _m()
    import w4b2k as k
    now, launches, reads = [0.0], [], []
    _fakes(m, k, monkeypatch, now, launches)
    monkeypatch.setattr(m, "power", lambda: reads.append(1) or dict(source="AC", text="", at="t"))
    bad_in, bad_deck = ("C32", "S16F32I16"), ("C64", "S32F16I32")
    monkeypatch.setattr(m, "cell_gates", lambda c, src, name, d, refs: (
        dict(pass_=(c["cap"], c["label"]) != bad_deck, why=["deck"]), dict(pass_=(c["cap"], c["label"]) != bad_in, why=["hash"])))
    recs, info = m.x_run(*_xargs(m, tmp_path, "o"), deadline=600.0, clock=lambda: now[0], log=quiet)
    by = {(r_["cap"], r_["label"]): r_ for r_ in recs}
    for key in (bad_in, bad_deck):
        assert by[key]["launched"] is False and by[key]["why"] == "incomplete (D)" and "launch" not in by[key]
        assert m.cell_complete(by[key])[0] is False
    assert len(launches) == 14 and len(reads) == 28 and info["n_launched"] == 14
    assert [x for x, _ in launches].count("S16F32I16") == 1 and [x for x, _ in launches].count("S32F16I32") == 1


def test_U12_both_adjacent_floats_at_every_reading_boundary():
    """Review §10 (§9-6: 'one float either side of each boundary'), for each leader, each other term and both signs."""
    m = _m()
    up, dn = (lambda x: float(np.nextafter(x, np.inf))), (lambda x: float(np.nextafter(x, -np.inf)))
    g = 0.03
    two, one = 2.0 / 3.0 * g, 1.0 / 3.0 * g
    led = dict(E_S="start-led", E_F="forcing-led", E_I="seed-led")
    for x, st in led.items():
        assert m.reading_of(_eff(g, **{x: two})) == st and m.reading_of(_eff(g, **{x: up(two)})) == st
        assert m.reading_of(_eff(g, **{x: dn(two)})) == "shared"
        assert m.reading_of(_eff(-g, **{x: -two})) == st and m.reading_of(_eff(-g, **{x: -up(two)})) == st
        assert m.reading_of(_eff(-g, **{x: -dn(two)})) == "shared"
    for y in ("E_S", "E_F", "E_SF", "E_SI", "E_FI", "E_SFI"):
        above = "interacting" if y in ("E_SF", "E_SI", "E_FI", "E_SFI") else "shared"
        for sgn in (1.0, -1.0):
            assert m.reading_of(_eff(g, E_I=0.025, **{y: sgn * one})) == "seed-led", (y, sgn)
            assert m.reading_of(_eff(g, E_I=0.025, **{y: sgn * dn(one)})) == "seed-led", (y, sgn)
            assert m.reading_of(_eff(g, E_I=0.025, **{y: sgn * up(one)})) == above, (y, sgn)
    assert m.reading_of(_eff(dn(1e-6), E_I=dn(1e-6))) == "no diagonal gap"                               # g < 1e-6 L
    assert m.reading_of(_eff(1e-6, E_I=1e-6)) == "seed-led" and m.reading_of(_eff(up(1e-6), E_I=up(1e-6))) == "seed-led"


def test_U13_P1_is_unread_when_B_gives_no_readable_pass_flag():
    """Review §10: a B record without all_pass scored P1 as a miss; under §9-9 that evidence is unread."""
    m = _m()
    assert m.score_predictions({}, None)["P1"]["hit"] is None
    assert m.score_predictions(dict(all_pass=None), None)["P1"]["hit"] is None
    assert m.score_predictions(dict(all_pass="yes"), None)["P1"]["hit"] is None
    assert m.score_predictions(dict(all_pass=False), None)["P1"]["hit"] is False
    assert m.score_predictions(dict(all_pass=True), None)["P1"]["hit"] is True
    assert m.score_predictions(None, None)["P1"]["hit"] is None


def test_U14_the_carry_audit_the_seed_rule_and_one_chunk_step_table():
    """Review §7: the host's carried seed (W4b-2i M41': the previous booked chunk's last accepted step, clamped to the chunk and to the cap,
    divided by the rung's step divisor, x 0.8 per dump retry, rounded to the base unit 1e-6 d, never below it); the first chunk's dt / 5.
    The expected values are worked here by hand, not computed by the code under test."""
    m = _m()
    cs = m.carry_seed
    assert cs(None, 0.004066, 0.000127, 0, 0) == pytest.approx(0.000127, abs=1e-15)                  # dt / 5 = 0.0008132, then the cap
    assert cs(None, 0.003472, 0.001, 0, 0) == pytest.approx(0.000694, abs=1e-15)                     # dt / 5 = 0.0006944 -> 0.000694
    assert cs(1.74e-05, 0.004066, 0.000127, 0, 0) == pytest.approx(1.7e-05, abs=1e-15)               # F7, §9-1: rounded to the base unit
    assert cs(2.050766e-04, 0.004066, 0.000254, 0, 0) == pytest.approx(0.000205, abs=1e-15)
    assert cs(2.050766e-04, 0.004066, 0.000127, 0, 0) == pytest.approx(0.000127, abs=1e-15)          # the clamp at the cap
    assert cs(2.050766e-04, 0.004066, 0.000254, 1, 0) == pytest.approx(5.1e-05, abs=1e-15)           # rung 1: / 4 = 5.127e-05 -> 5.1e-05
    assert cs(2.050766e-04, 0.004066, 0.000254, 1, 1) == pytest.approx(4.1e-05, abs=1e-15)           # one dump retry: x 0.8 = 4.08e-05
    assert cs(2e-07, 0.004066, 0.000254, 0, 0) == pytest.approx(1e-06, abs=1e-15)                    # never below the base unit
    assert m.retry_of("c0076r3a0d1") == (0, 1) and m.retry_of("c0073r2a0") == (0, 0) and m.retry_of("c0010a1d2") == (1, 2)
    db = {"TimeStep.InitialStep": "0.0002", "TimeStep.MaxStep": "0.0003", "TimeStep.GrowthFactor": "1.3"}
    steps = [(0.00026, 0.00026), (0.00056, 0.0003), (0.00086, 0.0003), (0.001, 0.00014)]
    a = m.chunk_audit(steps, db, 0.001)
    assert a["n"] == 4 and a["first_d"] == 0.00026 and a["last_d"] == 0.00014 and a["last_full_d"] == 0.0003
    assert a["seed_eq_cap"] is False and a["first_eq_cap"] is False and a["shortened"] is True and a["ends_at_stop"] is True
    assert a["first_capped"] == dict(step=2, begin_d=0.00026, end_d=0.00056)
    db2 = {"TimeStep.InitialStep": "0.00025", "TimeStep.MaxStep": "0.00025", "TimeStep.GrowthFactor": "1.3"}
    b = m.chunk_audit([(0.00025, 0.00025), (0.0005, 0.00025), (0.00075, 0.00025), (0.001, 0.00025)], db2, 0.001)
    assert b["seed_eq_cap"] is True and b["first_eq_cap"] is True and b["shortened"] is False and b["first_capped"]["step"] == 1
    c = m.chunk_audit([(0.0009, 0.0009)], {"TimeStep.InitialStep": "0.0009", "TimeStep.MaxStep": "0.001", "TimeStep.GrowthFactor": "1.3"}, 0.001)
    assert c["ends_at_stop"] is False and c["last_full_d"] is None and c["first_capped"] is None


def test_U14_the_carry_audit_reads_each_booked_chunk_and_reconciles_its_seed(tmp_path):
    """A synthetic twin: three booked chunks (the third a dump retry) and their decks and logs; the audit reconciles each written seed
    with the carry rule from the previous booked chunk's log, and counts the seeds and first steps at the cap and the shortened ends."""
    m = _m()
    import w4b2q as q
    d = tmp_path / "H32p"
    d.mkdir()
    chunks = [("c0000a0", 0.001, "0.0002", "0.0003", [(0.00026, 0.00026), (0.00056, 0.0003), (0.00086, 0.0003), (0.001, 0.00014)]),
              ("c0001a0", 0.001, "0.00014", "0.0003", [(0.000182, 0.000182), (0.0004186, 0.0002366), (0.0007186, 0.0003), (0.001, 0.0002814)]),
              ("c0002a0d1", 0.002, "0.000225", "0.0006", [(0.0002925, 0.0002925), (0.0008925, 0.0006), (0.0014925, 0.0006), (0.002, 0.0005075)])]
    rows = []
    for nm, dt, seed, cap, st in chunks:
        q.write_db(str(d / f"{nm}.pfidb"), {"TimeStep.InitialStep": seed, "TimeStep.MaxStep": cap, "TimeStep.GrowthFactor": "1.3",
                                            "TimingInfo.StopTime": str(dt)})
        lines = ["Sequence #       Time         \\Delta t         Dumpfile #   Recompute?",
                 "----------   ------------   ------------ -     ----------   ----------",
                 "  000000     0.000000e+00   0.000000e+00 i       000000          n"]
        lines += [f"  {x + 1:06d}     {t:.6e}   {s:.6e} p                       y" for x, (t, s) in enumerate(st)]
        (d / f"{nm}.out.log").write_text("\n".join(lines) + "\n\nTotal Run Time\n")
        rows.append(dict(name=nm, dt=dt, attempt=0))
    np.savez(str(d / "coupled.npz"), rows=json.dumps(rows), times=np.array([0.0, 0.001, 0.002, 0.004]))
    au = m.carry_audit(str(d))
    assert [x["name"] for x in au["chunks"]] == ["c0000a0", "c0001a0", "c0002a0d1"]
    # chunk 0: dt / 5 = 0.0002 (below the cap); chunk 1: 0.00014 carried; chunk 2: min(0.0002814, 0.0006) x 0.8 = 0.00022512 -> 0.000225
    assert [x["predicted_seed_d"] for x in au["chunks"]] == pytest.approx([0.0002, 0.00014, 0.000225], abs=1e-15)
    assert all(x["reconciled"] for x in au["chunks"]) and au["summary"]["reconciled"] == 3
    assert au["summary"] == dict(chunks=3, steps=12, seed_eq_cap=0, first_eq_cap=0, shortened=3, reconciled=3, dump_retries=1)
    assert au["chunks"][1]["carried_from"] == "c0000a0" and au["chunks"][1]["carried_d"] == 0.00014


def test_U15_the_raw_early_histories_rates_residual_contrasts_and_deck_differences():
    """Review §4, §5, §2: the accepted-state histories without interpolation, the per-step mean loss rates, the common accepted times,
    the factorial contrasts of any per-cell number, and a deck's added, removed and changed keys."""
    m = _m()
    ta, tb = [0.0, 0.001, 0.002, 0.004066], [0.0, 0.0005, 0.0015, 0.004066]
    assert m.common_times(ta, tb) == [0.0, 0.004066]
    assert m.common_times(ta, [0.0, 0.001 + 5e-13, 0.004066]) == [0.0, 0.001, 0.004066]
    assert m.step_rates([0.0, 0.5, 1.5], [10.0, 9.0, 8.0]) == pytest.approx([2.0, 1.0])
    tr = {(16, 16): ([0.0, 0.1, 0.2], [9.0, 8.0, 7.0]), (16, 32): ([0.0, 0.1, 0.2], [9.0, 8.2, 7.2]),
          (32, 16): ([0.0, 0.1, 0.2], [9.0, 8.4, 7.4]), (32, 32): ([0.0, 0.1, 0.2], [9.0, 8.6, 7.6])}
    lm = m.level_mean(tr)
    assert lm["t"] == [0.0, 0.1, 0.2] and lm["pond_L"] == pytest.approx([9.0, 8.3, 7.3])
    tr[(32, 32)] = ([0.0, 0.1, 0.25], [9.0, 8.6, 7.6])
    assert m.level_mean(tr) is None                                                                    # different grids: not averaged
    assert m.level_mean({(16, 16): ([0.0, 0.1], [1.0, float("nan")])}) is None
    vals = _y(0.0, E_S=2e-8, E_F=-1e-9, E_I=3e-6)
    rc = m.contrasts(vals)
    assert rc["E_S"] == pytest.approx(2e-8) and rc["E_F"] == pytest.approx(-1e-9) and rc["E_I"] == pytest.approx(3e-6)
    assert rc["max_conditional"]["E_S"] == pytest.approx(2e-8) and rc["max_conditional"]["E_F"] == pytest.approx(1e-9)
    assert m.contrasts({**vals, (16, 16, 16): None}) is None
    a = {"TimeStep.InitialStep": "1.7e-05", "TimeStep.MaxStep": "0.000127", "TimingInfo.DumpInterval": "0.004066", "Solver.X": "1"}
    b = {"TimeStep.InitialStep": "1.7e-05", "TimeStep.MaxStep": "0.000127", "TimingInfo.DumpInterval": "-1", "Solver.PrintVelocities": "True"}
    dd = m.deck_diff(a, b)
    assert dd["n_a"] == 4 and dd["n_b"] == 4 and dd["added"] == ["Solver.PrintVelocities"] and dd["removed"] == ["Solver.X"]
    assert dd["changed"] == {"TimingInfo.DumpInterval": ["0.004066", "-1"]} and dd["timestep_equal"] is True
    assert m.deck_diff(a, dict(b, **{"TimeStep.InitialStep": "2e-05"}))["timestep_equal"] is False
