"""W4b-3-diag (prereg docs/plans/2026-12-01-W4b-3-diag-flags-prereg.md; its §11 governs): the flags and the host abort on G2r, archive first.

Stage A reads W4b-3's attempt-2 archive (the 15 committed flags, the 3 converged controls, A1's censored chunk 20) into features: the M47
status, the limiting component, the switching inventory, the trajectory and the host census. Stage B replays each arm's first flag from its
checkpoint (B0 identity, B1 max_iter 32, B2 / B2b refinement into prescribed sub-chunks, B3 combined; A1: B0' and B4 on chunk 20). Stage C
replays A1's chunk-20 host decks (C0 identity on a0, a2, a3d1; C1 a0 at ResidualTol 1e-7 and 1e-6). The source archive is read only: every
replay runs on copies in this package's archive."""
import argparse
import ast
import glob
import hashlib
import json
import os
import re
import shutil
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import w4b3 as b3                                                  # noqa: E402  (G2r, the screen readers, classify_failure, the tracer)
import w4b2k as kk                                                 # noqa: E402  (the bounded deck runner)
import w4b2q as q                                                  # noqa: E402  (the deck's inputs and layout)
import w4b1dd_diag as dd                                           # noqa: E402  (the checkpoint loader)
import pf_logs                                                     # noqa: E402

w, z, d, n2, ph = b3.w, b3.z, b3.d, b3.n2, b3.ph

PREREG = "docs/plans/2026-12-01-W4b-3-diag-flags-prereg.md"
REPO = b3.REPO
OUT = os.path.expanduser("~/parflow-runs/w4b3diag")
SRC = os.path.expanduser("~/parflow-runs/w4b3_a2")
TESTS = ("tests/test_w4b3diag.py",)
RUN_PATH = ("parflow/cases/w4b3diag.py",)

ARMS = dict(A1="v8_open", A2="rc_loam_dry", A3="rc_clay_dry")
FLAGS = dict(A1=(15, 16, 19), A2=(44, 50, 51, 52), A3=(32, 41, 44, 54, 72, 90, 91, 92))
CONTROLS = dict(A1=14, A2=43, A3=31)
CENSORED = ("A1", 20)
FIRST = dict(A1=15, A2=44, A3=32)
CAP_TOL = 1e-7                                                     # §11-3: M47's capture residual [m^3]
BASE = 1e-6                                                        # the host's base unit [d]
ALLOW_S = 7200.0                                                   # §8, §11-7: stages B and C
LAUNCH_CAP_S = 1800.0
C_TARGETS = ("c0020r1p0a0", "c0020r1p0a2", "c0020r1p0a3d1")       # §11-5
C1_TOLS = (1e-7, 1e-6)
REQ_FIELDS = ("resid_max", "limiting", "contact", "contact_dry", "full_seg", "wet_frac", "u_sum", "wl", "m47", "host")
END_EXEMPT = ("n_rows", "n_piece_rows", "n_attempts", "vconv")     # §11-4: the host's row counters; vconv is not restored (K2 only)
REQ_NESTED = (("m47", "cap_resid_m3"), ("host", "native"), ("host", "tol_used"), ("wl", "slices"), ("wl", "branch"))   # landed review 3
REQ_STATE = ("t", "V", "host")                                     # landed review 3: an end state's scientific keys
_DECK = re.compile(r"^c(\d{4})(?:r(\d+))?p(\d+)a(\d+)(?:d(\d+))?$")
B_MODES = ("B0", "B1", "B2", "B2b", "B3")
RUNS = tuple(f"{m_}_{a_}" for a_ in ("A2", "A3", "A1") for m_ in B_MODES) + ("B0p_A1", "B4_0.1_A1", "B4_1_A1")


# ---- names and components ------------------------------------------------------------------------------------------------------------------
def parse_limiting(s):
    """`fill:<sid>` or `far:<sid>:<layer>` (the coupler's component names)."""
    p_ = str(s).split(":")
    if p_[0] == "fill" and len(p_) == 2:
        return dict(side="fill", sid=int(p_[1]), layer=None)
    if p_[0] == "far" and len(p_) == 3:
        return dict(side="far", sid=int(p_[1]), layer=int(p_[2]))
    raise ValueError(f"not a residual component: {s!r}")


def deck_name(name):
    """§11-2: c<k>[r<n>]p<i>a<a>[d<m>] -- r the host's restores, p the piece, a the ladder attempt, d the dump retry; None otherwise."""
    m_ = _DECK.match(name)
    if not m_:
        return None
    return dict(k=int(m_.group(1)), r=int(m_.group(2) or 0), p=int(m_.group(3)), a=int(m_.group(4)), d=int(m_.group(5) or 0))


# ---- §11-2: the features -------------------------------------------------------------------------------------------------------------------
def m47_status(rec):
    """§11-3: success = r <= 1 on the heads and the M47 capture residual <= 1e-7 m^3; capture-limited = r <= 1 and the capture above it."""
    r_ = float(rec["resid_max"])
    cap = float((rec.get("m47") or {}).get("cap_resid_m3", float("nan")))
    return dict(r=r_, cap_m3=cap, converged_flag=(rec.get("m47") or {}).get("converged"), success=bool(r_ <= 1.0 and cap <= CAP_TOL),
                capture_limited=bool(r_ <= 1.0 and cap > CAP_TOL), m47_limiting=(rec.get("m47") or {}).get("limiting"))


def trajectory(rs):
    """§11-2: q = the median of the last three ratios (over the last four residuals), the increases among them, the four-ratio median, and
    n* = n + ceil(ln(1 / r_last) / ln q) only when q < 1 and r_last > 1 (a conditional geometric extrapolation)."""
    r_ = [float(x) for x in rs]
    rat = [r_[i + 1] / r_[i] for i in range(len(r_) - 1)]
    q3 = float(np.median(rat[-3:])) if len(rat) >= 3 else None
    q4 = float(np.median(rat[-4:])) if len(rat) >= 4 else None
    ns = (len(r_) + int(np.ceil(np.log(1.0 / r_[-1]) / np.log(q3)))) if (q3 is not None and q3 < 1.0 and r_[-1] > 1.0) else None
    return dict(r=r_, q=q3, n_increase=(sum(1 for x in rat[-3:] if x > 1.0) if len(rat) >= 3 else None), q4=q4, n_star=ns)


def _crosses0(vals):
    v_ = [float(x) for x in vals]
    return bool((min(v_) <= 0.0 < max(v_)) or (min(v_) < 0.0 <= max(v_)))


def _changes(vals):
    return len({json.dumps(x, sort_keys=True, default=str) for x in vals}) > 1


def _slices(rec, sid):
    sl = ((rec.get("wl") or {}).get("slices") or [None] * (sid + 1))
    s_ = sl[sid] if sid < len(sl) else None
    return None if not isinstance(s_, dict) else [bool(x) for x in (s_.get("head") or [])]


def switch_p2(recs3, sid):
    """§3's rule as written (P2): the lumped `contact`, `contact_dry` or `full_seg` differs between two of the last three iterates, or
    `wet_frac` or U crosses 0 between them. The drywell slices and the branch do not score it."""
    at = lambda f: [x[f][sid] for x in recs3]                      # noqa: E731
    return bool(_changes(at("contact")) or _changes(at("contact_dry")) or _changes(at("full_seg")) or _crosses0(at("wet_frac"))
                or _crosses0(at("u_sum")))


def switch_inventory(recs3, sid):
    """§11-2: each item apart, for one segment over the last three iterates (the input or trial state); the network's fullness apart."""
    at = lambda f: [x[f][sid] for x in recs3]                      # noqa: E731
    masks = [_slices(x, sid) for x in recs3]
    br = [((x.get("wl") or {}).get("branch") or [None] * (sid + 1))[sid] for x in recs3]
    return dict(sid=sid, contact=at("contact"), contact_change=_changes(at("contact")), contact_dry=at("contact_dry"),
                contact_dry_change=_changes(at("contact_dry")), wet_frac=at("wet_frac"), wet_cross=_crosses0(at("wet_frac")), u_sum=at("u_sum"),
                u_cross=_crosses0(at("u_sum")), slices_head=[(None if m_ is None else int(sum(m_))) for m_ in masks],
                slices_change=bool(any(m_ is not None for m_ in masks) and _changes(masks)), branch=br, branch_change=_changes(br),
                full_seg=at("full_seg"), full_change=_changes(at("full_seg")), p2=switch_p2(recs3, sid))


def switch_counts(recs3):
    """§11-2: the inventory's items counted over every segment."""
    n = len(recs3[0]["contact"])
    inv = [switch_inventory(recs3, s_) for s_ in range(n)]
    keys = ("contact_change", "contact_dry_change", "wet_cross", "u_cross", "slices_change", "branch_change", "full_change", "p2")
    return {k_: int(sum(1 for x in inv if x[k_])) for k_ in keys}


def ga_gate(recs, n_expected, ck_exists):
    """§3 G-A with §11-1: the chunk's records (n_expected of them when given; a control's own count otherwise), every registered field in
    every record, and the start checkpoint."""
    why = []
    if not recs:
        why.append("no records")
    if n_expected is not None and len(recs) != int(n_expected):
        why.append(f"{len(recs)} records against {n_expected}")
    miss = sorted({f for x in recs for f in REQ_FIELDS if f not in x})
    if miss:
        why.append(f"missing fields {miss}")
    nmiss = sorted({f"{a_}.{b_}" for x in recs for a_, b_ in REQ_NESTED if not (isinstance(x.get(a_), dict) and b_ in x[a_])})
    if nmiss:
        why.append(f"missing nested fields {nmiss}")                # landed review 3
    if sorted(int(x.get("it", -1)) for x in recs) != list(range(len(recs))):
        why.append("the iterates are not 0 .. n-1")
    if not ck_exists:
        why.append("no start checkpoint")
    return dict(pass_=not why, why=why, n=len(recs))


# ---- the archive's records ------------------------------------------------------------------------------------------------------------------
def _stream(src, arm):
    return w.read_iterates_jsonl(os.path.join(src, arm, "iterates.jsonl"))


def _chunk(recs, k):
    return sorted((x for x in recs if int(x["k"]) == int(k) and int(x["attempt"]) == 0), key=lambda x: int(x["it"]))


def _ck_path(src, arm, k):
    """The checkpoint at chunk k's start (c<k+1>)."""
    return os.path.join(src, arm, "checkpoints", f"c{int(k) + 1:04d}.npz")


def populations(src=SRC):
    """§11-1: the 15 committed flags (eight records each), the 3 controls (their own counts), the censored chunk (its completed evaluations),
    each with its G-A gate."""
    st = {a_: _stream(src, a_) for a_ in ARMS}
    flags = [dict(arm=a_, k=k_, records=_chunk(st[a_]["records"], k_)) for a_ in ARMS for k_ in FLAGS[a_]]
    for x in flags:
        x["gate"] = ga_gate(x["records"], 8, os.path.exists(_ck_path(src, x["arm"], x["k"])))
    ctl = [dict(arm=a_, k=CONTROLS[a_], records=_chunk(st[a_]["records"], CONTROLS[a_])) for a_ in ARMS]
    for x in ctl:                                                  # landed review 3: a control's count = its accepted iterate + 1
        acc = [e_ for e_ in (st[x["arm"]]["accepts"] or []) if int(e_["k"]) == x["k"] and int(e_.get("attempt", 0)) == 0]
        x["gate"] = ga_gate(x["records"], (int(acc[-1]["it"]) + 1 if acc else -1), os.path.exists(_ck_path(src, x["arm"], x["k"])))
    a_, k_ = CENSORED
    cr = _chunk(st[a_]["partial"], k_)
    cen = dict(arm=a_, k=k_, records=cr, gate=ga_gate(cr, 1, os.path.exists(_ck_path(src, a_, k_))), end=st[a_]["end"])
    return dict(flags=flags, controls=ctl, censored=cen)


def _canon(x):
    return json.loads(json.dumps(x, sort_keys=True, default=_jsdefault))


def json_matches_stream(src, arm):
    """§11-1: iterates.json's records equal the stream's (updates and acceptances applied)."""
    p_ = os.path.join(src, arm, "iterates.json")
    if not os.path.exists(p_):
        return dict(pass_=None, why="no iterates.json")
    a_ = sorted(n2._records(os.path.join(src, arm))["records"], key=lambda x: (x["k"], x["attempt"], x["it"]))
    b_ = sorted(_stream(src, arm)["records"], key=lambda x: (x["k"], x["attempt"], x["it"]))
    return dict(pass_=bool(_canon(a_) == _canon(b_)), n_json=len(a_), n_stream=len(b_))


# ---- §11-2: the host census --------------------------------------------------------------------------------------------------------------
def _read(path):
    try:
        with open(path, errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def deck_census(arm_dir, k):
    """Every native run of chunk k (both pieces, every ladder attempt and dump retry): its name parts, whether it completed (its step table
    reached the deck's stop time and its last solve succeeded), 'Problem solved', its failure lines, its KINSOL failures, the last time."""
    out = []
    for f in sorted(glob.glob(os.path.join(arm_dir, f"c{int(k):04d}*.pfidb"))):
        nm = os.path.basename(f)[:-len(".pfidb")]
        parts = deck_name(nm)
        if parts is None:
            continue
        db = pf_logs.read_pfidb(f)
        stop = float(db["TimingInfo.StopTime"]) if "TimingInfo.StopTime" in db else None   # no stop time: not complete
        log_ = os.path.join(arm_dir, nm + ".out.log")
        kl = os.path.join(arm_dir, nm + ".out.kinsol.log")
        txt = _read(os.path.join(arm_dir, nm + ".out.txt"))
        tt, _dts = pf_logs.step_table(log_)
        kn = pf_logs.kinsol_native(kl) if os.path.exists(kl) else None
        out.append(dict(name=nm, **parts, stop=stop, complete=bool(stop is not None and os.path.exists(log_) and pf_logs.phase_complete(log_, stop, kl)),
                        problem_solved=("Problem solved" in txt), failure_lines=[ln.strip()[:160] for ln in txt.splitlines()
                                                                                  if any(m_ in ln for m_ in b3.NATIVE_FAILURES)][:5],
                        has_table=bool(tt), reached=(float(tt[-1]) if tt else None), kinsol_failures=(None if kn is None else int(kn["failures"])),
                        dump_at_end=bool(stop is not None and os.path.exists(log_) and pf_logs.dump_at(log_, stop))))
    return out


def iterate_census(cen):
    """§11-2: per host restore index r (here the feedback iterate): the runs, the recovered nonlinear failures (KINSOL failures inside runs
    that completed), the failed runs, the dump retries and the terminal aborts (no 'Problem solved')."""
    by = {}
    for x in cen:
        e_ = by.setdefault(x["r"], dict(runs=0, recovered_failures=0, failed_runs=0, dump_retries=0, terminal_aborts=0, ladder_max=0))
        e_["runs"] += 1
        e_["ladder_max"] = max(e_["ladder_max"], x["a"])
        e_["dump_retries"] += int(x["d"] > 0)
        if x["complete"]:
            e_["recovered_failures"] += int(x["kinsol_failures"] or 0)
        else:
            e_["failed_runs"] += 1
        e_["terminal_aborts"] += int(not x["problem_solved"])
    return {int(r_): by[r_] for r_ in sorted(by)}


def deck_diff(arm_dir, a_, b_):
    """The keys whose values differ between two archived decks."""
    x, y = (pf_logs.read_pfidb(os.path.join(arm_dir, f"{n_}.pfidb")) for n_ in (a_, b_))
    return {k_: [x.get(k_), y.get(k_)] for k_ in sorted(set(x) | set(y)) if x.get(k_) != y.get(k_)}


def _seg_kinds(case):
    _sp, net, _ss, _info = b3._constructed(case)
    return [getattr(s_, "kind", None) for s_ in net.segments], np.asarray(net.V_max(), float)


def chunk_features(src, arm, k, recs):
    """§11-2: one chunk's features (the booked iterate is the last record)."""
    last = recs[-1]
    lim = parse_limiting(last["limiting"])
    kinds, vmax = _seg_kinds(ARMS[arm])
    ck = dd.load_ck(_ck_path(src, arm, k))
    V0 = np.asarray(ck["V"], float)
    cen = deck_census(os.path.join(src, arm), k)
    return dict(arm=arm, k=k, t=float(last["t"]), dt=float(last["dt"]), n_records=len(recs), m47=m47_status(last),
                limiting=dict(lim, kind=kinds[lim["sid"]] if lim["sid"] < len(kinds) else None, raw_m=last.get("limiting_raw_m")),
                far_iterates=[int(x["it"]) for x in recs if str(x["limiting"]).startswith("far:")],
                limiting_by_iterate=[x["limiting"] for x in recs], trajectory=trajectory([x["resid_max"] for x in recs]),
                omega=[x.get("omega_out") for x in recs], evaluations=[eval_diagnostics(x, lim["sid"]) for x in recs],
                switch=(switch_inventory(recs[-3:], lim["sid"]) if len(recs) >= 3 else None),
                switch_counts=(switch_counts(recs[-3:]) if len(recs) >= 3 else None),
                host=dict(rejected=[int(x["host"].get("rejected") or 0) for x in recs], record_rung=[x["host"].get("rung") for x in recs],
                          census=iterate_census(cen), decks=len(cen)),
                start=dict(V_over_Vmax=[(float(V0[i]) / float(vmax[i]) if vmax[i] > 0 else None) for i in range(min(len(V0), len(vmax)))],
                           pond_max_m=float(np.max(np.asarray(ck["host"]["pond"], float))), network_full_in=last.get("network_full")))


# ---- the records -----------------------------------------------------------------------------------------------------------------------
def _jsdefault(o):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    if isinstance(o, (set, tuple)):
        return list(o)
    return str(o)


def _key(x):
    return f"W4b3diag_{x}"


def _save(out, key, rec):
    """§11-6: a record is created exclusively (a second write fails); written once."""
    os.makedirs(out, exist_ok=True)
    data = json.loads(json.dumps(b3._skeys(rec), default=_jsdefault))
    with open(os.path.join(out, key + ".json"), "x") as fh:
        json.dump(data, fh, indent=1)


def _load(out, key):
    p_ = os.path.join(out, key + ".json")
    return json.load(open(p_)) if os.path.exists(p_) else None


# ---- §11-3: the replays' controls and outcomes ------------------------------------------------------------------------------------------
def subchunks(dt, n):
    """§11-3: n sub-chunks that tile dt on the base unit (unequal by one unit when it does not divide), rounded to six decimals."""
    u_ = int(round(float(dt) / BASE))
    return [round((u_ // n + (1 if i < u_ % n else 0)) * BASE, 6) for i in range(n)]


def replay_kw(arm, dt, ck, src_dir, mode):
    """run_coupled's keywords for one replay: G2r (W4b-3's g2r_kw) from the checkpoint on the archived dt; B1 max_iter 32; B2 / B2b two or four
    sub-chunks; B3 both; B4_<f> host_tol_factor f (A1 only). Nothing else changes."""
    kw = b3.g2r_kw(ARMS[arm], "L1")
    kw.update(start=ck, src_dir=src_dir, schedule=[float(dt)], t_end=ph.rnd(float(ck["t"]) + float(dt)))
    if mode in ("B1", "B3"):
        kw["feedback"] = dict(kw["feedback"], max_iter=32)
    if mode in ("B2", "B3"):
        kw["schedule"] = subchunks(dt, 2)
    if mode == "B2b":
        kw["schedule"] = subchunks(dt, 4)
    if mode.startswith("B4_"):
        if arm != "A1":
            raise ValueError("B4 is A1's only (§11-3)")
        kw["host_tol_factor"] = float(mode.split("_", 1)[1])
    elif mode not in B_MODES + ("B0p",):
        raise ValueError(f"not a stage B mode: {mode!r}")
    return kw


def arm_outcome(res):
    """§11-3: 'budget only', 'refinement only', 'either', 'combined only', 'neither', 'unread' (I fails) or 'censored' (a needed test
    did not run to a reading). True = success, False = a completed test that did not succeed (an abort included), None = not run."""
    if res.get("I") is False:
        return "unread"
    if res.get("I") is None:
        return "censored"
    b1, b2, b2b, b3_ = res.get("B1"), res.get("B2"), res.get("B2b"), res.get("B3")
    if b1 is None or b2 is None or (b2 is False and b2b is None):
        return "censored"
    ref = bool(b2 or b2b)
    if b1 and ref:
        return "either"
    if b1:
        return "budget only"
    if ref:
        return "refinement only"
    if b3_ is None:
        return "censored"
    return "combined only" if b3_ else "neither"


def score(name, inp):
    """§11-8's frozen scoring: 'hit', 'miss' or 'unscored'."""
    if name == "P1":
        if inp.get("far") is None:
            return "unscored"
        return "hit" if int(inp["far"]) >= 12 else "miss"
    if name == "P2":
        a_, c_ = inp.get("A2"), inp.get("A3")
        if a_ is None or c_ is None:
            return "unscored"
        return "hit" if (a_ and c_) else "miss"
    if name == "P3":
        f_ = inp.get("first")
        if f_ is None or any(x is None for x in f_):
            return "unscored"
        return "hit" if not any(f_) else "miss"
    if name == "P4":
        i_ = inp.get("I")
        if i_ is None or any(x is None for x in i_):
            return "unscored"
        return "hit" if all(i_) else "miss"
    if name == "P5":
        o_ = [inp.get("A2"), inp.get("A3")]
        if any(x in (None, "unread", "censored") for x in o_):
            return "unscored"
        return "hit" if all(x in ("refinement only", "either") for x in o_) else "miss"
    if name == "P6":
        c_ = inp.get("a2_complete")
        return "unscored" if c_ is None else ("hit" if c_ else "miss")
    raise ValueError(name)


# ---- §11-4: gate I ---------------------------------------------------------------------------------------------------------------------
def records_equal(new, old, k):
    """§11-4: the replay's records (local index 0) equal the archived chunk k's, iterate by iterate, on every field either side holds; a
    field on one side only fails; only `k` is mapped."""
    why = []
    if len(new) != len(old) or not old:
        why.append(f"{len(new)} records against {len(old)}")
    for side, rr in (("replay", new), ("archive", old)):           # landed review 3: the registered fields and the iterates 0 .. n-1
        miss = sorted({f for x in rr for f in REQ_FIELDS if f not in x})
        if miss:
            why.append(f"{side}: missing fields {miss}")
        if sorted(int(x.get("it", -1)) for x in rr) != list(range(len(rr))):
            why.append(f"{side}: the iterates are not 0 .. n-1")
    for a_, b_ in zip(sorted(new, key=lambda x: int(x["it"])), sorted(old, key=lambda x: int(x["it"]))):
        if int(a_["k"]) != 0 or int(b_["k"]) != int(k):
            why.append(f"index: replay {a_['k']}, archive {b_['k']} (want 0 and {k})")
        ka, kb = set(a_) - {"k"}, set(b_) - {"k"}
        if ka != kb:
            why.append(f"it {b_['it']}: fields on one side only {sorted(ka ^ kb)}")
            continue
        bad = [f for f in sorted(ka) if _canon(a_[f]) != _canon(b_[f])]
        if bad:
            why.append(f"it {b_['it']}: unequal {bad[:8]}")
    return dict(pass_=not why, why=why[:20], n_why=len(why), n=len(old))


def _state_diff(a_, b_, path, exempt, out):
    if isinstance(a_, dict) or isinstance(b_, dict):
        if not (isinstance(a_, dict) and isinstance(b_, dict)):
            out.append(path)
            return
        for k_ in sorted(set(a_) | set(b_), key=str):
            if k_ in exempt and path.endswith("host"):
                continue
            if k_ not in a_ or k_ not in b_:
                out.append(f"{path}.{k_} (one side)")
                continue
            _state_diff(a_[k_], b_[k_], f"{path}.{k_}", exempt, out)
        return
    if isinstance(a_, (list, tuple)) and isinstance(b_, (list, tuple)) and not (isinstance(a_, np.ndarray) or isinstance(b_, np.ndarray)):
        if len(a_) != len(b_):
            out.append(path)
            return
        for i, (x, y) in enumerate(zip(a_, b_)):
            _state_diff(x, y, f"{path}[{i}]", exempt, out)
        return
    if isinstance(a_, np.ndarray) or isinstance(b_, np.ndarray):
        x, y = np.asarray(a_), np.asarray(b_)
        same = x.shape == y.shape and (np.array_equal(x, y, equal_nan=True) if x.dtype.kind in "fc" and y.dtype.kind in "fc" else np.array_equal(x, y))
        if not same:
            out.append(path)
        return
    if a_ is None or b_ is None:
        if a_ is not b_:
            out.append(path)
        return
    if isinstance(a_, float) and isinstance(b_, float) and np.isnan(a_) and np.isnan(b_):
        return
    if a_ != b_:
        out.append(path)


def state_equal(new, old, exempt=END_EXEMPT):
    """§11-4: the replay's end state equals the next archived checkpoint on the scientific state; the host's row counters and vconv exempt."""
    diff = []
    for side, x in (("replay", new), ("archive", old)):            # landed review 3: the scientific keys must be there
        miss = [k_ for k_ in REQ_STATE if not isinstance(x, dict) or k_ not in x]
        if miss or not isinstance((x or {}).get("host"), dict) or "press" not in (x or {}).get("host", {}):
            diff.append(f"{side}: missing {miss or ['host.press']}")
    _state_diff(new, old, "ck", set(exempt), diff)
    return dict(pass_=not diff, diff=diff[:20], n_diff=len(diff))


def _decks(d_, k):
    return sorted(os.path.basename(f)[:-len(".pfidb")] for f in glob.glob(os.path.join(d_, f"c{int(k):04d}*.pfidb"))
                  if deck_name(os.path.basename(f)[:-len(".pfidb")]))


def natives_equal(dn, do, k, step_tables=True, expect_press=None):
    """§11-4: chunk k's complete native inventory equal (the same decks), each deck equal key by key, each press.00001 present on the same
    side and byte-equal, each step table equal. Landed review 3: a press is required on both sides for every deck whose archived run
    completed (`expect_press`; by default the archive's census)."""
    nn, no = _decks(dn, k), _decks(do, k)
    why = []
    want = set(expect_press) if expect_press is not None else {x["name"] for x in deck_census(do, k) if x["complete"]}
    for nm in sorted(want):
        if not all(os.path.exists(os.path.join(x, nm + ".out.press.00001.pfb")) for x in (dn, do)):
            why.append(f"{nm}: a completed run without its press.00001")
    if not no or nn != no:
        why.append(f"inventory: {len(nn)} decks against {len(no)}; only new {sorted(set(nn) - set(no))[:5]}, only archive {sorted(set(no) - set(nn))[:5]}")
    for nm in sorted(set(nn) & set(no)):
        if pf_logs.read_pfidb(os.path.join(dn, nm + ".pfidb")) != pf_logs.read_pfidb(os.path.join(do, nm + ".pfidb")):
            why.append(f"{nm}: deck keys differ")
        pa, pb = (os.path.join(x, nm + ".out.press.00001.pfb") for x in (dn, do))
        if os.path.exists(pa) != os.path.exists(pb) or (os.path.exists(pa) and open(pa, "rb").read() != open(pb, "rb").read()):
            why.append(f"{nm}: press.00001")
        if step_tables and pf_logs.step_table(os.path.join(dn, nm + ".out.log")) != pf_logs.step_table(os.path.join(do, nm + ".out.log")):
            why.append(f"{nm}: step table")
    return dict(pass_=not why, why=why[:20], n_why=len(why), decks=len(no))


# ---- §11-5: stage C's staging ---------------------------------------------------------------------------------------------------------
def stage_deck(src_dir, name, dst, residual_tol=None):
    """§11-5: a fresh directory holding the deck (byte-equal, or with ResidualTol alone changed) and copies of its inputs and their .dist
    files; never a link; never inside the source."""
    rs, rd = os.path.realpath(src_dir), os.path.realpath(dst)
    if rd == rs or rd.startswith(rs + os.sep):
        raise ValueError(f"{dst} is inside the source {src_dir}")
    if os.path.exists(dst):
        raise FileExistsError(f"{dst} exists: a deck directory is fresh")
    db = pf_logs.read_pfidb(os.path.join(src_dir, f"{name}.pfidb"))
    files = q.staged_inputs(db)
    missing = [f + suf for f in files for suf in ("", ".dist") if not os.path.exists(os.path.join(src_dir, f + suf))]
    if missing:                                                    # landed review 6: every input and its .dist required
        raise FileNotFoundError(f"{name}: inputs missing in {src_dir}: {missing}")
    os.makedirs(dst)
    staged = []
    for f in files:
        for suf in ("", ".dist"):
            shutil.copyfile(os.path.join(src_dir, f + suf), os.path.join(dst, f + suf))
            staged.append(f + suf)
    changed = {}
    if residual_tol is None:
        shutil.copyfile(os.path.join(src_dir, f"{name}.pfidb"), os.path.join(dst, f"{name}.pfidb"))
    else:
        new = dict(db)
        new["Solver.Nonlinear.ResidualTol"] = str(float(residual_tol))
        changed = {"Solver.Nonlinear.ResidualTol": [db["Solver.Nonlinear.ResidualTol"], new["Solver.Nonlinear.ResidualTol"]]}
        q.write_db(os.path.join(dst, f"{name}.pfidb"), new)
    return dict(name=name, staged=sorted(staged), changed=changed, digests={f: z._sha_file(os.path.join(dst, f)) for f in staged + [f"{name}.pfidb"]})


def deck_result(d_, name):
    """§11-5: the three answers kept apart -- the solve reached its stop time; a host-usable endpoint dump; the step sequence."""
    c_ = deck_census(d_, deck_name(name)["k"])
    x = [y for y in c_ if y["name"] == name][0]
    tt, dts = pf_logs.step_table(os.path.join(d_, name + ".out.log"))
    return dict(x, steps=dict(t=[float(v) for v in tt], dt=[float(v) for v in dts]))


def gate_H(dn, do, name, launch):
    """Landed review 3: the deck replay reproduces the failure itself -- its .out.txt and KINSOL log byte-equal to the archive's (both
    present), its step table equal in every column, and its launch not capped."""
    why = []
    for suf in (".out.txt", ".out.kinsol.log"):
        pa, pb = (os.path.join(x, name + suf) for x in (dn, do))
        if not (os.path.exists(pa) and os.path.exists(pb)):
            why.append(f"{suf}: absent")
        elif open(pa, "rb").read() != open(pb, "rb").read():
            why.append(f"{suf}: differs")
    if pf_logs.step_table(os.path.join(dn, name + ".out.log")) != pf_logs.step_table(os.path.join(do, name + ".out.log")):
        why.append("step table")
    if (launch or {}).get("capped"):
        why.append("the launch was capped")
    return dict(pass_=not why, why=why)


def replay_success(mode, aborted, reached, chunks, n_sched):
    """Landed review 2: completion = no abort, the end reached, one committed chunk per scheduled one; M47 = completion and every chunk's
    heads and capture converged. B4's success is its completion (§11-3); every other mode's is M47's."""
    comp = bool(aborted is None and reached and len(chunks) == int(n_sched))
    m47 = bool(comp and all(((c_ or {}).get("m47") or {}).get("success") for c_ in chunks))
    return dict(completion=comp, m47=m47, success=(comp if str(mode).startswith("B4") else m47))


def identity_of(X):
    """Landed review 5: a B0 / B0' record's identity -- True / False when it ran to a reading, None when it was censored, not attempted,
    crashed or is absent (P4 then unscored)."""
    oc = str((X or {}).get("outcome") or "")
    if X is None or not oc or oc.startswith(("not attempted", "censored", "error")):
        return None
    return bool((X.get("I") or {}).get("pass_"))


def _git_checked(*args):
    """Landed review 4: git with its exit status checked (fail closed)."""
    import subprocess
    p_ = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, timeout=60)
    if p_.returncode != 0:
        raise SystemExit(f"git failed ({' '.join(args[:2])}): rc {p_.returncode} {p_.stderr.strip()[:200]}")
    return p_.stdout


def commits_since(a_, b_):
    """Landed review 4: B's head an ancestor of the current one, and the files each intervening commit changes."""
    _git_checked("merge-base", "--is-ancestor", str(a_), str(b_))
    revs = [x for x in _git_checked("rev-list", f"{a_}..{b_}").split() if x.strip()]
    return [[y for y in _git_checked("diff-tree", "--no-commit-id", "--name-only", "-r", c_).splitlines() if y.strip()] for c_ in revs]


def commits_ok(changed):
    """Landed review 4: every commit since B changes stage A's note alone."""
    return all(head_ok(x) for x in changed)


def note_committed(out):
    """Landed review 5: stage A's note is committed at HEAD and names stage A's record by its sha256."""
    p_ = os.path.join(out, _key("A") + ".json")
    if not os.path.exists(p_):
        return False
    sha = z._sha_file(p_)
    for f in _git_checked("ls-files", "--", "validation/sanity").splitlines():
        if _NOTE.search(f) and sha in _git_checked("show", f"HEAD:./{f}"):
            return True
    return False


def digests_strict(paths):
    """Landed review 6: sha256 of every path; a missing one refuses (no silent omission)."""
    miss = sorted(p_ for p_ in paths if not os.path.isfile(p_))
    if miss:
        raise SystemExit(f"inputs missing: {miss[:5]}")
    return {p_: z._sha_file(p_) for p_ in sorted(paths)}


def eval_diagnostics(rec, sid):
    """Landed review 7: one evaluation's registered diagnostics -- the relaxation weights, the limiting component and its raw residual, the
    M47 capture and convergence, the host's tolerance and native summary, and the segment's head and seepage slice masks."""
    s_ = _slices(rec, sid)
    nat = (rec.get("host") or {}).get("native") or {}
    m47 = rec.get("m47") or {}
    return dict(it=rec.get("it"), omega_in=rec.get("omega_in"), omega_out=rec.get("omega_out"), limiting=rec.get("limiting"),
                limiting_raw_m=rec.get("limiting_raw_m"), r=rec.get("resid_max"), cap_m3=m47.get("cap_resid_m3"), m47_converged=m47.get("converged"),
                tol_used=(rec.get("host") or {}).get("tol_used"), native={k_: nat.get(k_) for k_ in ("steps", "nni_total", "nni_max", "failures")},
                head_mask=s_, seepage_mask=(None if s_ is None else [not x for x in s_]))


def carry_debt(carry):
    """Landed review 7: an end state's M47 carry debt -- its minimum and its summed negative part [m^3], labelled apart."""
    c_ = np.asarray(carry, float).ravel()
    return dict(min_m3=float(c_.min()), sum_negative_m3=float(c_[c_ < 0].sum()))


# ---- the binding (§7, §11-6) --------------------------------------------------------------------------------------------------------------
def _config():
    return dict(ARMS=ARMS, FLAGS=FLAGS, CONTROLS=CONTROLS, CENSORED=CENSORED, FIRST=FIRST, CAP_TOL=CAP_TOL, BASE=BASE, ALLOW_S=ALLOW_S,
                LAUNCH_CAP_S=LAUNCH_CAP_S, C_TARGETS=C_TARGETS, C1_TOLS=C1_TOLS, REQ_FIELDS=REQ_FIELDS, END_EXEMPT=END_EXEMPT, G2R=b3.G2R, SRC=SRC)


def _config_sha():
    return hashlib.sha256(json.dumps(_canon(_config()), sort_keys=True).encode()).hexdigest()


def _test_helpers():
    tdir = os.path.join(REPO, "network", "tests")
    out, todo = set(), [os.path.join(REPO, "network", t_) for t_ in TESTS]
    while todo:
        tree = ast.parse(open(todo.pop()).read())
        for node in ast.walk(tree):
            names = ([a_.name for a_ in node.names] if isinstance(node, ast.Import)
                     else ([node.module] if isinstance(node, ast.ImportFrom) and node.module else []))
            for nm in names:
                f_ = os.path.realpath(os.path.join(tdir, nm.split(".")[0] + ".py"))
                if os.path.isfile(f_) and f_ not in out:
                    out.add(f_)
                    todo.append(f_)
    return sorted(out)


def source_files():
    """The repository modules loaded (traced, not assumed), the package's tests and their helpers, the prereg."""
    root = os.path.realpath(REPO) + os.sep
    venv = os.path.join(os.path.realpath(REPO), ".venv") + os.sep
    fs = set()
    for mod in list(sys.modules.values()):
        f_ = getattr(mod, "__file__", None)
        if f_:
            f_ = os.path.realpath(f_)
            if f_.startswith(root) and not f_.startswith(venv) and f_.endswith(".py"):
                fs.add(f_)
    fs |= {os.path.realpath(os.path.join(REPO, "network", t_)) for t_ in TESTS}
    fs |= set(_test_helpers())
    fs.add(os.path.realpath(os.path.join(REPO, PREREG)))
    return sorted(fs)


def comparator_files(src=SRC):
    """§11-6: the parent records, the streams and archives of the three arms, every population chunk's start checkpoint and the next one,
    and every native file of the population's chunks (decks, logs, outputs, press, inputs named by them, with their .dist)."""
    fs = set()
    for a_ in ARMS:
        fs |= {p_ for p_ in (os.path.join(src, f"W4b3_{a_}.json"), os.path.join(src, f"W4b3_launch_{a_}.json")) if os.path.isfile(p_)}
        ad = os.path.join(src, a_)
        fs |= {p_ for p_ in (os.path.join(ad, x) for x in ("iterates.jsonl", "iterates.json", "coupled.npz")) if os.path.isfile(p_)}
        ks = set(FLAGS[a_]) | {CONTROLS[a_]} | ({CENSORED[1]} if a_ == CENSORED[0] else set())
        for k_ in ks:
            for c_ in (k_ + 1, k_ + 2):
                p_ = os.path.join(ad, "checkpoints", f"c{c_:04d}.npz")
                if os.path.isfile(p_):
                    fs.add(p_)
            for f in glob.glob(os.path.join(ad, f"c{k_:04d}*")):
                if os.path.isfile(f):
                    fs.add(f)
            for f in glob.glob(os.path.join(ad, f"c{k_:04d}*.pfidb")):
                for x in q.staged_inputs(pf_logs.read_pfidb(f)):
                    for suf in ("", ".dist"):
                        p_ = os.path.join(ad, x + suf)
                        if os.path.isfile(p_):
                            fs.add(p_)
    return sorted(fs)


def build_manifest(source_hashes):
    cmp_ = comparator_files()
    en = z.exe_now()
    libs = d.exe_libs()
    why = []
    if libs.get("error") or any(x is None for x in (libs.get("libs") or {}).values()):
        why.append(f"the executable's libraries are not all hashed: {libs.get('error')}")
    return dict(pass_=not why, why=why, source=dict(source_hashes), comparators=z.hash_files(cmp_), exe=dict(ref=en, now=en), exe_libs=libs,
                config=dict(sha256=_config_sha()), n_source=len(source_hashes), n_comparators=len(cmp_))


def manifest_verify(Mf):
    """§11-6: every listed file present with its hash, the comparator inventory unchanged (no file gained or lost), the executable, its
    libraries and the configuration as at B."""
    allp = dict(Mf.get("source") or {})
    allp.update(Mf.get("comparators") or {})
    missing = sorted(p_ for p_ in allp if not os.path.isfile(p_))
    now = z.hash_files([p_ for p_ in allp if p_ not in missing])
    changed = sorted(p_ for p_, s_ in now.items() if s_ != allp[p_])
    inv = sorted(set(comparator_files()) ^ set(Mf.get("comparators") or {}))
    en = z.exe_now()
    ew = [kk_ for kk_ in z.EXE_KEYS if en.get(kk_) != ((Mf.get("exe") or {}).get("ref") or {}).get(kk_)]
    why = (["the manifest is empty"] if not allp else []) + ([f"{len(changed)} files changed (first {changed[0]})"] if changed else []) + \
        ([f"{len(missing)} files missing (first {missing[0]})"] if missing else []) + ([f"the comparator inventory changed: {inv[:3]}"] if inv else []) + \
        ([f"the executable differs: {ew}"] if ew else []) + ([] if d.exe_libs() == Mf.get("exe_libs") else ["the executable's libraries differ"]) + \
        ([] if _config_sha() == (Mf.get("config") or {}).get("sha256") else ["the configuration differs"])
    return dict(pass_=not why, why=why, changed=changed[:20], missing=missing[:20], n=len(allp), at=time.strftime("%Y-%m-%dT%H:%M:%S"))


def provenance():
    p_ = d.provenance()
    p_["driver_sha256"] = z._sha_file(os.path.abspath(__file__))
    p_["run_path_status"] = [x for x in b3.h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    return p_


_NOTE = re.compile(r"(^|/)validation/sanity/W4b-3-diag_stageA__\d{4}-\d{2}-\d{2}\.md$")


def head_ok(changed):
    """§11-7: the commits since B may change stage A's note and nothing else."""
    return all(_NOTE.search(str(p_)) for p_ in changed)


def require_B(out, stage):
    """B passed; its manifest verifies; the driver and the run path as at B; the git head as at B, or later by stage A's note alone
    (§11-7) (fail closed)."""
    B = _load(out, _key("B"))
    if B is None or not B.get("all_pass"):
        raise SystemExit(f"{stage} refuses: B has not passed")
    v_ = manifest_verify(B["manifest"])
    if not v_["pass_"]:
        raise SystemExit(f"{stage} refuses: the manifest frozen at B does not verify: {v_['why'][:3]}")
    a_, p_ = B.get("provenance") or {}, provenance()
    for kk_ in ("run_path_status", "driver_sha256"):
        if a_.get(kk_) != p_.get(kk_):
            raise SystemExit(f"{stage} refuses: {kk_} differs from B's record: B {a_.get(kk_)}, now {p_.get(kk_)}")
    if a_.get("git_head") != p_.get("git_head"):
        ch = commits_since(a_.get("git_head"), p_.get("git_head"))   # landed review 4: checked, per commit, ancestry
        if not commits_ok(ch):
            raise SystemExit(f"{stage} refuses: the commits since B change {[x for c_ in ch for x in c_][:5]} (only stage A's note may change, §11-7)")
    if stage != "A" and _load(out, _key("A")) is not None and not note_committed(out):
        raise SystemExit(f"{stage} refuses: stage A's note naming its record's sha256 is not committed (§11-7)")
    return dict(pass_=True, n=v_["n"], at=v_["at"], git_head=p_.get("git_head"))


def _exit(out, name):
    """§11-6: the exit check; a reading is saved only when it passes (fail closed)."""
    B = _load(out, _key("B")) or {}
    v_ = manifest_verify(B.get("manifest") or {})
    if not v_["pass_"]:
        raise SystemExit(f"{name}: the exit check failed, nothing saved: {v_['why'][:3]}")
    return v_


# ---- the stages ---------------------------------------------------------------------------------------------------------------------------
def stage_B(out, deviation=None, log=print):
    """§7, §11-6: the package's tests and the cases suite; the source closure hashed before and after them; the network sources as at W4b-3's
    attempt-2 B (their hashes; its network suite result applies); the manifest, clean in git."""
    import subprocess
    import xml.etree.ElementTree as ET
    if _load(out, _key("B")) is not None:
        raise SystemExit("B exists (written once)")
    pw = d.power_gate(deviation, log)
    os.makedirs(out, exist_ok=True)
    t0 = time.perf_counter()
    for c_ in ARMS.values():
        b3.g2r_kw(c_, "L1")
        _seg_kinds(c_)
    src0 = z.hash_files(source_files())
    prov = provenance()
    res = {}
    for key_, cwd, args in (("P", os.path.join(REPO, "network"), list(TESTS)), ("cases", HERE, ["."])):
        xml = os.path.join(out, f"B_{key_}_junit.xml")
        p_ = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd, capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {x: sum(1 for v_ in cases.values() if v_ == x) for x in ("passed", "failed", "skipped")}
        res[key_] = dict(returncode=p_.returncode, counts=counts, failed=[x for x, v_ in cases.items() if v_ == "failed"], tail=p_.stdout.splitlines()[-3:])
        log(f"  B {key_}: {counts}; rc {p_.returncode}")
    tests_pass = bool(all(v_["returncode"] == 0 and v_["counts"]["failed"] == 0 for v_ in res.values()) and res["P"]["counts"]["skipped"] == 0
                      and res["P"]["counts"]["passed"])
    src1 = z.hash_files(list(src0))
    frozen = dict(pass_=src0 == src1, changed=sorted(p_ for p_ in src0 if src0[p_] != src1.get(p_))[:20], n=len(src0))
    Bp = json.load(open(os.path.join(SRC, "W4b3_B.json")))["manifest"]["source"]
    net = [p_ for p_ in src0 if os.sep + "network" + os.sep + "pids_network" + os.sep in p_]
    nd = sorted(p_ for p_ in net if Bp.get(p_) != src0[p_])
    netc = dict(pass_=bool(net and not nd), n=len(net), differ=nd[:20], against="W4b-3 attempt 2's B (network 1,458 passed)")
    mf, err = None, None
    try:
        mf = build_manifest(src0)
        rel = [os.path.relpath(p_, REPO) for p_ in mf["source"]]
        dirty = [x for x in b3.h._git("status", "--porcelain", "--", *rel).splitlines() if x.strip()]
        mf["dirty"] = dirty
        if dirty:
            mf["pass_"] = False
            mf["why"].append(f"the source closure is not clean in git: {dirty[:5]}")
    except Exception as e_:                                        # noqa: BLE001 -- recorded: B fails
        err = repr(e_)
    rec = dict(prereg=PREREG, power=pw, power_end=d.power(), provenance=prov, wall_s=time.perf_counter() - t0, results=res, tests_pass=tests_pass,
               source_frozen=frozen, network_sources=netc, manifest=mf, manifest_error=err,
               all_pass=bool(tests_pass and frozen["pass_"] and netc["pass_"] and mf and mf.get("pass_")))
    _save(out, _key("B"), rec)
    log(f"  B: tests {tests_pass}; frozen {frozen['pass_']}; network sources {netc['pass_']} ({netc['n']}); manifest {(mf or {}).get('pass_')} "
        f"({(mf or {}).get('n_source')} source, {(mf or {}).get('n_comparators')} comparators); all pass {rec['all_pass']}")
    if not rec["all_pass"]:
        raise SystemExit("B failed: nothing runs")


def stage_A(out, log=print):
    """§3 with §11-1, §11-2, §11-8: stage A's reading, written once and committed before any replay -- G-A per population, every chunk's
    features, A1's chunk-20 census (A-5), the archive's own tolerance evidence, the json/stream check, and P1-P3 by the frozen rules."""
    if _load(out, _key("A")) is not None:
        raise SystemExit("A exists (written once)")
    mv = require_B(out, "A")
    t0 = time.perf_counter()
    with b3.traced_inputs() as seen:
        pops = populations(SRC)
        feats = {}
        for grp in ("flags", "controls"):
            feats[grp] = [(chunk_features(SRC, x["arm"], x["k"], x["records"]) if x["gate"]["pass_"] else dict(arm=x["arm"], k=x["k"], read=False,
                                                                                                                gate=x["gate"])) for x in pops[grp]]
        cz = pops["censored"]
        a1 = os.path.join(SRC, CENSORED[0])
        cen = deck_census(a1, CENSORED[1])
        censored = dict(arm=cz["arm"], k=cz["k"], gate=cz["gate"], end=cz["end"],
                        evaluation_0=(chunk_features(SRC, cz["arm"], cz["k"], cz["records"]) if cz["gate"]["pass_"] else None),
                        failed_iterate="unavailable (not archived: the host run failed before the record)", decks=cen,
                        terminal=[x["name"] for x in cen if not x["problem_solved"]],
                        tolerance_evidence=dict(a0_vs_a2=deck_diff(a1, "c0020r1p0a0", "c0020r1p0a2"),
                                                a0_vs_a3d1=deck_diff(a1, "c0020r1p0a0", "c0020r1p0a3d1")))
        js = {a_: json_matches_stream(SRC, a_) for a_ in ("A2", "A3")}
    if any(x["pass_"] is False for x in js.values()):
        raise SystemExit(f"A refuses: iterates.json differs from the stream: {js}")   # landed review 3
    read = [f for f in feats["flags"] if f.get("read", True) is not False]
    far = sum(1 for f in read if f["limiting"]["side"] == "far") if len(read) == 15 else None
    firsts = {a_: next((f for f in read if f["arm"] == a_ and f["k"] == FIRST[a_]), None) for a_ in ARMS}
    P = dict(P1=score("P1", dict(far=far, n=15)),
             P2=score("P2", dict(A2=(None if firsts["A2"] is None else firsts["A2"]["switch"]["p2"]),
                                 A3=(None if firsts["A3"] is None else firsts["A3"]["switch"]["p2"]))),
             P3=score("P3", dict(first=[(None if firsts[a_] is None else firsts[a_]["m47"]["capture_limited"]) for a_ in ARMS])))
    me = _exit(out, "A")
    rec = dict(prereg=PREREG, populations=dict(flags=[dict(arm=x["arm"], k=x["k"], gate=x["gate"]) for x in pops["flags"]],
                                               controls=[dict(arm=x["arm"], k=x["k"], gate=x["gate"]) for x in pops["controls"]]),
               flags=feats["flags"], controls=feats["controls"], censored=censored, json_vs_stream=js,
               far_any_iterate=sum(1 for f in read if f["far_iterates"]), predictions=P, manifest_check=mv, manifest_end=me,
               inputs=digests_strict(seen), wall_s=time.perf_counter() - t0)
    _save(out, _key("A"), rec)
    log(f"  A: {len(read)} of 15 flags read; far (last iterate) {far}; P1 {P['P1']}, P2 {P['P2']}, P3 {P['P3']}; json = stream {js}")


def _parse_run(run):
    if run not in RUNS:
        raise SystemExit(f"not a W4b-3-diag run: {run!r}")
    mode, arm = run.rsplit("_", 1)
    return mode, arm


def _succeeded(X):
    """True / False for a test that ran to a reading (an abort is False); None when it did not run, was censored or crashed."""
    oc = str((X or {}).get("outcome") or "")
    if X is None or not oc or oc.startswith(("not attempted", "censored", "error")):
        return None
    return bool(X.get("success"))


def order_check(out, run):
    """§11-7: stage A's record first; per arm B0 first; B1-B3 need B0's identity; B2b only when B2 did not succeed; B3 only when B1, B2
    and B2b did not; A1's B4 after B0'. A stage crash stops here."""
    mode, arm = _parse_run(run)
    require_B(out, run)
    if _load(out, _key("A")) is None:
        raise SystemExit(f"{run} refuses: stage A's record is not written (§11-7)")
    if mode in ("B0", "B0p"):
        return
    if mode.startswith("B4"):
        X = _load(out, _key("B0p_A1"))
        if X is None or str(X.get("outcome", "")).startswith("error"):
            raise SystemExit(f"{run} refuses: B0p_A1 has not run")
        if identity_of(X) is not True:                             # landed review 5
            raise SystemExit(f"{run} refuses: B0p_A1's identity gate did not pass")
        return
    X0 = _load(out, _key(f"B0_{arm}"))
    if X0 is None:
        raise SystemExit(f"{run} refuses: B0_{arm} has not run")
    if str(X0.get("outcome", "")).startswith("error"):
        raise SystemExit(f"{run} refuses: B0_{arm} ended in a stage crash -- Arik's call")
    if not (X0.get("I") or {}).get("pass_"):
        raise SystemExit(f"{run} refuses: B0_{arm}'s identity gate failed -- the arm's replays are unread (§4)")
    if mode == "B2b" and _succeeded(_load(out, _key(f"B2_{arm}"))) is not False:
        raise SystemExit(f"{run} refuses: B2b runs only when B2 did not succeed")
    if mode == "B3":                                               # landed review 5: each of B1, B2 and B2b ran and did not succeed
        s_ = {m_: _succeeded(_load(out, _key(f"{m_}_{arm}"))) for m_ in ("B1", "B2", "B2b")}
        if any(x is not False for x in s_.values()):
            raise SystemExit(f"{run} refuses: B3 runs only when B1, B2 and B2b did not succeed ({s_}; B2b must have run)")


def _used_s(out):
    return float(sum((json.load(open(p_)).get("launch") or {}).get("wall_s", 0.0) for p_ in glob.glob(os.path.join(out, "W4b3diag_launch_*.json"))))


def stage_run(out, run, deviation=None, log=print):
    """A replay's parent: the gates, the deadline (min of 30 min and the allowance left), the child under the process-group deadline, the
    launch record; a child that exits without its record is a stage crash (recorded)."""
    order_check(out, run)
    if _load(out, _key(run)) is not None:
        raise SystemExit(f"{run} exists (written once)")
    left = ALLOW_S - _used_s(out)
    if left <= 0:
        _save(out, _key(run), dict(prereg=PREREG, run=run, outcome="not attempted (allowance)", used_s=ALLOW_S - left))
        return
    pw = d.power_gate(deviation, log)
    dl = min(LAUNCH_CAP_S, left)
    cmd = ["caffeinate", "-s", "-i", sys.executable, os.path.abspath(__file__), "--stage", "child", "--run", run, "--out", out]
    res = d.launch(cmd, dl, env=os.environ.copy(), cwd=HERE, log=log)
    _save(out, _key(f"launch_{run}"), dict(prereg=PREREG, run=run, launch=res, power=pw, deadline_s=dl, cmd=cmd))
    if _load(out, _key(run)) is None:
        why = "the child was terminated at its deadline" if res.get("killed") else f"the child exited {res.get('rc')} without a record"
        _save(out, _key(run), dict(prereg=PREREG, run=run, outcome=("censored (deadline)" if res.get("killed") else f"error: {why}"), launch=res))
        if not res.get("killed"):
            raise SystemExit(f"{run}: {why} -- a stage crash, Arik's call")


def _stage_src(out, run, arm, k):
    """§11-6: the replay's inputs copied into this archive -- the start checkpoint and the pressure file it names (with .dist)."""
    sd = os.path.join(out, f"{run}_src")
    if os.path.exists(sd):
        raise SystemExit(f"{sd} exists: staging is fresh")
    os.makedirs(sd)
    ckp = _ck_path(SRC, arm, k)
    shutil.copyfile(ckp, os.path.join(sd, os.path.basename(ckp)))
    ck = dd.load_ck(os.path.join(sd, os.path.basename(ckp)))
    ic = tuple(ck["host"]["ic"])
    staged = [os.path.basename(ckp)]
    if ic[0] == "pfb":
        for suf in ("", ".dist"):                                  # landed review 6: both required
            s_ = os.path.join(SRC, arm, ic[1] + suf)
            if not os.path.exists(s_):
                raise SystemExit(f"{run}: the staged input {ic[1] + suf} is missing in the source")
            shutil.copyfile(s_, os.path.join(sd, ic[1] + suf))
            staged.append(ic[1] + suf)
    return sd, ck, {f: z._sha_file(os.path.join(sd, f)) for f in staged}, z._sha_file(ckp)


def _replay_records(wd):
    st = w.read_iterates_jsonl(os.path.join(wd, "iterates.jsonl"))
    return st, sorted(st["records"] + st["partial"], key=lambda x: (int(x["k"]), int(x["it"])))


def stage_child(out, run, deviation=None, log=print):
    """One replay (§4 with §11-3, §11-4): the staged checkpoint, G2r with the mode's change, a fresh directory; a model failure inside is the
    test's reading ('aborted'); any other exception a stage crash (recorded, raised). Then the success, and for B0 / B0' gate I."""
    mode, arm = _parse_run(run)
    order_check(out, run)
    mv = require_B(out, run)
    pw = d.power_gate(deviation, log)
    k = CENSORED[1] if mode in ("B0p",) or mode.startswith("B4") else FIRST[arm]
    st0 = _stream(SRC, arm)
    old = _chunk(st0["records"] if (arm, k) != CENSORED else st0["partial"], k)
    dt = float(old[0]["dt"])
    sd, ck, staged, ck_sha = _stage_src(out, run, arm, k)
    kw = replay_kw(arm, dt, ck, sd, "B0" if mode == "B0p" else mode)
    cs = b3.case_spec(ARMS[arm])
    kw["log_header"] = dict(prereg=PREREG, run=run, arm=arm, k=k, mode=mode, checkpoint_sha256=ck_sha)
    wd = os.path.join(out, run)
    rec = dict(prereg=PREREG, run=run, arm=arm, k=k, mode=mode, dt=dt, schedule=kw["schedule"], t_end=kw["t_end"],
               feedback=kw["feedback"], host_tol_factor=kw["host_tol_factor"], staged=staged, checkpoint_sha256=ck_sha, power=pw,
               manifest_check=mv, provenance=provenance(), error=None, aborted=None)
    t0 = time.perf_counter()
    cpl = None
    try:
        cpl, _res, _host = w.run_coupled(cs["cfg"], cs["kind"], cs["S_eff"], w.fresh(wd), log=log, ic=cs["ic"], **kw)
    except (RuntimeError, SystemExit) as err:
        cl = b3.classify_failure(err, wd)
        rec["failure_evidence"] = cl
        if cl["kind"] != "infeasible":
            rec.update(outcome=f"error: {err!r}", error=repr(err), wall_s=time.perf_counter() - t0, power_end=d.power())
            _save(out, _key(run), rec)
            raise
        rec["aborted"] = f"{type(err).__name__}: {err}"
    except BaseException as err:                                   # noqa: BLE001 -- a stage crash: recorded, then raised
        rec.update(outcome=f"error: {err!r}", error=repr(err), wall_s=time.perf_counter() - t0, power_end=d.power())
        _save(out, _key(run), rec)
        raise
    rec["wall_s"] = time.perf_counter() - t0
    with b3.traced_inputs() as seen:
        st, recs = _replay_records(wd)
        commits = sorted(st["commits"] or [], key=lambda x: int(x["k"]))
        booked = {int(c_["k"]): _chunk(st["records"], c_["k"])[-1] for c_ in commits if _chunk(st["records"], c_["k"])}
        chunks = [dict(k=int(c_["k"]), t=c_["t"], dt=c_["dt"], t_end=c_["t_end"], flagged=c_.get("flagged"),
                       m47=(m47_status(booked[int(c_["k"])]) if int(c_["k"]) in booked else None),
                       iterates=len(_chunk(st["records"], c_["k"]))) for c_ in commits]
        reached = bool(commits and abs(float(commits[-1]["t_end"]) - float(kw["t_end"])) <= 1e-9)
        sc = replay_success(mode, rec["aborted"], reached, chunks, len(kw["schedule"]))   # landed review 2
        zp = os.path.join(wd, "coupled.npz")
        rec.update(chunks=chunks, reached=reached, stopped=(cpl or {}).get("stopped"), success=sc["success"], completion_success=sc["completion"],
                   m47_success=sc["m47"], trajectory=[trajectory([x["resid_max"] for x in _chunk(st["records"], c_["k"])]) for c_ in commits],
                   carry_debt=(carry_debt(np.load(zp, allow_pickle=True)["seg_carry"][-1]) if os.path.exists(zp) else None))
        if mode == "B0":
            nxt = dd.load_ck(_ck_path(SRC, arm, k + 1))
            mine = sorted(glob.glob(os.path.join(wd, "checkpoints", "c*.npz")))
            I = dict(records=records_equal(_chunk(recs, 0), old, k), natives=natives_equal(wd, os.path.join(SRC, arm), k),
                     end=(state_equal(dd.load_ck(mine[-1]), nxt) if len(mine) >= 2 else dict(pass_=False, why="no end checkpoint")))
            I["pass_"] = bool(all(x["pass_"] for x in I.values()))
            rec["I"] = I
        if mode == "B0p":
            cen = deck_census(wd, k)
            arc = deck_census(os.path.join(SRC, arm), k)
            I = dict(aborted=bool(rec["aborted"]), records=records_equal(_chunk(recs, 0), old, k),
                     decks=bool([x["name"] for x in cen] == [x["name"] for x in arc]),
                     terminal=bool([x["name"] for x in cen if not x["problem_solved"]] == [x["name"] for x in arc if not x["problem_solved"]]),
                     natives=natives_equal(wd, os.path.join(SRC, arm), k))
            I["pass_"] = bool(I["aborted"] and I["records"]["pass_"] and I["decks"] and I["terminal"] and I["natives"]["pass_"])
            rec["I"] = I
    me = _exit(out, run)
    rec.update(outcome=("aborted" if rec["aborted"] else "ran"), power_end=d.power(), manifest_end=me, inputs=digests_strict(seen))
    _save(out, _key(run), rec)
    log(f"  {run}: {rec['outcome']}; success {rec['success']}; reached {reached}; I {(rec.get('I') or {}).get('pass_')}; {rec['wall_s']:.0f} s")


def eligible(out, run):
    """§11-3, §11-7: whether a stage B run is due, from the records so far (None = due; otherwise the reason it is not)."""
    mode, arm = _parse_run(run)
    if mode in ("B0", "B0p") or mode.startswith("B4"):
        return None
    X0 = _load(out, _key(f"B0_{arm}"))
    if X0 is None or not (X0.get("I") or {}).get("pass_"):
        return f"B0_{arm}'s identity gate did not pass: the arm's replays are unread"
    s_ = {m_: _succeeded(_load(out, _key(f"{m_}_{arm}"))) for m_ in ("B1", "B2", "B2b")}
    if mode == "B2b" and s_["B2"] is not False:
        return "B2 did not fail"
    if mode == "B3" and not (s_["B1"] is False and s_["B2"] is False and s_["B2b"] is False):
        return "B1, B2 and B2b did not all fail"
    return None


def stage_Bseq(out, deviation=None, log=print):
    """§11-7: stage B in order -- per arm A2, A3, A1: B0, B1, B2, then B2b and B3 when eligible; then A1's B0' and B4. A run that is not
    due is logged and skipped; any refusal or crash of a due run stops the sequence."""
    for run in [f"{m_}_{a_}" for a_ in ("A2", "A3", "A1") for m_ in B_MODES] + ["B0p_A1", "B4_0.1_A1", "B4_1_A1"]:
        if _load(out, _key(run)) is not None:
            continue
        why = eligible(out, run)
        if why:
            log(f"  {run}: not due ({why})")
            continue
        stage_run(out, run, deviation=deviation, log=log)


def stage_C(out, deviation=None, log=print):
    """§11-5: A1's chunk-20 decks -- C0 identity on a0, a2 and a3d1 (gate H), then C1 on a0 at ResidualTol 1e-7 and 1e-6 (whatever C0
    shows); each run in a fresh directory of copies; written once."""
    if _load(out, _key("C")) is not None:
        raise SystemExit("C exists (written once)")
    mv = require_B(out, "C")
    if _load(out, _key("A")) is None:
        raise SystemExit("C refuses: stage A's record is not written (§11-7)")
    pw = d.power_gate(deviation, log)
    a1 = os.path.join(SRC, CENSORED[0])
    arc = {x["name"]: x for x in deck_census(a1, CENSORED[1])}
    runs = [("C0", n_, None) for n_ in C_TARGETS] + [("C1", C_TARGETS[0], t_) for t_ in C1_TOLS]
    res = {}
    t0 = time.perf_counter()
    for tag, nm, tol in runs:
        left = ALLOW_S - _used_s(out) - (time.perf_counter() - t0)
        key_ = f"{tag}_{nm}" + ("" if tol is None else f"_{tol:g}")
        if left <= 0:
            res[key_] = dict(outcome="not attempted (allowance)")
            continue
        dst = os.path.join(out, key_)
        stg = stage_deck(a1, nm, dst, residual_tol=tol)
        rr = kk.run_replay_bounded(dst, nm, min(LAUNCH_CAP_S, left))
        if rr.get("capped"):                                       # landed review 5: a deadline is a censored run, not a reading
            res[key_] = dict(staged=stg, launch=rr, outcome="censored (deadline)")
            continue
        with b3.traced_inputs() as seen:
            got = deck_result(dst, nm)
            x = dict(staged=stg, launch=rr, result=got)
            if tag == "C0":
                x["H"] = gate_H(dst, a1, nm, rr)                       # landed review 3: the failure itself
        x["outputs"] = digests_strict(seen)                            # landed review 6: the consumed outputs bound
        _ = arc
        res[key_] = x
        log(f"  {key_}: complete {got['complete']}; reached {got['reached']}; problem solved {got['problem_solved']}; "
            f"H {(x.get('H') or {}).get('pass_')}")
    wall = time.perf_counter() - t0
    me = _exit(out, "C")
    _save(out, _key("C"), dict(prereg=PREREG, runs=res, power=pw, power_end=d.power(), manifest_check=mv, manifest_end=me, wall_s=wall))
    _save(out, _key("launch_C"), dict(prereg=PREREG, run="C", launch=dict(wall_s=wall)))


def stage_R(out, log=print):
    """§4-§6 with §11-3, §11-8: the readings, written once -- per arm the outcome of its first flag, A1's B4, stage C's answers, P4-P6 (and
    P1-P3 from stage A); every record they read bound by its digest."""
    if _load(out, _key("R")) is not None:
        raise SystemExit("R exists (written once)")
    mv = require_B(out, "R")
    A = _load(out, _key("A"))
    C = _load(out, _key("C"))
    if A is None or C is None:
        raise SystemExit("R refuses: stage A and stage C must be written")
    bound = {}
    with b3.traced_inputs() as seen:
        outc, Is = {}, {}
        for a_ in ARMS:
            X = {m_: _load(out, _key(f"{m_}_{a_}")) for m_ in B_MODES}
            for m_, x in X.items():
                if x is not None:
                    bound[f"{m_}_{a_}"] = z._sha_file(os.path.join(out, _key(f"{m_}_{a_}") + ".json"))
            I = identity_of(X["B0"])                                # landed review 5: censored or absent = unknown
            Is[a_] = I
            outc[a_] = arm_outcome(dict(I=I, **{m_: _succeeded(X[m_]) for m_ in B_MODES if m_ != "B0"}))
        B4 = {r_: _load(out, _key(r_)) for r_ in ("B0p_A1", "B4_0.1_A1", "B4_1_A1")}
        b4 = {r_: (None if x is None else dict(outcome=x.get("outcome"), success=x.get("success"), reached=x.get("reached"),
                                              completion_success=x.get("completion_success"), m47_success=x.get("m47_success"),
                                              I=(x.get("I") or {}).get("pass_"))) for r_, x in B4.items()}
        c0a2 = (C.get("runs") or {}).get("C0_c0020r1p0a2") or {}
        a2c = (c0a2.get("result") or {}).get("complete") if (c0a2.get("H") or {}).get("pass_") else None
        P = dict(A.get("predictions") or {})
        P.update(P4=score("P4", dict(I=[Is[a_] for a_ in ARMS])), P5=score("P5", dict(A2=outc["A2"], A3=outc["A3"])),
                 P6=score("P6", dict(a2_complete=a2c)))
    bound.update(A=z._sha_file(os.path.join(out, _key("A") + ".json")), C=z._sha_file(os.path.join(out, _key("C") + ".json")))
    me = _exit(out, "R")
    if A is not None and not note_committed(out):
        raise SystemExit("R refuses: stage A's note is not committed")
    _save(out, _key("R"), dict(prereg=PREREG, outcomes=outc, identity=Is, B4=b4,
                               C={k_: dict(complete=(x.get("result") or {}).get("complete"), reached=(x.get("result") or {}).get("reached"),
                                           dump_at_end=(x.get("result") or {}).get("dump_at_end"), H=(x.get("H") or {}).get("pass_"))
                                  for k_, x in (C.get("runs") or {}).items()},
                               predictions=P, bound=bound, inputs=b3.digests(seen), manifest_check=mv, manifest_end=me))
    log(f"  R: {outc}; B4 {b4}; " + "; ".join(f"{k_} {x}" for k_, x in P.items()))


STAGES = dict(B=stage_B, A=stage_A, run=stage_run, child=stage_child, Bseq=stage_Bseq, C=stage_C, R=stage_R)


def main():
    ap = argparse.ArgumentParser(description="W4b-3-diag: the flags and the host abort on G2r (prereg " + PREREG + ")")
    ap.add_argument("--stage", required=True, choices=sorted(STAGES))
    ap.add_argument("--run", default=None)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None)
    a_ = ap.parse_args()
    log = lambda m_: print(m_, flush=True)                          # noqa: E731
    if a_.stage in ("run", "child"):
        if not a_.run:
            raise SystemExit(f"--stage {a_.stage} needs --run")
        return STAGES[a_.stage](a_.out, a_.run, deviation=a_.battery_deviation, log=log)
    if a_.stage in ("B", "Bseq", "C"):
        return STAGES[a_.stage](a_.out, deviation=a_.battery_deviation, log=log)
    return STAGES[a_.stage](a_.out, log=log)


if __name__ == "__main__":
    main()
