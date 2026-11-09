"""W4b-2y (prereg docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md; where its §13 and §0-§12 differ, §13 governs): the clock (U1), the
rules and the written seeds (U2), the chains and stage A's gates (U3), the cells and their construction (U4), completeness, the identity
controls and the premise (U5), the derived quantities (U6), the reading (U7), conduct (U8), the clause-level scoring (U9), and two
integration tests on the archive (the ungated chunk-74 meter; A-III's reader).

The expected values come from the ParFlow source reasoning of §13-1 and from Codex's prereg review (2026-11-06, §1-§2), given here; they
are not computed by the code under test or by the registration's scratch models. Synthetic inputs, fake children and synthetic stage
records; no ParFlow run. U1-U9 and the two integration tests were written before the code (§3, §13-11); U10 after it (§12-1 (m)).

U11-U15 (the integration of Codex's landed review, 2026-11-09) were written before their code: the premise needs every clock and every
equivalence read (U11, also on the synthetic archive), the qualifier and nonfinite evidence (U12), a failed gate and a deadline-capped
child through the new loop (U13), the inside neighbour at each reading boundary (U14), and A's start time (U15).

U16-U17 (the integration of Codex's second landed review, 2026-11-09, `W4b-2y_critical_review__2026-11-09.md`; the first is kept as
`W4b-2y_critical_review_first__2026-11-09.md`) were written before their code: a failed identity control makes the prediction clauses
that depend on it unread, from a populated EX record (U16, second review §4.2); X refuses a changed or missing archive input of A's, an A
without input hashes, or a changed driver, with HEAD and the run path's status unchanged (U17, second review §5). U8's fake A now records
one input hash, because X refuses an A without them."""
import json
import os
import sys
import textwrap
from pathlib import Path

import numpy as np
import pytest

import test_w4b2i as I
import test_w4b2k as K
from test_w4b_extensions import _ladder                                  # noqa: E402

quiet = lambda *a, **k: None
EPS = 1.1920928955078125e-06                                             # §13-1 (a): 10 x FLT_EPSILON, exactly
THETA = 0.032
TOLK = "Solver.Nonlinear.ResidualTol"
NAMES = {73: "c0073r2a0", 74: "c0074r3a0"}                                # §13-7: the booked names (both twins)
STARTS = {73: "c0072r2a0.out.press.00001.pfb", 74: "c0073r2a0.out.press.00001.pfb"}
SOURCES = {73: "src0073r2.pfb", 74: "src0074r3.pfb"}
FIXED_T = ("fbx.pfb", "fby.pfb", "fbz.pfb", "manning.pfb", "slope_x.pfb", "slope_y.pfb")
REPLAY_KEYS = ("TimingInfo.DumpInterval", "Solver.PrintVelocities", "Solver.PrintQxOverland", "Solver.PrintQyOverland")
STOPS = {73: "0.004066", 74: "0.020832999999999997"}
ARCH = {("H16p", 73): (205, 254), ("H32p", 73): (17, 127), ("H16p", 74): (2, 1302), ("H32p", 74): (121, 651)}   # F7: the booked (seed, cap)
CURVES = {(73, 32): (1, 2, 4, 8, 16, 17, 32, 64, 108, 127), (73, 64): (1, 2, 4, 8, 16, 32, 54, 64),             # §2.1
          (74, 32): (1, 2, 4, 8, 16, 32, 64, 81, 121, 127, 128, 256, 417, 651), (74, 64): (1, 2, 4, 8, 16, 32, 38, 41, 64, 128, 326)}
CAPS = {73: {16: 254, 32: 127, 64: 64, 128: 32, 256: 16, 512: 8}, 74: {16: 1302, 32: 651, 64: 326, 128: 163, 256: 81, 512: 41}}   # F6
SEEDS = {"R0": {(73, 32): 17, (73, 64): 16, (74, 32): 121, (74, 64): 38},                                      # §13-1's table
         "R1": {(73, 32): 108, (73, 64): 54, (74, 32): 127, (74, 64): 64},
         "R2": {(73, 32): 127, (73, 64): 64, (74, 32): 417, (74, 64): 326},
         "R3": {(73, 32): 16, (73, 64): 8, (74, 32): 81, (74, 64): 41},
         "R4": {(73, 32): 1, (73, 64): 1, (74, 32): 1, (74, 64): 1}}
A2 = {("R0", 32): dict(booked=2723, attempted=2756, retries=1, first_at_cap=9, stall=None),                     # §13-1's table
      ("R0", 64): dict(booked=5251, attempted=5251, retries=0, first_at_cap=37, stall=None),
      ("R0", 128): dict(stall=63),
      ("R1", 32): dict(booked=2641, attempted=2872, retries=7, first_at_cap=73, stall=None),
      ("R1", 64): dict(booked=5196, attempted=5196, retries=0, first_at_cap=77, stall=None),
      ("R1", 128): dict(booked=10310, attempted=10570, retries=2, stall=None),
      ("R2", 32): dict(booked=2639, attempted=2969, retries=10, first_at_cap=75, stall=None),
      ("R2", 64): dict(booked=5193, attempted=5193, retries=0, first_at_cap=80, stall=None),
      ("R2", 128): dict(booked=10305, attempted=10305, retries=0, stall=None),
      ("R3", 32): dict(booked=2960, attempted=2960, retries=0, first_at_cap=0, stall=None),
      ("R3", 64): dict(booked=5519, attempted=5519, retries=0, first_at_cap=0, stall=None),
      ("R3", 128): dict(booked=10700, attempted=11365, retries=5, stall=None),
      ("R4", 32): dict(booked=3718, attempted=3718, retries=0, first_at_cap=0, stall=None),
      ("R4", 64): dict(booked=6109, attempted=6109, retries=0, first_at_cap=0, stall=None),
      ("R4", 128): dict(stall=0)}
DECISION = {(73, 32): (1, 16, 17, 108, 127), (73, 64): (1, 8, 16, 54, 64),                                       # §13-8
            (74, 32): (1, 81, 121, 127, 417, 651), (74, 64): (1, 38, 41, 64, 326)}
CONTROLS = {"I73-32": (73, "H32p", 32, 17), "I74-32": (74, "H32p", 32, 121), "I73-16": (73, "H16p", 16, 205), "I74-16": (74, "H16p", 16, 2)}
COST = {"R0": (2723, 5251), "R1": (2641, 5196), "R2": (2639, 5193), "R3": (2960, 5519), "R4": (3718, 6109)}   # (/32, /64) booked steps
H32P = os.path.expanduser("~/parflow-runs/w4b2k/H32p")
U = 1e-6


def _m():
    _ladder()
    import w4b2y
    return w4b2y


def _ph():
    _ladder()
    from pids_network.sidecar import parflow_host as ph
    return ph


def _pr(x):
    return float("%e" % x)


# ---- U1. the clock (§13-1 (a), (b), (d)) ------------------------------------------------------------------------------------------------
def test_U1_the_first_step_growth_clamp_and_stop_clip():
    m = _m()
    assert m.TIME_EPSILON == EPS and m.GROWTH == 1.3 and m.ACCEPT_TOL_D == 1e-9
    ck = m.clock(1e-5, 1e-4, 1e-3)
    assert ck["dt"][0] == 1e-5 * 1.3                                                        # the first step: min(1.3 s, h)
    assert ck["dt"][1] == ck["dt"][0] * 1.3 and ck["dt"][2] == ck["dt"][1] * 1.3             # growth
    assert max(ck["dt"]) == 1e-4 and ck["dt"][-2] == 1e-4                                   # the clamp to the cap
    assert ck["t"][-1] >= 1e-3 and abs(sum(ck["dt"]) - 1e-3) < 1e-15                          # the stop clip ends on the stop time
    assert m.clock(1e-4, 1e-4, 1e-3)["dt"][0] == 1e-4 and m.clock(2e-4, 1e-4, 1e-3)["dt"][0] == 1e-4   # every seed >= h/1.3: the cap
    ck = m.clock(1e-9, 1e-4, 1e-3, min_step=1e-6)
    assert ck["dt"][0] == 1e-6                                                             # MinStep lifts a grown step


def test_U1_the_strict_dump_boundaries_one_dump_per_chunk_and_the_replay_clock():
    m = _m()
    # cap 0.25, steps of 0.25: at t = 0.25 the dump lies r = 0.25 + x ahead; the test is dt + EPS > r (strict)
    at = m.clock(1.0, 0.25, 0.5 + EPS, dump=0.5 + EPS)                                     # x = EPS: dt + EPS == r -> no dump at step 2
    assert at["dt"] == [0.25, 0.25, EPS] and at["dump_t"] == 0.5 + EPS and at["dump_early"] is False
    x_ = EPS - 2.0 ** -30
    near = m.clock(1.0, 0.25, 0.5 + x_, dump=0.5 + x_)                                     # x < EPS: dt kept, the dump written early
    assert near["dt"] == [0.25, 0.25, x_] and near["dump_t"] == 0.5 and near["dump_early"] is True
    assert near["n_dumps"] == 1 and at["n_dumps"] == 1                                       # the dump index advances: one dump per chunk
    # |dt - print_dt| == EPS with dt > print_dt: dt kept, then the stop clip gives the same step as the shortening
    sh = m.clock(1.0, 0.25, 0.5 - EPS, dump=0.5 - EPS)
    assert sh["dt"] == [0.25, 0.25 - EPS] and sh["dump_t"] == 0.5 - EPS and sh["dump_early"] is False
    assert m.clock(1.0, 0.25, 0.5 + EPS)["dump_t"] is None and m.clock(1.0, 0.25, 0.5 + EPS)["n_dumps"] == 0     # DumpInterval -1: no dump test
    for stop in (0.5 + EPS, 0.5 + x_, 0.5 - EPS, 0.004066):                                 # §13-1 (d): DumpInterval -1, the same clock
        assert m.clock(1.0, 0.25, stop, dump=stop)["dt"] == m.clock(1.0, 0.25, stop)["dt"]


def test_U1_a_terminal_step_below_MinStep_and_the_printed_dump_acceptance():
    m = _m()
    # review §1 (R0 at /128, chunk 62): seed and cap 1.4e-05 d over 0.001736 d -> 125 steps, the dump at 0.0017359999999999956, last 4.3e-18
    ck = m.clock(14 * U, 14 * U, 0.001736, min_step=1e-06, dump=0.001736)                  # the host's floats: n x 1e-06
    assert len(ck["dt"]) == 125 and ck["dump_t"] == 0.0017359999999999956 and "%e" % ck["dump_t"] == "1.736000e-03"
    assert "%e" % ck["dt"][-1] == "4.336809e-18" and ck["dt"][-1] < 1e-06                     # the stop clip, below MinStep and TIME_EPSILON
    assert m.accepted(ck, 0.001736)                                                         # the host reads the printed dump time
    # review §1 (chunk 63 from the base unit, cap 2.7e-05 d): 138 steps, the dump at 3.471625e-03, 3.75e-07 d short: rejected
    ck = m.clock(1 * U, 27 * U, 0.003472, min_step=1e-06, dump=0.003472)
    assert len(ck["dt"]) == 138 and "%e" % ck["dump_t"] == "3.471625e-03" and not m.accepted(ck, 0.003472)
    # F4's pattern (a constructed start at the cap): 32 steps of 0.000651 leave 1e-06 d of 0.020833 d -- the dump at 0.020832, rejected
    T74 = 0.020832999999999997
    ck = m.clock(651 * U, 651 * U, T74, min_step=1e-06, dump=T74)
    assert "%e" % ck["dump_t"] == "2.083200e-02" and not m.accepted(ck, T74) and len(ck["dt"]) == 33 and ck["dump_early"] is True
    # the acceptance on the printed time: within 1e-9 d accepted, beyond it rejected
    mk = lambda tdump, tend=0.004066: dict(t=[tend], dt=[tend], dump_t=tdump, n_dumps=1)
    assert m.accepted(mk(0.0040660004), 0.004066) and not m.accepted(mk(0.004066002), 0.004066)
    assert not m.accepted(mk(0.004065), 0.004066) and not m.accepted(mk(None), 0.004066)
    assert not m.accepted(mk(0.004066, tend=0.004065), 0.004066)                            # the run must reach the chunk's end


def test_U1_a_failed_solve_halves_the_step_and_a_halving_below_its_limit_is_an_error():
    m = _m()
    ck = m.clock(1e-3, 1e-2, 0.01, fails={0})                                              # the first solve fails: 1.3e-3 -> 6.5e-4
    assert ck["dt"][0] == 1e-3 * 1.3 * 0.5 and ck["dt"][1] == ck["dt"][0] * 1.3 and ck["failures"] == 1
    with pytest.raises(m.ClockError, match="too small"):                                   # (t + dt/2) - t <= TIME_EPSILON: ParFlow stops
        m.clock(2e-6 / 1.3, 1e-2, 0.01, min_step=1e-9, fails={0})


# ---- U2. the rules and the written seeds (§1, §13-1 (c), (e)) ---------------------------------------------------------------------------
def test_U2_the_five_carries_and_R1s_formula_on_both_sides_of_its_tolerance():
    m = _m()
    prev = dict(n=10, last=5e-05, last_full=1e-04, cap=1e-04)
    assert m.rule_carry("R0", prev, 0.004, 1e-04) == 5e-05 and m.rule_carry("R0", None, 0.004, 1e-04) == 0.004 / 5.0
    assert m.rule_carry("R2", prev, 0.004, 1.27e-04) == 1.27e-04 and m.rule_carry("R2", None, 0.004, 1.27e-04) == 1.27e-04
    assert m.rule_carry("R3", prev, 0.004, 1.27e-04) == 1.27e-04 / 8.0 and m.rule_carry("R4", prev, 0.004, 1.27e-04) == 1e-06
    assert m.rule_carry("R1", prev, 0.004, 1e-04) == 1e-04                                 # shortened: the step before it
    assert m.rule_carry("R1", None, 0.004, 1e-04) == 0.004 / 5.0
    edge = dict(prev, last=1e-04 * (1 - 1e-06))                                            # at the tolerance: not shortened
    assert m.rule_carry("R1", edge, 0.004, 1e-04) == edge["last"]
    assert m.rule_carry("R1", dict(prev, last=1e-04 * (1 - 2e-06)), 0.004, 1e-04) == 1e-04
    assert m.rule_carry("R1", dict(n=1, last=3e-05, last_full=None, cap=1e-04), 0.004, 1e-04) == 3e-05     # one step: that step
    grow = dict(n=10, last=1.25e-05, last_full=1e-05, cap=1e-04)                           # proposal min(1.3e-05, cap): 1.25e-05 shortened
    assert m.rule_carry("R1", grow, 0.004, 1e-04) == 1e-05
    # §13-1 (e): a last step shortened by a failed solve is read by the formula as shortened (R1 does not prove a stop shortening)
    ck = m.clock(1e-3, 1e-2, 0.0049, fails={2})                                            # the step that would reach the stop fails
    assert ck["failures"] == 1 and len(ck["dt"]) == 4 and abs(ck["dt"][2] - ck["dt"][3]) <= 1e-15   # halved, then the stop remainder
    pv = dict(n=len(ck["dt"]), last=_pr(ck["dt"][-1]), last_full=_pr(ck["dt"][-2]), cap=1e-2)
    c1 = m.rule_carry("R1", pv, 0.004, 1e-2)
    assert c1 == pv["last_full"] and c1 < 1.3 * _pr(ck["dt"][1]) * (1 - 1e-6)                  # R1's step is itself a shortened one
    with pytest.raises(ValueError):
        m.rule_carry("R5", prev, 0.004, 1e-04)


def test_U2_the_written_seed_clamp_order_rounding_rungs_and_retries():
    m = _m()
    assert m.seed_of(5e-05, 0.004, 1.27e-04) == 50 * U
    assert m.seed_of(5e-03, 0.004, 1.27e-04) == 127 * U and m.seed_of(5e-03, 1e-04, 1.27e-04) == 100 * U    # clamp to the chunk, then to the cap
    assert m.seed_of(1e-04, 0.004, 1.27e-04, rung=1) == 25 * U                             # rung 1 divides by 4
    assert m.seed_of(1e-04, 0.004, 1.27e-04, rung=2) == 100 * U == m.seed_of(1e-04, 0.004, 1.27e-04, rung=3)   # rungs 2, 3: tolerance / failures only
    assert [m.seed_of(1e-04, 0.004, 1.27e-04, m=x) for x in range(4)] == [100 * U, 80 * U, 64 * U, 51 * U]   # x 0.8 per retry, rounded
    assert [m.seed_of(3e-06, 0.004, 1.27e-04, m=x) for x in range(4)] == [3 * U, 2 * U, 2 * U, 2 * U]        # retries that round to one seed
    assert {m.seed_of(1e-06, 0.004, 1.27e-04, rung=a, m=x) for a in range(4) for x in range(4)} == {1 * U}    # the base unit cannot be escaped
    assert m.seed_of(4e-18, 0.004, 2.7e-05) == 1 * U                                       # never below the base unit
    # review §2: H32''s chunk 6 -- the printed carry 3.950000e-05 gives 40 base units; the unprinted 3.949999999999917e-05 gives 39
    assert _pr(3.949999999999917e-05) == 3.95e-05
    assert m.seed_of(_pr(3.949999999999917e-05), 0.0347, 0.0347) == 40 * U and m.seed_of(3.949999999999917e-05, 0.0347, 0.0347) == 39 * U
    assert m.seed_of(100 * U, 0.004, 1.27e-04) == 100 * U                                  # the host's float n x 1e-06


# ---- U3. the chains and stage A's gates (§13-1, §13-2) ------------------------------------------------------------------------------------
def test_U3_chunk_62_is_accepted_and_R0s_chunk_63_stalls_while_R2_completes():
    m = _m()
    dts = [0.001736, 0.003472]                                                             # review §1: chunks 62-63 at /128
    r0 = m.chain(dts, 128, "R0")
    c0 = r0["chunks"][0]
    assert c0["seed"] == 14 * U and c0["cap"] == 14 * U and c0["n"] == 125 and c0["m"] == 0 and c0["rung"] == 0 and c0["last"] == _pr(4.336809e-18)
    assert r0["stall"] == 1 and len(r0["chunks"]) == 2 and r0["chunks"][1]["stall"] is True
    att = r0["chunks"][1]["attempts"]
    assert len(att) == 16 and {a["seed"] for a in att} == {1 * U} and not any(a["accepted"] for a in att)
    assert [(a["rung"], a["m"]) for a in att] == [(r_, x) for r_ in range(4) for x in range(4)]
    r2 = m.chain(dts, 128, "R2")
    assert r2["stall"] is None and r2["chunks"][1]["seed"] == 27 * U and r2["chunks"][1]["m"] == 0
    assert m.chain([0.003472], 128, "R4")["stall"] == 0                                    # F9: R4's chunk-0 stall
    s = m.chain_summary(r2)
    assert s["booked"] == sum(c["n"] for c in r2["chunks"]) and s["stall"] is None and s["retries"] == 0
    assert m.chain_summary(r0)["stall"] == 1


def test_U3_the_registered_tables_and_gate_A2_pass_and_fail():
    m = _m()
    assert m.RULE_SEED == SEEDS and m.A2_EXPECT == A2 and m.RULES == ("R0", "R1", "R2", "R3", "R4")
    good = {}
    for (rule, frac), e in A2.items():
        good[(rule, frac)] = dict(e, seeds=({73: SEEDS[rule][(73, frac)], 74: SEEDS[rule][(74, frac)]} if frac in (32, 64) and e["stall"] is None else {}))
    assert m.gate_A2(good)["pass_"] is True
    for key, field, val in ((("R0", 128), "stall", None), (("R1", 128), "retries", 6), (("R2", 32), "booked", 2640),
                            (("R0", 64), "first_at_cap", 3), (("R3", 64), "attempted", 5520)):
        bad = {kk: dict(v) for kk, v in good.items()}
        bad[key][field] = val
        assert m.gate_A2(bad)["pass_"] is False, (key, field)
    bad = {kk: dict(v) for kk, v in good.items()}
    bad[("R2", 32)]["seeds"] = {73: 127, 74: 651}                                          # the rejected attempt is not the written seed
    assert m.gate_A2(bad)["pass_"] is False
    assert m.gate_A2({kk: v for kk, v in good.items() if kk != ("R4", 128)})["pass_"] is False
    adm = m.admissible(good)
    assert adm == dict(R0=False, R1=True, R2=True, R3=True, R4=False)                       # §13-2: the same test for every rule


@pytest.mark.skipif(not os.path.isdir(H32P), reason="the W4b-2k archive is absent")
def test_U3_the_corrected_chains_on_the_archived_schedule_and_the_old_predicate_fails_A2(monkeypatch):
    m = _m()
    dts = m.durations(H32P)
    assert len(dts) == 80 and sorted(set(dts)) == [0.001736, 0.003472, 0.004066, 0.016767, 0.020832999999999997]
    summ = {(rule, frac): m.chain_summary(m.chain(dts, frac, rule)) for rule in m.RULES for frac in (32, 64, 128)}
    assert m.gate_A2(summ)["pass_"] is True, m.gate_A2(summ)["diffs"]
    # the registration's first scratch predicate (a near miss whenever the kept step is short of the end) passes the archived /16 and
    # /32 chains but not A-II: R0 completes at /128
    monkeypatch.setattr(m, "accepted", lambda ck, duration: ck["dump_t"] is not None and not ck["dump_early"])
    s0 = m.chain_summary(m.chain(dts, 128, "R0"))
    assert s0["stall"] is None and s0["retries"] == 6
    assert m.chain_summary(m.chain(dts, 32, "R0"))["retries"] == 1 and m.chain_summary(m.chain(dts, 16, "R0"))["retries"] == 0


def test_U3_gate_A1_compares_every_booked_chunk():
    m = _m()
    dts = [0.001736, 0.003472, 0.004066]
    ch = m.chain(dts, 32, "R0")
    booked = [dict(chunk=c["chunk"], name=f"c{c['chunk']:04d}r2a0", seed=c["seed"], rung=c["rung"], m=c["m"], steps=list(c["steps"]),
                   seed_str=repr(c["seed"]), cap_str=repr(c["cap"]), min_str=repr(1e-06)) for c in ch["chunks"]]
    assert m.gate_A1(ch, booked)["pass_"] is True
    for field, val in (("seed", booked[1]["seed"] + 2e-12), ("m", booked[1]["m"] + 1), ("rung", booked[1]["rung"] + 1), ("seed_str", "1.7e-5"),
                       ("cap_str", "0.00012700000000000002"), ("min_str", "1e-05")):
        b2 = [dict(b) for b in booked]
        b2[1][field] = val
        assert m.gate_A1(ch, b2)["pass_"] is False, field
    b2 = [dict(b) for b in booked]
    b2[2]["steps"] = b2[2]["steps"][:-1]
    assert m.gate_A1(ch, b2)["pass_"] is False                                              # the step count
    b2 = [dict(b) for b in booked]
    b2[2]["steps"] = [b2[2]["steps"][0] * (1 + 2e-6)] + b2[2]["steps"][1:]
    assert m.gate_A1(ch, b2)["pass_"] is False                                              # a step beyond 1e-06 relative
    b2 = [dict(b) for b in booked]
    b2[2]["steps"] = [b2[2]["steps"][0] * (1 + 5e-7)] + b2[2]["steps"][1:]
    assert m.gate_A1(ch, b2)["pass_"] is True
    assert m.gate_A1(ch, booked[:2])["pass_"] is False                                      # a missing chunk


# ---- U4. the cells and their construction (§2.1, §13-7, §13-8) ------------------------------------------------------------------------------
def _deck(twin, chunk, **o):
    seed, cap = ARCH[(twin, chunk)]
    db = {"Geom.domain.ICPressure.FileName": STARTS[chunk], "Solver.EvapTrans.FileName": SOURCES[chunk], "TimingInfo.DumpInterval": STOPS[chunk],
          "Solver.PrintVelocities": "False", "Solver.PrintQxOverland": "False", "Solver.PrintQyOverland": "False", TOLK: "1e-09",
          "TimeStep.InitialStep": repr(seed * U), "TimeStep.MaxStep": repr(cap * U), "TimeStep.MinStep": "1e-06", "TimeStep.GrowthFactor": "1.3",
          "TimingInfo.StartTime": "0.0", "TimingInfo.StopTime": STOPS[chunk]}
    for n_, f in enumerate(FIXED_T):
        db[f"Fixed{n_}.FileName"] = f
    db.update(o)
    return db


def _twins(root):
    """Two twin directories with both chunks' decks; the start and source files differ between the twins, the fixed inputs do not."""
    import w4b2q as q
    src = {}
    for tw in ("H16p", "H32p"):
        d = Path(root) / tw
        d.mkdir(parents=True)
        for ch in (73, 74):
            q.write_db(str(d / f"{NAMES[ch]}.pfidb"), _deck(tw, ch))
            for f in (STARTS[ch], SOURCES[ch]):
                if not (d / f).exists():
                    (d / f).write_bytes(f"{f}-{tw}|".encode() * 8)
                    (d / (f + ".dist")).write_bytes(f"dist-{f}-{tw}".encode())
        for f in FIXED_T:
            (d / f).write_bytes(f"{f}-fixed|".encode() * 8)
            (d / (f + ".dist")).write_bytes(b"dist-fixed")
        src[tw] = str(d)
    return src


def test_U4_the_104_cells_their_seeds_caps_groups_and_order():
    m = _m()
    C = m.cells()
    keys = [c["key"] for c in C]
    assert len(C) == 104 and len(set(keys)) == 104
    want = {(ch, tw, fr, s) for (ch, fr), ss in CURVES.items() for tw in ("H32p", "H16p") for s in ss}
    want |= {(ch, tw, fr, 1) for ch in (73, 74) for tw in ("H32p", "H16p") for fr in (128, 256, 512)}
    want |= {(ch, tw, 512, CAPS[ch][512]) for ch in (73, 74) for tw in ("H32p", "H16p")}
    want |= {v for v in CONTROLS.values()}
    assert set(keys) == want
    for c in C:
        ch, tw, fr, s = c["key"]
        assert c["seed"] == s * U and c["cap"] == CAPS[ch][fr] * U and c["label"] == f"c{ch}_{tw}_f{fr}_s{s}"
    assert m.CONTROLS == CONTROLS and m.DECISION == DECISION and m.NAMES == NAMES and m.CAP_UNITS == CAPS and m.CURVES == CURVES
    assert [c["control"] for c in C[:4]] == ["I73-32", "I74-32", "I73-16", "I74-16"] and all(c["control"] is None for c in C[4:])
    groups = [(c["chunk"], c["group"]) for c in C[4:]]
    order = [(73, "decision"), (73, "reference"), (73, "curve"), (74, "decision"), (74, "reference"), (74, "curve")]
    assert [g for x, g in enumerate(groups) if x == 0 or groups[x - 1] != g] == order                    # §13-8: chunk 73 first
    dec73 = [c["key"] for c in C if c["chunk"] == 73 and c["group"] == "decision"]
    exp = [(73, tw, fr, s) for tw in ("H32p", "H16p") for fr in (32, 64) for s in DECISION[(73, fr)] if (73, tw, fr, s) != CONTROLS["I73-32"]]
    assert dec73 == exp                                                                      # H32' before H16', /32 before /64
    assert sum(1 for c in C if c["group"] == "reference") == 16


def test_U4_staging_the_deck_is_replay_db_plus_exactly_two_keys_and_the_controls_change_none(tmp_path):
    m = _m()
    import pf_logs
    import w4b2q as q
    src = _twins(tmp_path / "src")
    for c in m.cells():
        d = tmp_path / "x" / c["label"]
        m.stage_cell(c, src, str(d))
        ch, tw = c["chunk"], c["twin"]
        db = pf_logs.read_pfidb(str(d / f"{NAMES[ch]}.pfidb"))
        base = q.replay_db(_deck(tw, ch), 1.0, 1.0)[0]
        if c["control"]:
            assert db == base                                                                # no step key changed
        else:
            assert {kk for kk in set(db) | set(base) if db.get(kk) != base.get(kk)} <= {"TimeStep.InitialStep", "TimeStep.MaxStep"}
            assert db["TimeStep.InitialStep"] == repr(c["units"] * U) and db["TimeStep.MaxStep"] == repr(CAPS[ch][c["frac"]] * U)
        assert db["TimeStep.MinStep"] == "1e-06" and db[TOLK] == "1e-09" and db["TimingInfo.DumpInterval"] == "-1"
        assert float(db["TimeStep.InitialStep"]) == c["seed"] and float(db["TimeStep.MaxStep"]) == c["cap"]
        want = sorted([f"{NAMES[ch]}.pfidb"] + [x for f in (STARTS[ch], SOURCES[ch]) + FIXED_T for x in (f, f + ".dist")])
        assert sorted(os.listdir(d)) == want
        for f in (STARTS[ch], SOURCES[ch]) + FIXED_T:
            assert (d / f).read_bytes() == (Path(src[tw]) / f).read_bytes()
        assert m.deck_gate(db, _deck(tw, ch), c)["pass_"]
    c = m.cells()[10]
    with pytest.raises(FileExistsError):
        m.stage_cell(c, src, str(tmp_path / "x" / c["label"]))


def test_U4_the_deck_and_input_gates_fail_on_every_wrong_piece(tmp_path):
    m = _m()
    import w4b2q as q
    src = _twins(tmp_path / "src")
    c = next(x for x in m.cells() if x["key"] == (74, "H16p", 64, 38))
    good = m.cell_deck(_deck("H16p", 74), c)
    assert m.deck_gate(good, _deck("H16p", 74), c)["pass_"]
    for bad in (dict(good, **{"TimeStep.InitialStep": repr(39 * U)}), dict(good, **{"TimeStep.MaxStep": repr(325 * U)}),
                dict(good, **{"TimeStep.MinStep": "2e-06"}), dict(good, **{TOLK: "1e-08"}), dict(good, **{"Solver.Extra": "1"}),
                dict(good, **{"Geom.domain.ICPressure.FileName": STARTS[73]})):
        assert m.deck_gate(bad, _deck("H16p", 74), c)["pass_"] is False
    ctl = next(x for x in m.cells() if x["control"] == "I74-16")
    assert m.deck_gate(q.replay_db(_deck("H16p", 74), 1.0, 1.0)[0], _deck("H16p", 74), ctl)["pass_"]
    assert m.deck_gate(q.replay_db(_deck("H16p", 74, **{"TimeStep.InitialStep": repr(3 * U)}), 1.0, 1.0)[0],
                       _deck("H16p", 74, **{"TimeStep.InitialStep": repr(3 * U)}), ctl)["pass_"] is False   # not the booked control
    refs = m.references(src)
    d = tmp_path / "x" / c["label"]
    m.stage_cell(c, src, str(d))
    assert m.input_gate(c, str(d), refs)["pass_"]
    (d / (SOURCES[74] + ".dist")).write_bytes(b"a wrong .dist")
    assert m.input_gate(c, str(d), refs)["pass_"] is False
    d2 = tmp_path / "x2"
    m.stage_cell(c, src, str(d2))
    (d2 / "extra.pfb").write_bytes(b"x")
    assert m.input_gate(c, str(d2), refs)["pass_"] is False
    d3 = tmp_path / "x3"
    m.stage_cell(c, src, str(d3))
    (d3 / STARTS[74]).write_bytes((Path(src["H32p"]) / STARTS[74]).read_bytes())             # the other twin's start
    assert m.input_gate(c, str(d3), refs)["pass_"] is False


def test_U4_the_registered_set_missing_duplicate_extra_and_mislabelled():
    m = _m()
    recs = [dict(c) for c in m.cells()]
    ok = m.cell_check(recs)
    assert ok["why"] == [] and len(ok["by_key"]) == 104
    assert any("missing" in w for w in m.cell_check(recs[1:])["why"])
    dup = m.cell_check(recs + [dict(recs[5])])
    assert dup["why"] and recs[5]["key"] not in dup["by_key"]                                  # neither copy is read
    assert m.cell_check(recs + [dict(recs[5], key=(73, "H32p", 32, 3), units=3, label="c73_H32p_f32_s3")])["why"]   # extra
    bad = [dict(r_) for r_ in recs]
    bad[7] = dict(bad[7], seed=bad[7]["seed"] * 2)
    assert m.cell_check(bad)["why"] and recs[7]["key"] not in m.cell_check(bad)["by_key"]       # mislabelled
    bad = [dict(r_) for r_ in recs]
    bad[8] = dict(bad[8], label="c99")
    assert m.cell_check(bad)["why"]


def test_U4_the_meter_adapter_gates_only_the_controls_with_their_full_ledger(monkeypatch):
    m = _m()
    import w4b2k as k
    seen = []
    monkeypatch.setattr(k, "_meter_chunk", lambda d, name, g, reg, src, rows, k_, gates, booked: seen.append((name, src, rows, k_, gates, booked)) or ({}, {}))
    led = {"H16p": ["L16"] * 80, "H32p": ["L32"] * 80}
    src = {"H16p": "/h16", "H32p": "/h32"}
    for lab in CONTROLS:
        c = next(x for x in m.cells() if x["control"] == lab)
        m.meter_cell("/d", c, src, led, None, None)
    c = next(x for x in m.cells() if x["key"] == (74, "H32p", 64, 38))
    m.meter_cell("/d", c, src, led, None, None)
    assert seen[0] == ("c0073r2a0", "/h32", led["H32p"], 73, True, True) and seen[1] == ("c0074r3a0", "/h32", led["H32p"], 74, True, True)
    assert seen[2] == ("c0073r2a0", "/h16", led["H16p"], 73, True, True) and seen[3] == ("c0074r3a0", "/h16", led["H16p"], 74, True, True)
    name, s_, rows, k_, gates, booked = seen[4]
    assert (name, s_, k_, gates, booked) == ("c0074r3a0", "/h32", None, False, False) and isinstance(rows, m.NoLedger)
    with pytest.raises(RuntimeError, match="ledger"):
        rows[74]


# ---- U5. completeness, the identity controls and the premise (§4.2, §4.3, §13-7) -----------------------------------------------------
def _crec(c, y=0.4, water=46.3, **o):
    """A complete cell record in X's schema (§4.2's predicates 2-9 hold)."""
    x = dict(c, launched=True, launch=dict(before_deadline=True), deck_gate=dict(pass_=True), input_gate=dict(pass_=True), rc=0, capped=False,
             run_complete=True, meter_error=None, norms=dict(state="pass"), failures=[0, 0], tables_equal=(c["control"] is not None),
             post=dict(start_equal=True, shapes_ok=True, rows_ok=True, source_ok=True, clock_ok=True, dumps_ok=True),
             pond_L=y, water_L=water, storage_L=1000.0, pond_rows_end_L=[y / 19.0] * 19, storage_rows_end_L=[1.0] * 19)
    x.update(o)
    return x


def test_U5_completeness_fails_closed_on_each_predicate_alone():
    m = _m()
    c = m.cells()[20]
    assert m.cell_complete(_crec(c)) == (True, [])
    P = _crec(c)["post"]
    bad = dict(deck=dict(deck_gate=dict(pass_=False)), inputs=dict(input_gate=dict(pass_=False)), rc=dict(rc=1), capped=dict(capped=True),
               run=dict(run_complete=False), clock=dict(post=dict(P, clock_ok=False)), dumps=dict(post=dict(P, dumps_ok=False)),
               start=dict(post=dict(P, start_equal=False)), shapes=dict(post=dict(P, shapes_ok=False)), source=dict(post=dict(P, source_ok=False)),
               rows=dict(post=dict(P, rows_ok=False)), meter=dict(meter_error="RuntimeError('x')"), norms=dict(norms=dict(state="fails")),
               pond=dict(pond_L=float("nan")), water=dict(water_L=None), storage=dict(storage_L=float("inf")), short=dict(pond_rows_end_L=[0.0] * 18),
               not_launched=dict(launched=False), late=dict(launch=dict(before_deadline=False)))
    for tag, o in bad.items():
        ok, why = m.cell_complete(_crec(c, **o))
        assert ok is False and why, tag
    r_ = _crec(c)
    r_.pop("meter_error")
    assert m.cell_complete(r_)[0] is False
    assert m.cell_complete(_crec(c, failures=[1, 0]))[0] is True                              # a failed attempt before valid steps


def test_U5_each_identity_clause_fails_alone():
    m = _m()
    P = np.arange(6.0).reshape(1, 2, 3)
    base = dict(deck=True, inputs=True, steps=True, P=P, Pb=P.copy(), I1=dict(pass_=True), I2=dict(pass_=True))
    ok = m.control_identity(**base)
    assert ok["pass_"] is True and set(ok["clauses"]) == {"deck", "inputs", "steps", "end_pressure", "M-I1", "M-I2"}
    for kk, v in (("deck", False), ("inputs", False), ("steps", False), ("Pb", P + 1e-15), ("I1", dict(pass_=False)), ("I2", None)):
        x = m.control_identity(**dict(base, **{kk: v}))
        assert x["pass_"] is not True, kk
    x = m.control_identity(**dict(base, ref_pond=(0.436900235085456, 0.436900235085456 + 2e-9)))        # I73-32 against W4b-2x's C32 S32F32I32
    assert x["clauses"]["w4b2x_pond"] is False and x["pass_"] is False
    assert m.control_identity(**dict(base, ref_pond=(0.4369, 0.4369 + 5e-10)))["pass_"] is True


def test_U5_the_premise_a_clock_difference_an_equivalence_difference_and_a_failed_solve():
    m = _m()
    c = next(x for x in m.cells() if x["key"] == (73, "H32p", 32, 16))
    ck = m.clock(c["seed"], c["cap"], 0.004066, min_step=1e-06)
    rows = [["%e" % t, "%e" % d] for t, d in zip(ck["t"], ck["dt"])]
    assert m.clock_check(_crec(c, rows=rows), 0.004066)["state"] == "equal"
    r2 = [list(x) for x in rows]
    r2[3][1] = "%e" % (float(r2[3][1]) * 1.00001)
    assert m.clock_check(_crec(c, rows=r2), 0.004066)["state"] == "differs"
    assert m.clock_check(_crec(c, rows=rows[:-1]), 0.004066)["state"] == "differs"
    assert m.clock_check(_crec(c, rows=r2, failures=[0, 1]), 0.004066)["state"] == "failed solve"
    assert m.clock_check(_crec(c, rows=None), 0.004066)["state"] == "unread"
    P = np.ones((2, 2, 2))
    eq = m.equivalent(dict(rows=rows), P, dict(rows=[list(x) for x in rows]), P.copy())
    assert eq is True and m.equivalent(dict(rows=rows), P, dict(rows=r2), P) is False and m.equivalent(dict(rows=rows), P, dict(rows=rows), P + 1e-14) is False
    pr_ = m.premise(dict(a=dict(state="equal"), b=dict(state="failed solve")), dict(p1=True, p2=True))
    assert pr_["holds"] is True and pr_["chain_conditional"] is True
    assert m.premise(dict(a=dict(state="differs")), dict(p1=True))["holds"] is False
    assert m.premise(dict(a=dict(state="equal")), dict(p1=False))["holds"] is False
    assert m.premise(dict(a=dict(state="equal")), dict(p1=True))["chain_conditional"] is False
    assert m.EQUIV_PAIRS == [((73, tw, fr, a), (73, tw, fr, b)) for tw in ("H32p", "H16p") for fr, a, b in ((32, 108, 127), (64, 54, 64))]


def test_U5_far_vectors_and_litres_have_their_registered_shapes_and_units():
    m = _m()
    assert m.LITRE == 1e-3 and m.litres(0.28564547287333164) == pytest.approx(285.64547287333164, rel=1e-15)
    f = np.zeros((19, 4))
    assert m.far_ok(f) and not m.far_ok(np.zeros((19, 3))) and not m.far_ok(np.full((19, 4), np.nan)) and not m.far_ok(None)
    a, b = np.zeros((19, 4)), np.zeros((19, 4))
    b[3, 2] = -0.25
    d = m.far_diff(a, b)
    assert d["max_abs_m"] == 0.25 and d["signed_m"][3][2] == -0.25 and d["argmax"] == [3, 2]
    assert m.far_diff(a, None) is None


# ---- U6. the derived quantities (§5.3, §13-5) ------------------------------------------------------------------------------------------------
def _y73(base=0.45, slope=0.0002, ref=None, cap_shift=0.0, extra=None):
    """A synthetic chunk-73 y over the registered curve and reference cells: y falls with the seed; /64 sits cap_shift above /32."""
    y = {}
    for fr in (32, 64):
        for s in CURVES[(73, fr)]:
            y[(fr, s)] = base + (cap_shift if fr == 64 else 0.0) - slope * min(s, CAPS[73][fr] / 1.3)
    seq = ref or (base + 0.004, base + 0.006, base + 0.007)
    y[(128, 1)], y[(256, 1)], y[(512, 1)] = seq
    y[(512, 8)] = seq[2] - 0.001
    y.update(extra or {})
    return y


def test_U6_offsets_phi_halving_cap_only_envelope_maximum_and_monotonicity():
    m = _m()
    y = _y73()
    d = m.derived(y, 73)
    e = lambda fr, s: y[(fr, s)] - y[(fr, 1)]
    for rule in ("R0", "R1", "R2", "R3", "R4"):
        for fr in (32, 64):
            assert d["eps"][rule][fr] == e(fr, SEEDS[rule][(73, fr)])
        assert d["phi"][rule] == d["eps"][rule][64] - d["eps"][rule][32]
        assert d["delta"][rule] == y[(64, SEEDS[rule][(73, 64)])] - y[(32, SEEDS[rule][(73, 32)])]
    assert d["eps"]["R4"] == {32: 0.0, 64: 0.0} and d["phi"]["R4"] == 0.0
    assert sorted(d["cap_only"]) == [1, 2, 4, 8, 16, 32, 64] and d["cap_only"][8] == y[(64, 8)] - y[(32, 8)]     # §13-4: 64 included
    for fr in (32, 64):
        vals = [y[(fr, s)] for s in CURVES[(73, fr)]]
        assert d["curves"][fr]["E"] == max(vals) - min(vals) and d["curves"][fr]["M"] == max(abs(v - y[(fr, 1)]) for v in vals)
        assert d["curves"][fr]["nonincreasing"] is True and d["curves"][fr]["complete"] is True
    y2 = {**y, (32, 4): y[(32, 2)] + 1e-6}
    assert m.derived(y2, 73)["curves"][32]["nonincreasing"] is False
    y3 = {**y, (32, 108): y[(32, 127)]}                                                # ties are not increases (P5)
    assert m.derived(y3, 73)["curves"][32]["nonincreasing"] is True
    # review §7: offsets -0.020, 0, +0.020 -> E 0.040 > theta while M 0.020 <= theta
    y4 = {(32, s): 0.5 for s in CURVES[(73, 32)]}
    y4[(32, 2)], y4[(32, 4)] = 0.48, 0.52
    c4 = m.derived({**y, **y4}, 73)["curves"][32]
    assert c4["E"] == pytest.approx(0.04) and c4["M"] == pytest.approx(0.02)


def test_U6_incomplete_curves_and_references_are_unread_not_zero():
    m = _m()
    y = _y73()
    y.pop((32, 64))
    d = m.derived(y, 73)
    assert d["curves"][32]["complete"] is False and d["curves"][32]["E"] is None and d["curves"][32]["M"] is None
    assert d["curves"][32]["nonincreasing"] is None and d["ordering"][32] is None
    assert d["eps"]["R0"][32] is not None                                                    # the decision cells are there
    y = _y73()
    y.pop((32, 1))
    d = m.derived(y, 73)
    assert all(d["eps"][r_][32] is None for r_ in SEEDS) and all(d["phi"][r_] is None for r_ in SEEDS)
    y = _y73()
    y.pop((256, 1))
    d = m.derived(y, 73)
    assert d["ref"]["complete"] is False and d["ref"]["readable"] is None and d["C"]["R0"][32] is None and d["ordering"][32] is None


def test_U6_the_reference_spread_readability_C_R_and_the_ordering_check():
    m = _m()
    y = _y73(ref=(0.454, 0.456, 0.457))
    d = m.derived(y, 73)
    yr = 0.457
    assert d["ref"]["y_ref"] == yr and d["ref"]["u"] == max(abs(yr - 0.456), abs(y[(512, 8)] - yr)) and d["ref"]["readable"] is True
    s0 = SEEDS["R0"][(73, 32)]
    assert d["C"]["R0"][32] == abs(y[(32, s0)] - yr) - abs(y[(32, 1)] - yr)
    assert d["ordering"][32] is True and d["ordering"][64] is True
    assert d["base_seq"] == [y[(32, 1)], y[(64, 1)], 0.454, 0.456, 0.457]
    # epsilon is not C_R (review §6): base +0.010 from the reference, the rule -0.020 -> epsilon -0.030, C_R +0.010
    y2 = {**y, (32, 1): yr + 0.010, (32, s0): yr - 0.020}
    d2 = m.derived(y2, 73)
    assert d2["eps"]["R0"][32] == pytest.approx(-0.030) and d2["C"]["R0"][32] == pytest.approx(0.010)
    y3 = {**y, (32, 2): yr + 0.001, (32, 1): yr + 0.002}                                    # another sampled seed nearer the reference
    assert m.derived(y3, 73)["ordering"][32] is False
    y4 = _y73(ref=(0.454, 0.456 - 0.011, 0.457))                                              # u 0.011 > theta / 3
    d4 = m.derived(y4, 73)
    assert d4["ref"]["readable"] is False and d4["C"]["R0"][32] is None and d4["ordering"][32] is None
    lim = THETA / 3.0                                                                         # u == theta / 3 is readable (inclusive)
    y5 = _y73(ref=(0.0, -lim, 0.0), extra={(512, 8): 0.0})
    assert m.derived(y5, 73)["ref"]["u"] == lim and m.derived(y5, 73)["ref"]["readable"] is True
    y6 = _y73(ref=(0.0, -np.nextafter(lim, 1.0), 0.0), extra={(512, 8): 0.0})
    assert m.derived(y6, 73)["ref"]["readable"] is False


def test_U6_the_screen_at_theta_and_the_adjacent_floats_and_phi():
    m = _m()
    up = np.nextafter(THETA, 1.0)
    ok = lambda e32, e64: m.screen_one(dict(eps={"R0": {32: e32, 64: e64}}, phi={"R0": e64 - e32}), "R0")
    assert ok(-THETA, 0.0) is True and ok(-up, 0.0) is False and ok(0.0, THETA) is True and ok(0.0, up) is False
    assert ok(-0.020, 0.020) is False                                                         # |phi| 0.040 > theta: the halving carries the seed
    assert m.screen_one(dict(eps={"R0": {32: -0.01, 64: -0.02}}, phi={"R0": THETA}), "R0") is True
    assert m.screen_one(dict(eps={"R0": {32: -0.01, 64: -0.02}}, phi={"R0": up}), "R0") is False
    assert m.screen_one(dict(eps={"R0": {32: None, 64: 0.0}}, phi={"R0": None}), "R0") is None


# ---- U7. the reading (§13-6) ---------------------------------------------------------------------------------------------------------
def _d73(eps, M=0.04, readable=True, ordering=True, complete=True):
    """A per-twin derived record at chunk 73 with the given offsets {rule: (eps32, eps64)}."""
    return dict(eps={r_: {32: a, 64: b} for r_, (a, b) in eps.items()},
                phi={r_: (None if a is None or b is None else b - a) for r_, (a, b) in eps.items()},
                curves={32: dict(complete=complete, M=(M if complete else None)), 64: dict(complete=complete, M=(M if complete else None))},
                ref=dict(complete=readable is not None, readable=readable), ordering={32: ordering, 64: ordering})


EPS_P8 = dict(R0=(-0.012, -0.006), R1=(-0.050, -0.016), R2=(-0.050, -0.016), R3=(-0.011, -0.003), R4=(0.0, 0.0))
ADM = dict(R0=False, R1=True, R2=True, R3=True, R4=False)
OK = dict(A=True, decision=True, controls=True, premise=True)


def test_U7_each_state_its_reason_the_named_rule_and_the_cost_ties():
    m = _m()
    D = {tw: _d73(EPS_P8) for tw in ("H32p", "H16p")}
    r_ = m.reading(ADM, D, OK, COST)
    assert r_["state"] == "change the rule" and r_["named"] == "R3" and r_["reason"] == "R0 not admissible"
    assert r_["R0_screen"] is True and r_["R0_admissible"] is False and r_["qualifier"] == "at the rule's predicted seeds" and r_["label"] is None
    keep = m.reading(dict(ADM, R0=True), D, OK, COST)
    assert keep["state"] == "keep the rule" and keep["named"] == "R0"
    e = dict(EPS_P8, R0=(-0.040, -0.006))
    r_ = m.reading(dict(ADM, R0=True), {tw: _d73(e) for tw in D}, OK, COST)
    assert r_["state"] == "change the rule" and r_["reason"] == "R0 fails the screen" and r_["R0_screen"] is False
    r_ = m.reading(ADM, {tw: _d73(e) for tw in D}, OK, COST)
    assert r_["reason"] == "R0 fails the screen; R0 not admissible"
    e2 = dict(EPS_P8, R1=(-0.010, -0.004), R2=(-0.010, -0.004))                               # R1 and R2 pass too: the fewest /64 steps
    assert m.reading(ADM, {tw: _d73(e2) for tw in D}, OK, COST)["named"] == "R2"
    assert m.reading(ADM, {tw: _d73(e2) for tw in D}, OK, dict(COST, R1=(2641, 5193)))["named"] == "R2"          # a /64 tie: the /32 chain
    assert m.reading(ADM, {tw: _d73(e2) for tw in D}, OK, dict(COST, R1=(2639, 5193)))["named"] == "R1"          # both tied: R1, R2, R3
    e3 = dict(EPS_P8, R3=(-0.040, -0.003))
    r_ = m.reading(ADM, {tw: _d73(e3) for tw in D}, OK, COST)
    assert r_["state"] == "no admissible rule within θ" and r_["named"] is None and r_["R0_screen"] is True
    one = {"H32p": _d73(EPS_P8), "H16p": _d73(dict(EPS_P8, R3=(-0.033, -0.003)))}              # one twin fails R3: both twins needed
    assert m.reading(ADM, one, OK, COST)["state"] == "no admissible rule within θ"
    assert m.reading(dict(ADM, R3=False), D, OK, COST)["state"] == "no admissible rule within θ"   # no admissible alternative


def test_U7_incomplete_the_labels_the_qualifier_and_chain_conditional():
    m = _m()
    D = {tw: _d73(EPS_P8) for tw in ("H32p", "H16p")}
    for kk in OK:
        r_ = m.reading(ADM, D, dict(OK, **{kk: False}), COST)
        assert r_["state"] == "incomplete" and r_["named"] is None, kk
    assert m.reading(ADM, {"H32p": D["H32p"]}, OK, COST)["state"] == "incomplete"
    gap = {tw: _d73(dict(EPS_P8, R0=(None, -0.006))) for tw in D}
    assert m.reading(ADM, gap, OK, COST)["state"] == "incomplete"                            # a decision offset missing
    assert m.reading(ADM, {tw: _d73(EPS_P8, M=0.030) for tw in D}, OK, COST)["qualifier"] == "within θ over the sampled seed curve"
    assert m.reading(ADM, {tw: _d73(EPS_P8, M=THETA) for tw in D}, OK, COST)["qualifier"] == "within θ over the sampled seed curve"
    assert m.reading(ADM, {tw: _d73(EPS_P8, complete=False) for tw in D}, OK, COST)["qualifier"] is None
    assert m.reading(ADM, {"H32p": _d73(EPS_P8), "H16p": _d73(EPS_P8, readable=False)}, OK, COST)["label"] == "provisional (reference)"
    assert m.reading(ADM, {"H32p": _d73(EPS_P8), "H16p": _d73(EPS_P8, readable=None)}, OK, COST)["label"] == "provisional (reference)"
    assert m.reading(ADM, {"H32p": _d73(EPS_P8, ordering=False), "H16p": _d73(EPS_P8)}, OK, COST)["label"] == "provisional (ordering)"
    assert m.reading(ADM, {"H32p": _d73(EPS_P8, ordering=None), "H16p": _d73(EPS_P8)}, OK, COST)["label"] == "unread"
    assert m.reading(ADM, D, OK, COST, chain_conditional=True)["chain_conditional"] is True
    nr = m.reading(ADM, {tw: _d73(dict(EPS_P8, R3=(-0.040, -0.003))) for tw in D}, OK, COST)
    assert nr["label"] is None and nr["qualifier"] == "at the rule's predicted seeds"          # reported beside every read state


# ---- U8. conduct (§3, §8, §13-7, §13-12) -------------------------------------------------------------------------------------------------
def _fake_inputs(m, monkeypatch):
    monkeypatch.setattr(m, "_sources", lambda: ({"H16p": "/a", "H32p": "/b"}, {"H16p": [], "H32p": []}))
    monkeypatch.setattr(m, "_geom", lambda: (dict(shape=(2, 1, 2)), dict(nrow=19)))
    monkeypatch.setattr(m, "references", lambda src: {"H16p": {}, "H32p": {}})
    monkeypatch.setattr(m, "_s_arrays", lambda src: {})
    monkeypatch.setattr(m, "exe_reference", lambda: dict(run_sha256="r", parflow_sha256="p"))


def test_U8_A_needs_B_X_needs_A_and_their_code_EX_needs_X_battery_refused_main_forwards(tmp_path, monkeypatch):
    m = _m()
    prov = dict(git_head="abc", run_path_status=[])
    monkeypatch.setattr(m, "provenance", lambda: dict(prov))
    monkeypatch.setattr(m, "power", lambda: dict(source="AC", text="Now drawing from 'AC Power'", at="t"))
    _fake_inputs(m, monkeypatch)
    runs = []
    monkeypatch.setattr(m, "x_run", lambda *a, **kw: runs.append(kw.get("deviation")) or ([], dict(deadline_hit=False, errors=[])))
    srck = tmp_path / "k" / "H32p"
    srck.mkdir(parents=True)
    (srck / "c0073r2a0.pfidb").write_text("booked")
    monkeypatch.setattr(m, "SRC_K", str(tmp_path / "k"))
    inp = {"H32p/c0073r2a0.pfidb": m._sha(str(srck / "c0073r2a0.pfidb"))}
    monkeypatch.setattr(m, "a_compute", lambda log=print: dict(A1=dict(pass_=True), A2=dict(pass_=True), A3=dict(pass_=True), inputs=dict(inp)))
    out = str(tmp_path / "o")
    os.makedirs(out)
    with pytest.raises(SystemExit, match="B"):
        m.stage_A(out, log=quiet)
    with pytest.raises(SystemExit, match="B"):
        m.stage_X(out, log=quiet)
    I._jw(out, "W4b2y_B", dict(all_pass=True, provenance=prov))
    with pytest.raises(SystemExit, match="A"):
        m.stage_X(out, log=quiet)
    m.stage_A(out, log=quiet)
    with pytest.raises(SystemExit, match="exists"):
        m.stage_A(out, log=quiet)
    o2 = str(tmp_path / "o2")
    I._jw(o2, "W4b2y_B", dict(all_pass=True, provenance=prov))
    I._jw(o2, "W4b2y_A", dict(gates=dict(A1=dict(pass_=True), A2=dict(pass_=False)), provenance=prov))
    with pytest.raises(SystemExit, match="A-II"):
        m.stage_X(o2, log=quiet)
    o3 = str(tmp_path / "o3")
    I._jw(o3, "W4b2y_B", dict(all_pass=True, provenance=prov))
    I._jw(o3, "W4b2y_A", dict(gates=dict(A1=dict(pass_=True), A2=dict(pass_=True)), provenance=dict(git_head="abd", run_path_status=[])))
    with pytest.raises(SystemExit, match="HEAD"):                                             # §13-7: A bound to X's inputs and code
        m.stage_X(o3, log=quiet)
    o4 = str(tmp_path / "o4")
    I._jw(o4, "W4b2y_B", dict(all_pass=True, provenance=dict(git_head="abc", run_path_status=[" M parflow/cases/w4b2y.py"])))
    with pytest.raises(SystemExit, match="HEAD"):
        m.stage_A(o4, log=quiet)
    with pytest.raises(SystemExit, match="X has not run"):
        m.stage_EX(out, log=quiet)
    monkeypatch.setattr(m, "power", lambda: dict(source="battery", text="Now drawing from 'Battery Power'", at="t"))
    with pytest.raises(SystemExit, match="AC"):
        m.stage_X(out, log=quiet)
    with pytest.raises(SystemExit, match="AC"):
        m.stage_B(str(tmp_path / "b"), log=quiet)
    assert runs == [] and not os.path.exists(os.path.join(out, "W4b2y_X.json"))
    m.stage_X(out, log=quiet, deviation="12-1")
    X = json.load(open(os.path.join(out, "W4b2y_X.json")))
    assert runs == ["12-1"] and X["power"]["deviation"] == "12-1" and X["provenance"]["git_head"] == "abc" and X["power_end"]
    with pytest.raises(SystemExit, match="exists"):
        m.stage_X(out, log=quiet, deviation="12-1")
    assert "parflow/cases/w4b2y.py" in m.RUN_PATH and "parflow/cases/w4b2x.py" in m.RUN_PATH and "parflow/cases/w4b2k.py" in m.RUN_PATH
    assert m.TESTS == ("tests/test_w4b2y.py", "tests/test_w4b2x.py", "tests/test_w4b2m.py", "tests/test_w4b2k.py", "tests/test_w4b2h.py",
                       "tests/test_w4b2j.py")
    assert m.X_DEADLINE_S == 1800.0 and m.CHILD_CAP_S == 600.0
    seen = []
    for stage, fn in (("B", "stage_B"), ("X", "stage_X")):
        monkeypatch.setattr(m, fn, lambda *a, deviation=None, **kw: seen.append(deviation))
        monkeypatch.setattr(sys, "argv", ["w4b2y.py", "--stage", stage, "--out", str(tmp_path / "x"), "--battery-deviation", f"d-{stage}"])
        m.main()
    assert seen == ["d-B", "d-X"]


def _fakes(m, k, monkeypatch, now, launches, advance=0.0, cap_short=True):
    monkeypatch.setattr(m, "stage_cell", lambda c, src, d: os.makedirs(d) or dict(db={}, staged=[]))
    monkeypatch.setattr(m, "cell_gates", lambda c, src, d, refs: (dict(pass_=True), dict(pass_=True)))

    def run(d, name, limit_s):
        launches.append((os.path.basename(d), limit_s))
        cap = bool(cap_short and limit_s < m.CHILD_CAP_S)
        return dict(rc=(-9 if cap else 0), capped=cap, wall_s=1.0, complete=not cap)
    monkeypatch.setattr(k, "run_replay_bounded", run)

    def meter(d, c, src, ledgers, g, reg):
        now[0] += advance
        return (dict(steps=2, seq_ok=True, failures=[0, 0], dt_vs_evaptranssum=0.0, totals={}, resid_ss_meter=0.0, c_R=0.0, tables_equal=False,
                     norms=dict(state="pass"), rows=[["0.002", "0.002"], ["0.004066", "0.002066"]],
                     end=dict(R_pond=np.full(19, 2e-5), R_storage=np.ones(19), pond=4e-4, storage=19.0)),
                dict(n=2, t=[0.002, 0.004066], end_press=None, end_satur=None))
    monkeypatch.setattr(m, "meter_cell", meter)
    monkeypatch.setattr(m, "post_gate", lambda *a, **kw: dict(start_equal=True, shapes_ok=True, rows_ok=True, source_ok=True, clock_ok=True,
                                                               dumps_ok=True, why=[], pass_=True))
    monkeypatch.setattr(m, "trajectory", lambda d, name, g, reg, n: dict(pond_L=[0.5, 0.45, 0.4], water_L=[46.0, 46.0, 46.0], drying=[],
                                                                          p_top_min_sump=-0.05))
    monkeypatch.setattr(m, "_deck_of", lambda d, name: {"TimeStep.InitialStep": "1.7e-05", "TimeStep.MaxStep": "0.000127"})
    monkeypatch.setattr(m, "launcher_facts", lambda name: dict(cmd=["sh", "run", name, "1"], exe=dict(run_sha256="r", parflow_sha256="p"), env={}))


def _xargs(m, tmp_path, tag, n=None):
    C = m.cells() if n is None else m.cells()[:n]
    return (str(tmp_path / tag), C, {"H16p": "/a", "H32p": "/b"}, {"H16p": [], "H32p": []}, None, None, {}, {}, dict(run_sha256="r", parflow_sha256="p"))


def test_U8_power_before_and_after_each_launch_the_deadline_read_again_and_the_executable_checked(tmp_path, monkeypatch):
    m = _m()
    import w4b2k as k
    now, launches, reads = [0.0], [], []
    _fakes(m, k, monkeypatch, now, launches)
    monkeypatch.setattr(m, "power", lambda: reads.append(1) or dict(source="AC", text="AC Power", at="t"))
    recs, info = m.x_run(*_xargs(m, tmp_path, "a", 6), deadline=1800.0, clock=lambda: now[0], log=quiet)
    assert len(launches) == 6 and len(reads) == 12 and all(r_["launch"]["power_before"]["source"] == "AC" and r_["launch"]["power_after"] for r_ in recs)
    assert all(r_["launch"]["exe_check"]["pass_"] for r_ in recs)
    seq = iter([dict(source="AC", text="", at="t")] * 4 + [dict(source="battery", text="", at="t")] * 40)
    monkeypatch.setattr(m, "power", lambda: next(seq))
    launches.clear()
    recs, info = m.x_run(*_xargs(m, tmp_path, "b", 6), deadline=1800.0, clock=lambda: now[0], log=quiet)
    assert len(launches) == 2 and info["power_stop"] is True and recs[2]["launched"] is False and "power" in recs[2]["why"]
    monkeypatch.setattr(m, "power", lambda: dict(source="AC", text="", at="t"))
    monkeypatch.setattr(m, "launcher_facts", lambda name: dict(cmd=[], exe=dict(run_sha256="r", parflow_sha256="other"), env={}))
    launches.clear()
    recs, info = m.x_run(*_xargs(m, tmp_path, "c", 6), deadline=1800.0, clock=lambda: now[0], log=quiet)
    assert launches == [] and "executable" in recs[0]["why"] and info["exe_stop"] is True             # §13-12: a mismatch refuses
    # the deadline is read again after the power and provenance reads, just before the launch
    _fakes(m, k, monkeypatch, now, launches)
    ticks = iter([0.0, 1801.0] + [1801.0] * 100)                                              # before the power read; after it
    monkeypatch.setattr(m, "power", lambda: dict(source="AC", text="", at="t"))
    launches.clear()
    recs, info = m.x_run(*_xargs(m, tmp_path, "d", 6), deadline=1800.0, clock=lambda: next(ticks), log=quiet)
    assert launches == [] and recs[0]["why"] == "not launched (deadline)" and info["deadline_hit"] is True


def test_U8_the_stage_record_survives_staging_launch_and_meter_exceptions_and_the_child_cap(tmp_path, monkeypatch):
    m = _m()
    import w4b2k as k
    now, launches = [0.0], []
    _fakes(m, k, monkeypatch, now, launches)
    monkeypatch.setattr(m, "power", lambda: dict(source="AC", text="", at="t"))
    calls = []

    def stage(c, src, d):
        calls.append(1)
        if len(calls) == 1:
            raise OSError("staging failed")
        os.makedirs(d)
    monkeypatch.setattr(m, "stage_cell", stage)

    def run(d, name, limit_s):
        launches.append((os.path.basename(d), limit_s))
        if len(launches) == 1:
            raise RuntimeError("launch failed")
        return dict(rc=0, capped=False, wall_s=1.0, complete=True)
    monkeypatch.setattr(k, "run_replay_bounded", run)
    meters = []

    def meter(d, c, src, ledgers, g, reg):
        meters.append(1)
        raise RuntimeError("required meter missing")
    monkeypatch.setattr(m, "meter_cell", meter)
    recs, info = m.x_run(*_xargs(m, tmp_path, "a", 4), deadline=1800.0, clock=lambda: now[0], log=quiet)
    assert len(recs) == 4 and "staging" in recs[0]["why"] and "launch" in recs[1]["why"] and "meter" in recs[2]["why"]
    assert len(info["errors"]) == 4 and all(m.cell_complete(r_)[0] is False for r_ in recs)
    assert [x[1] for x in launches] == [600.0, 600.0, 600.0]                                      # min(600 s, the time left)


def test_U8_the_process_group_kill_reaches_a_grandchild(tmp_path):
    _m()
    import w4b2k as k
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


# ---- U9. the scoring (§7, §13-10) --------------------------------------------------------------------------------------------------------
def _ex(m, state="change the rule", named="R3", r0=True, qual="at the rule's predicted seeds", n_cells=104):
    cells = {c["label"]: dict(complete=True, clock=dict(state="equal")) for c in m.cells()[:n_cells]}
    ids = {lab: dict(clauses=dict(deck=True, inputs=True, steps=True, end_pressure=True, **{"M-I1": True, "M-I2": True}), pass_=True) for lab in CONTROLS}
    ids["I73-32"]["clauses"]["w4b2x_pond"] = True                                              # §4.3: I73-32 against W4b-2x's C32 S32F32I32
    curves = lambda E: {32: dict(complete=True, E=E[0], nonincreasing=True), 64: dict(complete=True, E=E[1], nonincreasing=True)}
    per = {}
    for ch in (73, 74):
        for tw in ("H32p", "H16p"):
            E = (0.05, 0.02) if ch == 73 else (0.004, 0.003)
            per[f"{ch} {tw}"] = dict(curves=curves(E), eps=dict(R2={32: -0.05, 64: -0.016}), base_seq=[0.45, 0.452, 0.454, 0.455, 0.456],
                                     ref=dict(complete=True, readable=True))
    return dict(cells=cells, identity=ids, derived=per, reading=dict(state=state, named=named, R0_screen=r0, qualifier=qual), n_registered=104)


def test_U9_each_prediction_is_scored_by_its_clauses_and_missing_evidence_is_unread():
    m = _m()
    B, A = dict(all_pass=True), dict(gates=dict(A1=dict(pass_=True), A2=dict(pass_=True)))
    P = m.score_predictions(B, A, _ex(m))
    assert all(P[p]["hit"] is True for p in m.ORDER), {p: P[p]["hit"] for p in m.ORDER}
    assert m.ORDER == ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10", "P11"]
    assert len(P["P8"]["clauses"]) == 4 and len(P["P5"]["clauses"]) == 4 and len(P["P4"]["clauses"]) == 104
    assert m.score_predictions(dict(), A, _ex(m))["P1"]["hit"] is None                           # no readable pass flag: unread
    assert m.score_predictions(B, dict(gates=dict(A1=dict(pass_=True), A2=dict(pass_=False))), _ex(m))["P2"]["hit"] is False
    ex = _ex(m, n_cells=103)                                                                     # P4 not vacuous: a missing cell is unread
    assert m.score_predictions(B, A, ex)["P4"]["hit"] is None
    ex = _ex(m)
    labs = [c["label"] for c in m.cells()]
    ex["cells"][labs[3]] = dict(complete=True, clock=dict(state="failed solve"))
    ex["cells"][labs[4]] = dict(complete=False)
    assert m.score_predictions(B, A, ex)["P4"]["hit"] is False                                  # a readable miss beside an unread clause
    ex = _ex(m)
    ex["derived"]["73 H16p"]["curves"][32]["nonincreasing"] = None
    assert m.score_predictions(B, A, ex)["P5"]["hit"] is None
    ex["derived"]["73 H32p"]["curves"][64]["nonincreasing"] = False
    assert m.score_predictions(B, A, ex)["P5"]["hit"] is False
    for o, hit in ((dict(state="no admissible rule within θ", named=None), False), (dict(named="R2"), False), (dict(r0=False), False),
                   (dict(qual="within θ over the sampled seed curve"), False), (dict(state="incomplete", named=None, r0=None, qual=None), None)):
        assert m.score_predictions(B, A, _ex(m, **o))["P8"]["hit"] is hit, o
    ex = _ex(m)
    ex["derived"]["73 H32p"]["curves"][32]["E"] = 0.081
    assert m.score_predictions(B, A, ex)["P6"]["hit"] is False
    ex = _ex(m)
    ex["derived"]["74 H16p"]["curves"][64]["E"] = 0.0081
    assert m.score_predictions(B, A, ex)["P7"]["hit"] is False
    ex = _ex(m)
    ex["derived"]["73 H16p"]["eps"]["R2"][32] = -THETA                                          # P9: strictly below -theta
    assert m.score_predictions(B, A, ex)["P9"]["hit"] is False
    ex = _ex(m)
    ex["derived"]["73 H32p"]["base_seq"] = [0.45, 0.452, 0.452, 0.455, 0.456]                   # P10: a rise at every halving
    assert m.score_predictions(B, A, ex)["P10"]["hit"] is False
    ex = _ex(m)
    ex["derived"]["74 H32p"]["ref"] = dict(complete=True, readable=False)
    assert m.score_predictions(B, A, ex)["P11"]["hit"] is False
    ex = _ex(m)
    ex["identity"]["I74-16"]["clauses"]["end_pressure"] = None
    assert m.score_predictions(B, A, ex)["P3"]["hit"] is None


# ---- integration on the archive (§13-3, §13-7, §13-11) ------------------------------------------------------------------------------------
M74 = os.path.expanduser("~/parflow-runs/w4b2k/M_H32p/c0074")


@pytest.mark.skipif(not os.path.isdir(M74), reason="the W4b-2k meter replays are absent")
def test_integration_an_ungated_chunk_74_meter_never_reads_the_ledger():
    m = _m()
    import w4b2k as k
    c = next(x for x in m.cells() if x["key"] == (74, "H32p", 32, 1))
    g, reg = k._geom()
    fields, mm = m.meter_cell(M74, c, {"H32p": H32P}, {"H32p": m.NoLedger(), "H16p": m.NoLedger()}, g, reg)
    assert "I1" not in fields and "I2" not in fields and "logs" not in fields and int(mm["n"]) == len(fields["rows"]) > 0


@pytest.mark.skipif(not os.path.isdir(H32P), reason="the W4b-2k archive is absent")
def test_integration_A3_the_far_reader_and_the_sump_soil_reproduce_the_archive(tmp_path):
    m = _m()
    g3 = m.gate_A3(m.FarReader(str(tmp_path / "host")), {tw: os.path.expanduser(f"~/parflow-runs/w4b2k/{tw}") for tw in ("H16p", "H32p")})
    assert g3["pass_"] is True and g3["sump_soil_pass"] is True
    assert set(g3["far"]) == {f"{tw} {kk}" for tw in ("H16p", "H32p") for kk in (74, 75)}
    assert all(v["max_abs_m"] <= 1e-12 for v in g3["far"].values())
    assert g3["sump_soil"]["H16p 74"]["model_L"] == pytest.approx(285.645472873, abs=1e-6)       # F8


# ---- U10 (written after the code, coverage of EX's wiring; prereg §12-1 (f)) -----------------------------------------------------------
def _synthetic_archive(m, tmp_path, monkeypatch, with_x_pair=True):
    """U10's synthetic archive: 104 complete cells whose steps are stage A's clock, whose end states depend only on the first step (so the
    equivalence pairs hold) and whose responses follow a known seed curve; the booked end states equal the controls'; B and A records.
    `with_x_pair`: whether W4b-2x's C32 S16F16I16 comparator is archived. Returns the out directory."""
    import w4b2q as q
    from pids_network.sidecar.pfb import write_pfb
    out, srck, srcx = tmp_path / "o", tmp_path / "k", tmp_path / "x"
    stops = {73: 0.004066, 74: 0.020832999999999997}
    arr = lambda first: np.full((2, 1, 2), -0.5) + first                           # the end state depends on the first step only

    def y_of(ch, fr, s, cu):
        eff = min(s, cu / 1.3)
        if ch == 73:
            return 0.45 + 0.001 * np.log2(fr / 32.0) - 0.0005 * eff
        return 46.3 + 0.0001 * np.log2(fr / 32.0) - 0.00001 * eff

    def write_dir(d, name, seed, cap, stop):
        d.mkdir(parents=True, exist_ok=True)
        q.write_db(str(d / f"{name}.pfidb"), {"TimingInfo.StopTime": repr(stop), "TimeStep.InitialStep": repr(seed), "TimeStep.MaxStep": repr(cap)})
        ck = m.clock(seed, cap, stop, min_step=1e-06)
        rows = [["%e" % t, "%e" % dt] for t, dt in zip(ck["t"], ck["dt"])]
        n = len(rows)
        for kind, a in (("press", arr(ck["dt"][0])), ("satur", np.full((2, 1, 2), 0.5))):
            write_pfb(str(d / f"{name}.out.{kind}.{n:05d}.pfb"), a, 0.25, 0.2, 0.0625)
        return rows, ck["dt"][0]
    recs = []
    for c in m.cells():
        ch, tw, fr, s = c["key"]
        d = out / "X" / c["label"]
        rows, first = write_dir(d, NAMES[ch], c["seed"], c["cap"], stops[ch])
        y = y_of(ch, fr, s, c["cap_units"])
        r_ = _crec(c, y=(y if ch == 73 else 0.0), water=(y if ch == 74 else 46.0), dir=str(d), name=NAMES[ch], rows=rows, steps=len(rows),
                   tables_equal=(c["control"] is not None), I1=(dict(pass_=True) if c["control"] else None), I2=(dict(pass_=True) if c["control"] else None))
        recs.append(r_)
        if c["control"]:
            bd = srck / tw
            bd.mkdir(parents=True, exist_ok=True)
            write_pfb(str(bd / f"{NAMES[ch]}.out.press.00001.pfb"), arr(first), 0.25, 0.2, 0.0625)
    I._jw(str(out), "W4b2y_X", dict(cells=recs, info=dict(deadline_hit=False)))
    pond17 = next(r_["pond_L"] for r_ in recs if r_["key"] == (73, "H32p", 32, 17))
    wx = srcx / "C32" / "S16F16I16"
    rows_x, _f = write_dir(wx, NAMES[73], 0.0001025, 127 * U, 0.004066)
    xcells = [dict(cap="C32", label="S32F32I32", pond_L=pond17)]
    if with_x_pair:
        xcells.append(dict(cap="C32", label="S16F16I16", rows=rows_x, dir=str(wx), name=NAMES[73]))
    I._jw(str(srcx), "W4b2x_X", dict(cells=xcells))
    summ = {f"{r_} /{fr}": dict(booked=COST[r_][0 if fr == 32 else 1]) for r_ in SEEDS for fr in (32, 64)}
    I._jw(str(out), "W4b2y_A", dict(gates=dict(A1=dict(pass_=True), A2=dict(pass_=True), A3=dict(pass_=False, sump_soil_pass=False)),
                                    admissible=ADM, summaries=summ))
    I._jw(str(out), "W4b2y_B", dict(all_pass=True))
    monkeypatch.setattr(m, "SRC_K", str(srck))
    monkeypatch.setattr(m, "SRC_X", str(srcx))
    return out


def test_U10_EX_reads_a_synthetic_archive_into_the_registered_reading_and_summary_scores_it(tmp_path, monkeypatch):
    """A synthetic X archive of 104 complete cells whose steps are stage A's clock, whose end states depend only on the first step (so the
    equivalence pairs hold) and whose responses follow a known seed curve; the booked end states equal the controls'. EX must read the
    controls, the premise, the offsets and the state 'change the rule' (R3, 'R0 not admissible'); summary scores P1-P11 as hits."""
    m = _m()
    out = _synthetic_archive(m, tmp_path, monkeypatch)
    m.stage_EX(str(out), log=quiet)
    EX = json.load(open(out / "W4b2y_EX.json"))
    assert EX["check"] == [] and all(v["complete"] for v in EX["cells"].values()) and len(EX["cells"]) == 104
    assert all(v["pass_"] is True for v in EX["identity"].values()) and EX["identity"]["I73-32"]["clauses"]["w4b2x_pond"] is True
    assert EX["premise"]["holds"] is True and all(v is True for v in EX["pairs"].values()) and len(EX["pairs"]) == 5
    assert all(v["state"] == "equal" for v in EX["clocks"].values())
    d = EX["derived"]["73 H32p"]
    assert d["eps"]["R0"]["32"] == pytest.approx(-0.0005 * 16) and d["eps"]["R2"]["32"] == pytest.approx(-0.0005 * (127 / 1.3 - 1))
    assert d["ref"]["readable"] is True and d["ordering"]["32"] is True and d["curves"]["32"]["nonincreasing"] is True
    rd = EX["reading"]
    assert (rd["state"], rd["named"], rd["reason"], rd["qualifier"], rd["label"]) == ("change the rule", "R3", "R0 not admissible",
                                                                                     "at the rule's predicted seeds", None)
    assert EX["a3"] == dict(far=False, sump_soil=False) and EX["descriptive"]["c74_H32p_f64_s38"]["far_vs_base"] is None
    m.stage_summary(str(out), log=quiet)
    G = json.load(open(out / "W4b2y_gates.json"))
    assert G["hits"] == m.ORDER and G["misses"] == [] and G["not_scoreable"] == []
    with pytest.raises(SystemExit, match="exists"):
        m.stage_EX(str(out), log=quiet)


# ---- U11-U15: the integration of Codex's landed review (2026-11-09), written before their code -----------------------------------------
def test_U11_the_premise_needs_every_clock_and_every_equivalence_read(tmp_path, monkeypatch):
    """Review §6: an unread clock or an unread equivalence does not establish the premise; an explicit contradiction refutes it; a failed
    solve keeps it and sets 'chain conditional'. On the synthetic archive, a missing W4b-2x comparator or an unreadable decision-cell
    deck makes the state 'incomplete', while the seed qualifier (complete curves) stays read (review §7)."""
    m = _m()
    assert m.premise(dict(a=dict(state="equal")), dict(p1=True))["holds"] is True
    x = m.premise(dict(a=dict(state="equal"), b=dict(state="unread")), dict(p1=True))
    assert x["holds"] is None and x["clock_unread"] == ["b"]
    x = m.premise(dict(a=dict(state="equal")), dict(p1=True, p2=None))
    assert x["holds"] is None and x["pairs_unread"] == ["p2"]
    assert m.premise(dict(a=dict(state="differs"), b=dict(state="unread")), dict(p1=None))["holds"] is False
    x = m.premise(dict(a=dict(state="failed solve")), dict(p1=True))
    assert x["holds"] is True and x["chain_conditional"] is True
    assert m.premise({}, dict(p1=True))["holds"] is None                                       # no clock read at all
    out = _synthetic_archive(m, tmp_path / "a", monkeypatch, with_x_pair=False)
    m.stage_EX(str(out), log=quiet)
    EX = json.load(open(out / "W4b2y_EX.json"))
    assert EX["premise"]["holds"] is None and EX["ok"]["premise"] is False and EX["reading"]["state"] == "incomplete"
    assert EX["reading"]["qualifier"] == "at the rule's predicted seeds"
    m.stage_summary(str(out), log=quiet)
    P8 = json.load(open(out / "W4b2y_gates.json"))["predictions"]["P8"]["clauses"]
    assert P8["qualifier"] is True and P8["state"] is None and P8["named R3"] is None
    out = _synthetic_archive(m, tmp_path / "b", monkeypatch)
    os.remove(out / "X" / "c73_H32p_f64_s16" / f"{NAMES[73]}.pfidb")                          # a complete decision cell's deck unreadable
    m.stage_EX(str(out), log=quiet)
    EX = json.load(open(out / "W4b2y_EX.json"))
    assert EX["clocks"]["c73_H32p_f64_s16"]["state"] == "unread" and EX["premise"]["holds"] is None
    assert EX["reading"]["state"] == "incomplete" and EX["premise"]["clock_unread"] == ["c73_H32p_f64_s16"]


def test_U12_the_qualifier_survives_an_unrelated_incomplete_and_nonfinite_evidence_is_unread():
    m = _m()
    D = {tw: _d73(EPS_P8) for tw in ("H32p", "H16p")}
    for kk in OK:
        r_ = m.reading(ADM, D, dict(OK, **{kk: False}), COST)
        assert r_["state"] == "incomplete" and r_["qualifier"] == "at the rule's predicted seeds" and r_["label"] is None, kk
    assert m.reading(ADM, {"H32p": D["H32p"]}, OK, COST)["qualifier"] is None                   # both twins needed for the qualifier
    B, A = dict(all_pass=True), dict(gates=dict(A1=dict(pass_=True), A2=dict(pass_=True)))
    for path, v in ((("73 H32p", "curves", 32, "E"), float("nan")), (("74 H16p", "curves", 64, "E"), float("inf")),
                    (("73 H16p", "eps", "R2", 32), float("nan"))):
        ex = _ex(m)
        d = ex["derived"][path[0]]
        d[path[1]][path[2]][path[3]] = v
        P = m.score_predictions(B, A, ex)
        p = {"curves": ("P6" if path[0].startswith("73") else "P7"), "eps": "P9"}[path[1]]
        assert P[p]["hit"] is None and any(c is None for c in P[p]["clauses"].values()), path
    ex = _ex(m)
    ex["derived"]["73 H32p"]["base_seq"] = [0.45, float("nan"), 0.454, 0.455, 0.456]
    assert m.score_predictions(B, A, ex)["P10"]["hit"] is None


def test_U13_a_failed_gate_and_a_deadline_capped_child_through_the_new_loop(tmp_path, monkeypatch):
    m = _m()
    import w4b2k as k
    now, launches, reads = [0.0], [], []
    _fakes(m, k, monkeypatch, now, launches)
    monkeypatch.setattr(m, "power", lambda: reads.append(1) or dict(source="AC", text="", at="t"))
    calls = []

    def gates(c, src, d, refs):
        calls.append(c["label"])
        return (dict(pass_=False, why=["the deck differs"]), dict(pass_=True)) if len(calls) == 1 else (dict(pass_=True), dict(pass_=True))
    monkeypatch.setattr(m, "cell_gates", gates)
    recs, info = m.x_run(*_xargs(m, tmp_path, "a", 3), deadline=1800.0, clock=lambda: now[0], log=quiet)
    assert recs[0]["why"] == "incomplete (D)" and recs[0]["launched"] is False and "launch" not in recs[0]
    assert [x[0] for x in launches] == [recs[1]["label"], recs[2]["label"]] and len(reads) == 4   # no power read for the failed cell
    assert m.cell_complete(recs[0])[0] is False and m.cell_complete(recs[1])[0] is True
    _fakes(m, k, monkeypatch, now, launches)                                                   # a child capped by the deadline
    launches.clear()
    recs, info = m.x_run(*_xargs(m, tmp_path, "b", 3), deadline=100.0, clock=lambda: now[0], log=quiet)
    assert launches == [(recs[0]["label"], 100.0)] and recs[0]["why"] == "deadline" and info["deadline_hit"] is True
    assert all(r_["why"] == "not launched (deadline)" and r_["launched"] is False for r_ in recs[1:])


def test_U14_the_inside_neighbour_at_each_reading_boundary():
    m = _m()
    dn = lambda v: np.nextafter(v, -np.inf)
    up = lambda v: np.nextafter(v, np.inf)
    ok = lambda e32, e64, phi: m.screen_one(dict(eps={"R0": {32: e32, 64: e64}}, phi={"R0": phi}), "R0")
    assert ok(-dn(THETA), 0.0, 0.0) is True and ok(0.0, dn(THETA), 0.0) is True and ok(0.0, 0.0, dn(THETA)) is True
    assert ok(0.0, 0.0, -dn(THETA)) is True and ok(0.0, 0.0, -up(THETA)) is False
    lim = THETA / 3.0
    y = _y73(ref=(0.0, -dn(lim), 0.0), extra={(512, 8): 0.0})
    assert m.derived(y, 73)["ref"]["readable"] is True
    for M, q in ((dn(THETA), "within θ over the sampled seed curve"), (THETA, "within θ over the sampled seed curve"), (up(THETA), "at the rule's predicted seeds")):
        assert m.reading(ADM, {tw: _d73(EPS_P8, M=M) for tw in ("H32p", "H16p")}, OK, COST)["qualifier"] == q
    B, A = dict(all_pass=True), dict(gates=dict(A1=dict(pass_=True), A2=dict(pass_=True)))
    for fr, v, hit in ((32, 0.030, True), (32, dn(0.030), False), (32, up(0.030), True), (32, 0.080, True), (32, up(0.080), False),
                       (32, dn(0.080), True), (64, 0.010, True), (64, dn(0.010), False), (64, 0.040, True), (64, up(0.040), False)):
        ex = _ex(m)
        ex["derived"]["73 H32p"]["curves"][fr]["E"] = v
        assert m.score_predictions(B, A, ex)["P6"]["hit"] is hit, (fr, v)
    for v, hit in ((0.008, True), (dn(0.008), True), (up(0.008), False)):
        ex = _ex(m)
        ex["derived"]["74 H32p"]["curves"][32]["E"] = v
        assert m.score_predictions(B, A, ex)["P7"]["hit"] is hit, v
    for v, hit in ((-THETA, False), (dn(-THETA), True), (up(-THETA), False)):
        ex = _ex(m)
        ex["derived"]["73 H32p"]["eps"]["R2"][32] = v
        assert m.score_predictions(B, A, ex)["P9"]["hit"] is hit, v


def test_U15_A_records_its_start_before_it_computes(tmp_path, monkeypatch):
    m = _m()
    prov = dict(git_head="abc", run_path_status=[])
    monkeypatch.setattr(m, "provenance", lambda: dict(prov))
    ticks = iter(["2026-11-09T11:21:04", "2026-11-09T11:21:05", "2026-11-09T11:21:06"])
    monkeypatch.setattr(m, "_now", lambda: next(ticks))
    monkeypatch.setattr(m, "a_compute", lambda log=print: dict(A1=dict(pass_=True), A2=dict(pass_=True), A3=dict(pass_=True)))
    out = str(tmp_path / "o")
    I._jw(out, "W4b2y_B", dict(all_pass=True, provenance=prov))
    m.stage_A(out, log=quiet)
    A = json.load(open(os.path.join(out, "W4b2y_A.json")))
    assert A["started_at"] == "2026-11-09T11:21:04" and A["ended_at"] == "2026-11-09T11:21:05"


# ---- U16-U17: the integration of Codex's second landed review (2026-11-09), written before their code -----------------------------------
def _fail_booked(root, twin, chunk):
    """A control's booked end pressure changed, so its end-pressure clause fails."""
    from pids_network.sidecar.pfb import write_pfb
    write_pfb(str(root / "k" / twin / f"{NAMES[chunk]}.out.press.00001.pfb"), np.full((2, 1, 2), 9.0), 0.25, 0.2, 0.0625)


def test_U16_a_failed_control_makes_the_clauses_that_depend_on_it_unread(tmp_path, monkeypatch):
    """Second review §4.2, prereg §13-10 ("invalid controls ... make the dependent clauses unread"): a clause at (chunk, twin) needs that
    twin's identity control at that chunk; P8's qualifier and R0's screen need both chunk-73 controls. The readable clock and identity
    findings stay scored (P3 a miss, P4 a hit). From a populated EX record: the synthetic archive with one booked end state changed."""
    m = _m()
    out = _synthetic_archive(m, tmp_path / "a", monkeypatch)
    _fail_booked(tmp_path / "a", "H16p", 74)
    m.stage_EX(str(out), log=quiet)
    EX = json.load(open(out / "W4b2y_EX.json"))
    assert EX["identity"]["I74-16"]["pass_"] is False and EX["identity"]["I74-16"]["clauses"]["end_pressure"] is False
    assert all(EX["identity"][lab]["pass_"] is True for lab in ("I73-32", "I74-32", "I73-16")) and EX["reading"]["state"] == "incomplete"
    m.stage_summary(str(out), log=quiet)
    G = json.load(open(out / "W4b2y_gates.json"))
    P = G["predictions"]
    assert P["P7"]["clauses"]["74 H16p E(/32) <= 0.008"] is None and P["P7"]["clauses"]["74 H16p E(/64) <= 0.008"] is None
    assert P["P7"]["clauses"]["74 H32p E(/32) <= 0.008"] is True and P["P11"]["clauses"]["74 H16p"] is None
    assert P["P11"]["clauses"]["73 H16p"] is True and P["P8"]["clauses"]["qualifier"] is True
    assert G["hits"] == ["P1", "P2", "P4", "P5", "P6", "P9", "P10"] and G["misses"] == ["P3"] and G["not_scoreable"] == ["P7", "P8", "P11"]
    out = _synthetic_archive(m, tmp_path / "b", monkeypatch)
    _fail_booked(tmp_path / "b", "H16p", 73)
    m.stage_EX(str(out), log=quiet)
    m.stage_summary(str(out), log=quiet)
    G = json.load(open(out / "W4b2y_gates.json"))
    P = G["predictions"]
    assert P["P5"]["clauses"]["73 H16p /32"] is None and P["P5"]["clauses"]["73 H32p /32"] is True
    assert P["P6"]["clauses"]["73 H16p E(/32) in [0.03, 0.08]"] is None and P["P9"]["clauses"]["73 H16p eps_R2(/32) < -theta"] is None
    assert P["P10"]["clauses"]["73 H16p"] is None and P["P10"]["clauses"]["73 H32p"] is True
    assert P["P8"]["clauses"]["qualifier"] is None and P["P8"]["clauses"]["R0 passes the screen"] is None
    assert G["hits"] == ["P1", "P2", "P4", "P7"] and G["misses"] == ["P3"]
    assert G["not_scoreable"] == ["P5", "P6", "P8", "P9", "P10", "P11"]


EX_REAL = os.path.expanduser("~/parflow-runs/w4b2y/W4b2y_EX.json")


@pytest.mark.skipif(not os.path.exists(EX_REAL), reason="the W4b-2y archive is not on this machine")
def test_integration_the_real_EX_record_with_I74_16_failed_scores_its_dependents_unread():
    """Second review §4.2's own case: a copy of the landed EX record with I74-16's end-pressure identity failed and the reading made
    incomplete. P3 is a miss; P7's and P11's H16' chunk-74 clauses are unread; the chunk-73 predictions keep their hits."""
    m = _m()
    EX = json.load(open(EX_REAL))
    B = json.load(open(os.path.join(os.path.dirname(EX_REAL), "W4b2y_B.json")))
    A = dict(gates={kk: dict(pass_=True) for kk in ("A1", "A2")})
    EX["identity"]["I74-16"]["clauses"]["end_pressure"] = False
    EX["identity"]["I74-16"]["pass_"] = False
    EX["reading"] = dict(EX["reading"], state="incomplete", named=None, reason=None, R0_screen=None)
    P = m.score_predictions(B, A, EX)
    assert P["P3"]["hit"] is False and P["P4"]["hit"] is True
    assert all(P[p]["hit"] is True for p in ("P5", "P6", "P9", "P10"))
    assert P["P7"]["hit"] is None and P["P11"]["hit"] is None and P["P8"]["hit"] is None
    assert P["P7"]["clauses"]["74 H16p E(/32) <= 0.008"] is None and P["P7"]["clauses"]["74 H32p E(/64) <= 0.008"] is True


def test_U17_X_refuses_a_changed_archive_input_or_driver_with_HEAD_and_status_unchanged(tmp_path, monkeypatch):
    """Second review §5, prereg §13-7: before X launches, every archive file A read must still have A's recorded sha256, A must have
    recorded them, and the driver's sha256 must equal B's and A's. HEAD and the run path's status are the same in every case here."""
    m = _m()
    srck = tmp_path / "k"
    (srck / "H32p").mkdir(parents=True)
    f = srck / "H32p" / "c0073r2a0.pfidb"
    f.write_text("booked")
    monkeypatch.setattr(m, "SRC_K", str(srck))
    prov = dict(git_head="abc", run_path_status=[], driver_sha256="d1")
    monkeypatch.setattr(m, "provenance", lambda: dict(prov))
    monkeypatch.setattr(m, "power", lambda: dict(source="AC", text="Now drawing from 'AC Power'", at="t"))
    _fake_inputs(m, monkeypatch)
    runs = []
    monkeypatch.setattr(m, "x_run", lambda *a, **kw: runs.append(1) or ([], dict(deadline_hit=False, errors=[])))
    inp = {"H32p/c0073r2a0.pfidb": m._sha(str(f))}
    gates = dict(A1=dict(pass_=True), A2=dict(pass_=True))

    def setup(tag, inputs=inp, a_prov=prov, b_prov=prov):
        o = str(tmp_path / tag)
        I._jw(o, "W4b2y_B", dict(all_pass=True, provenance=b_prov))
        A = dict(gates=gates, provenance=a_prov)
        if inputs is not None:
            A["inputs"] = dict(inputs)
        I._jw(o, "W4b2y_A", A)
        return o
    assert m.input_binding(dict(inputs=inp)) == dict(pass_=True, n=1, changed=[], missing=[])
    assert m.input_binding(dict(inputs={}))["pass_"] is False and m.input_binding({})["pass_"] is False
    f.write_text("altered")                                                                   # an archive file changed after A
    assert m.input_binding(dict(inputs=inp)) == dict(pass_=False, n=1, changed=["H32p/c0073r2a0.pfidb"], missing=[])
    o = setup("changed")
    with pytest.raises(SystemExit, match="archive input"):
        m.stage_X(o, log=quiet)
    f.write_text("booked")
    o = setup("missing", inputs=dict(inp, **{"H32p/c0074r3a0.pfidb": "0" * 64}))
    with pytest.raises(SystemExit, match="archive input"):
        m.stage_X(o, log=quiet)
    o = setup("none", inputs=None)
    with pytest.raises(SystemExit, match="archive input"):
        m.stage_X(o, log=quiet)
    o = setup("driverB", b_prov=dict(prov, driver_sha256="d0"))
    with pytest.raises(SystemExit, match="driver"):
        m.stage_X(o, log=quiet)
    o = setup("driverA", a_prov=dict(prov, driver_sha256="d0"))
    with pytest.raises(SystemExit, match="driver"):
        m.stage_X(o, log=quiet)
    assert runs == [] and not any((tmp_path / t / "W4b2y_X.json").exists() for t in ("changed", "missing", "none", "driverB", "driverA"))
    o = setup("ok")
    m.stage_X(o, log=quiet)
    X = json.load(open(os.path.join(o, "W4b2y_X.json")))
    assert runs == [1] and X["input_binding"] == dict(pass_=True, n=1, changed=[], missing=[])
