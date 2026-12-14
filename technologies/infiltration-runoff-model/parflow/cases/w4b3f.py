"""W4b-3f -- the capture residual's tail under G4, archive only (prereg docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md, amended §10
and §11).

Stage A reads W4b-3e's sealed archive: for A3's 39 booked flags (F3) and A1's 168 capture-limited ones (F1), the capture residual E per
evaluation from the vectors, its trend over evaluations 17-32 (§11-1) with the oscillating flag, the extrapolation (§11-3), its size against
the sum of absolute domain balance residuals and the pond volume (§10-1, §11-4, §11-5), KINSOL per piece (§11-2); the controls C3 and C1
(§10-3, §10-6); P1-P3 (§10-7, §11-1). B runs the package tests, the full network suite and the cases suite with the executable guard and
the frozen skips (§11-6). No model run."""
import argparse
import collections
import hashlib
import json
import math
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import w4b3 as b3                                                  # noqa: E402
import w4b3c as c3                                                 # noqa: E402  (the seals, R_of, _fin)
import w4b3d as d3                                                 # noqa: E402  (the construction, the host evidence, the coverage)
import w4b3e as e3                                                 # noqa: E402  (the stream reader, the flag residuals, the binding pieces)
import w4b3diag as dg                                              # noqa: E402

z, d = b3.z, b3.d
PREREG = "docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md"
REPO = b3.REPO
OUT = os.path.expanduser("~/parflow-runs/w4b3f")
SRC_E = e3.OUT                                                     # W4b-3e's archive (read only, sealed)
ARM_CASE = dict(A3="rc_clay_dry", A1="v8_open")
TOL, NEG = 1e-7, 1e-12                                             # M47's tolerance; the negligible step [m^3]
W0, MID, W1 = 17, 24, 32                                           # §10-2: the window, its split
COUNTS = dict(F3=39, F1=168, C3=59, C1=179)                        # §10-3
ALLOWED_SKIPS = ("test_v1c_a2_weakest_rung_registered_failure", "test_band_mapping_preserves_hydrostatic_equilibrium",   # §11-6
                 "test_U11_the_resolved_budget_reader_given_r3_reproduces_w4b2a_s_r3_budget")                              # §13-1
P2_SUCCESS = ("stationary", "growing", "late rebound", "flat", "late plateau")
_fin = c3._fin


# ---- the series (§10-5, §11-4) ----------------------------------------------------------------------------------------------------------
def series_point(rec, n_sids):
    """One evaluation: E = max |A - T| over the segments (the lowest index on a tie), its segment, the signed gaps, A, T, R and the carry;
    E is None when a consumed vector is missing, off the header's length or not finite."""
    m = rec.get("m47") or {}
    vec = [m.get(f) for f in ("delivered_m3", "target_m3", "capture_m3")]
    out = dict(it=rec.get("it"), r=rec.get("resid_max"), E=None, seg=None, signed=None, A=None, T=None, R=None, carry=m.get("carry_in_m3"))
    if any(not isinstance(x, list) or len(x) != n_sids for x in vec) or not _fin(*vec[0], *vec[1], *vec[2]):
        return out
    A, T, R = ([float(v) for v in x] for x in vec)
    g_ = [a - t for a, t in zip(A, T)]
    seg = min(range(n_sids), key=lambda i: (-abs(g_[i]), i))
    return dict(out, E=abs(g_[seg]), seg=seg, signed=g_, A=A, T=T, R=R)


def _contiguous(evals):
    its = [int(e_["it"]) for e_ in evals]
    return its == list(range(len(its)))


# ---- the trend (§11-1, §11-3) -------------------------------------------------------------------------------------------------------------
def tail(E):
    """§11-1: over i = 17..32 the net, early and late rates, the reversals of the non-negligible steps and the trend label in its order;
    §11-3: the extrapolation only when E_32 > 1e-7 and 0 < rho_late < 1."""
    w = [E.get(i) for i in range(W0, W1 + 1)]
    out = dict(label="not read", oscillating=None, n_rev=None, rho=None, rho_early=None, rho_late=None, E17=E.get(W0), E24=E.get(MID),
               E32=E.get(W1), n_star="unavailable")
    if any(x is None or not _fin(x) or x <= 0 for x in w):
        return out
    E17, E24, E32 = float(E[W0]), float(E[MID]), float(E[W1])
    rho, re_, rl = (E32 / E17) ** (1 / 15), (E24 / E17) ** (1 / 7), (E32 / E24) ** (1 / 8)
    nz = [E[i + 1] - E[i] for i in range(W0, W1) if abs(E[i + 1] - E[i]) > NEG]
    n_rev = sum(1 for a, b in zip(nz[:-1], nz[1:]) if (a > 0) != (b > 0))
    if not nz:
        lab = "stationary"
    elif E32 - E17 > NEG:
        lab = "growing"
    elif E32 - E24 > NEG:
        lab = "late rebound"
    elif rl >= 0.99 and re_ >= 0.99:
        lab = "flat"
    elif rl >= 0.99:
        lab = "late plateau"
    elif rl >= 0.95:
        lab = "slow"
    else:
        lab = "contracting"
    if E32 > TOL and 0 < rl < 1:
        ns = int(math.ceil(math.log(TOL / E32) / math.log(rl)))
    elif E32 > TOL and rl >= 1:
        ns = "no finite crossing"
    else:
        ns = "unavailable"
    return dict(out, label=lab, oscillating=bool(n_rev >= 4), n_rev=n_rev, rho=rho, rho_early=re_, rho_late=rl, n_star=ns)


# ---- the scale (§10-1, §11-2, §11-4, §11-5) -------------------------------------------------------------------------------------------------
def scale_label(E, H):
    """§11-4: the label needs E and H finite (H >= 0); the ratio needs H > 0."""
    if E is None or H is None or not _fin(E, H) or H < 0:
        return dict(label="not read", ratio=None)
    lab = "E > 10 H" if E > 10 * H else ("H < E <= 10 H" if E > H else "E <= H")
    return dict(label=lab, ratio=(E / H if H > 0 else None))


def capture_change(evals, seg):
    """§11-5: |R_i - R_{i-1}| at the segment for the 15 transitions i = 18..32 (it = i - 1); whether a target is clipped (T = 0) in the
    window and whether the carry is constant over it."""
    by = {int(e_["it"]): e_ for e_ in evals}
    try:
        R = {it: float(by[it]["m47"]["capture_m3"][seg]) for it in range(W0 - 1, W1)}
        ch = [abs(R[i - 1] - R[i - 2]) for i in range(W0 + 1, W1 + 1)]
        clipped = any(float(by[it]["m47"]["target_m3"][seg]) == 0.0 for it in range(W0 - 1, W1))
        carry = len({json.dumps(by[it]["m47"].get("carry_in_m3")) for it in range(W0 - 1, W1)}) == 1
    except (KeyError, IndexError, TypeError, ValueError):
        return dict(changes=None, clipped=None, carry_constant=None)
    return dict(changes=ch, clipped=bool(clipped), carry_constant=bool(carry))


def pond_scale(rec, cells, area, E):
    """§11-5: per piece the pond volume over the segment's sump cells (W_start_m x area, indexed through the M49 cells) and E over it."""
    if not cells:
        return dict(label="no sump cells", volumes=None, ratios=None)
    m49 = rec.get("m49")
    if not isinstance(m49, dict):
        return dict(label="not read", volumes=None, ratios=None)
    idx = {tuple(int(x) for x in c_): j for j, c_ in enumerate(m49.get("cells") or [])}
    try:
        vols = [sum(float(pc["W_start_m"][idx[tuple(int(x) for x in c_)]]) for c_ in cells) * float(area) for pc in m49["pieces"]]
    except (KeyError, IndexError, TypeError, ValueError):
        return dict(label="not read", volumes=None, ratios=None)
    return dict(label="read", volumes=vols, ratios=[(E / v if (E is not None and _fin(v) and v > 0) else None) for v in vols])


def kinsol_pieces(piece_rows):
    """§11-2: each piece's KINSOL summary with its identity; nothing combined."""
    out = []
    for r_ in sorted(piece_rows, key=lambda r_: int(r_.get("piece", -1))):
        nv = r_.get("native") or {}
        fn, rt = nv.get("fnorm") or [], nv.get("ret") or []
        out.append(dict(piece=int(r_.get("piece", -1)), nni_total=nv.get("nni_total"), failures=nv.get("failures"), steps=nv.get("steps"),
                        fnorm_last=(fn[-1] if fn else None), ret_last=(rt[-1] if rt else None)))
    return out


# ---- the controls (§10-3, §10-6, §11-3, §11-4) ----------------------------------------------------------------------------------------------
def raw_unique(path):
    """§11-4: exactly one accept per (k, attempt) and one commit per (k, attempt id) in the raw stream."""
    ev = e3._events(path)
    acc = collections.Counter((int(e_["k"]), int(e_["attempt"])) for e_ in ev if e_.get("event") == "accept")
    com = collections.Counter((int(e_["k"]), e_.get("attempt_id")) for e_ in ev if e_.get("event") == "chunk_commit")
    dup = [("accept",) + k_ for k_, n in acc.items() if n > 1] + [("commit",) + k_ for k_, n in com.items() if n > 1]
    return dict(pass_=not dup, duplicates=dup[:10])


def controls(path):
    """§10-3: committed, unflagged attempts with one accept, 9 to 31 evaluations, whose accepted evaluation meets both of the coupler's
    criteria (r <= 1 and the recorded capture residual <= 1e-7 m^3); discarded attempts and commits at 32 excluded."""
    ru = raw_unique(path)
    mem = []
    for a_ in sorted(e3._attempts(path).values(), key=lambda a_: (a_["k"], a_["attempt"])):
        if a_["disposition"] != "committed" or a_["commit"].get("flagged"):
            continue
        n = len(a_["evals"])
        acc = a_["accept"]
        if not (9 <= n <= 31) or acc is None or acc.get("flagged"):
            continue
        rr = [x for x in a_["evals"] if int(x["it"]) == int(acc["it"])]
        if not rr:
            continue
        r_, c_ = rr[0].get("resid_max"), (rr[0].get("m47") or {}).get("cap_resid_m3")
        if _fin(r_, c_) and r_ <= 1.0 and c_ <= TOL:
            mem.append(dict(attempt_id=a_["attempt_id"], k=a_["k"], attempt=a_["attempt"], n=n, depth=a_["depth"]))
    return dict(members=mem, valid=ru["pass_"], why=ru["duplicates"])


def control_report(E, n):
    """§10-6, §11-3: the last m = min(8, n - 8) transitions' ratios and rho_8 = (E_n / E_8)^(1/(n - 8)), each by its own availability."""
    m = min(8, n - 8)

    def ok(x, pos=False):
        return x is not None and _fin(x) and (x > 0 if pos else x >= 0)
    ratios = [(E[i + 1] / E[i] if (ok(E.get(i), True) and ok(E.get(i + 1))) else None) for i in range(n - m, n)]
    rho8 = ((E[n] / E[8]) ** (1 / (n - 8)) if (ok(E.get(8), True) and ok(E.get(n))) else None)
    return dict(n=n, m=m, ratios=ratios, rho8=rho8, E8=E.get(8), En=E.get(n))


# ---- the scoring (§10-7, §11-1) -----------------------------------------------------------------------------------------------------------
def score(name, items):
    """Successes, contrary cases and 'not read' against the fixed denominator; the miss threshold, then the hit threshold."""
    if name == "P1":
        suc = sum(1 for lab, _o in items if lab == "slow")
        con = sum(1 for lab, _o in items if lab not in ("slow", "not read"))
        return "miss" if con >= 10 else ("hit" if suc >= 30 else "unscored")
    if name == "P2":
        suc = sum(1 for lab, o in items if lab in P2_SUCCESS or o)
        con = sum(1 for lab, o in items if lab in ("slow", "contracting") and not o)
        return "miss" if con >= 85 else ("hit" if suc >= 84 else "unscored")
    if name == "P3":
        suc = sum(1 for lab in items if lab == "E > 10 H")
        con = sum(1 for lab in items if lab in ("E <= H", "H < E <= 10 H"))
        return "miss" if con >= 10 else ("hit" if suc >= 30 else "unscored")
    raise ValueError(f"not a prediction: {name!r}")


def suite_ok(cases, collected, allowed_skips=ALLOWED_SKIPS):
    """§11-6: no failure, only the frozen skips, every collected node with an outcome."""
    bad_skip = [k_ for k_, s_ in cases.items() if s_ == "skipped" and k_.split("::")[-1] not in allowed_skips]
    failed = [k_ for k_, s_ in cases.items() if s_ == "failed"]
    why = ([f"{len(failed)} failed (first {failed[0]})"] if failed else []) + ([f"unregistered skips {bad_skip[:3]}"] if bad_skip else []) + \
        ([f"{len(cases)} outcomes for {collected} collected nodes"] if len(cases) != int(collected) else [])
    return dict(pass_=not why, why=why)


# ---- the populations (§10-3) ------------------------------------------------------------------------------------------------------------
def verify_sources(src=SRC_E):
    """§13-2: W4b-3e's seals (A3's and A1's runs, the correction record), checked before the reading's trace starts: their file reads are
    the seals' check, not the reading's inputs."""
    return dict(A3=bool(e3.verify_run(src, "A3")["pass_"]), A1=bool(e3.verify_run(src, "A1")["pass_"]),
                correction=bool(e3._verify(src, "seal_SA_correction")["pass_"]))


def populations(src=SRC_E, seals=None):
    """F3, F1 (and A1's head-limited flag apart) from the sealed correction record; C3, C1 from the sealed streams; the seals verified
    first (or their verdicts given, §13-2); the counts asserted; the raw events unique."""
    seals = verify_sources(src) if seals is None else dict(seals)
    corr = e3._load(src, e3._key("SA_correction")) or {}
    fl = corr.get("flags") or {}
    pick = lambda f: dict(attempt_id=f["attempt_id"], k=f["k"], attempt=f["attempt"], depth=f.get("depth"))   # noqa: E731
    F3 = [pick(f) for f in fl.get("A3") or []]
    F1 = [pick(f) for f in fl.get("A1") or [] if (f.get("end") or {}).get("limitation") == "capture"]
    head = [pick(f) for f in fl.get("A1") or [] if (f.get("end") or {}).get("limitation") == "head"]
    C = {a_: controls(os.path.join(src, a_, "iterates.jsonl")) for a_ in ("A3", "A1")}
    uniq = {a_: raw_unique(os.path.join(src, a_, "iterates.jsonl"))["pass_"] for a_ in ("A3", "A1")}
    got = dict(F3=len(F3), F1=len(F1), C3=len(C["A3"]["members"]), C1=len(C["A1"]["members"]))
    ok = bool(all(seals.values()) and got == COUNTS and all(uniq.values()) and C["A3"]["valid"] and C["A1"]["valid"])
    return dict(pass_=ok, seals=seals, counts=got, unique=uniq, F3=F3, F1=F1, A1_head=head, C3=C["A3"]["members"], C1=C["A1"]["members"])


# ==== Part 2 -- the reading of one member; stage A; B; the binding; the CLI ==================================================================
def _evals_of(A, member):
    a_ = A.get((int(member["k"]), int(member["attempt"])))
    if a_ is None or a_["attempt_id"] != member["attempt_id"]:
        return None
    return a_["evals"]


def read_flag(run_dir, A, member, n_sids, cons):
    """One flag: its E series, trend, fixed-segment series, the maximiser's switches, the capture change, the scale and the pond scale at
    its last evaluation, KINSOL per piece."""
    sids, sump, _vmax, area = cons
    ev = _evals_of(A, member)
    if ev is None or not _contiguous(ev):
        return dict(member, read=False, why="evaluations missing or not contiguous")
    pts = [series_point(e_, n_sids) for e_ in ev]
    E = {int(e_["it"]) + 1: p_["E"] for e_, p_ in zip(ev, pts)}
    T = tail(E)
    last = pts[-1]
    seg = last["seg"]
    fixed = dict(signed=[(p_["signed"][seg] if (p_["signed"] is not None and seg is not None) else None) for p_ in pts],
                 R=[(p_["R"][seg] if (p_["R"] is not None and seg is not None) else None) for p_ in pts],
                 T=[(p_["T"][seg] if (p_["T"] is not None and seg is not None) else None) for p_ in pts])
    segs = [p_["seg"] for p_ in pts]
    switches = sum(1 for a, b in zip(segs[:-1], segs[1:]) if a is not None and b is not None and a != b)
    try:
        hv = d3.host_evidence(run_dir, ev[-1])
        cov = d3._coverage(hv)
    except (OSError, KeyError, ValueError) as err:
        hv, cov = None, [repr(err)]
    H = (sum(abs(float(r_["resid_ss"])) for r_ in hv["piece_rows"]) if (hv and not cov and all(_fin(r_.get("resid_ss")) for r_ in hv["piece_rows"]))
         else None)
    sc = scale_label(last["E"], H)
    Rseg = last["R"][seg] if (last["R"] is not None and seg is not None) else None
    cells = sump.get(sids[seg], []) if seg is not None else []
    return dict(member, read=True, n=len(ev), E=[E[i] for i in sorted(E)], r=[p_["r"] for p_ in pts], tail=T, gap_segment=(None if seg is None else sids[seg]),
                fixed=fixed, maximiser=segs, switches=switches, capture_change=(capture_change(ev, seg) if seg is not None else None),
                H=H, H_coverage=cov, scale=sc, R=Rseg, E_over_R=(last["E"] / Rseg if (Rseg is not None and _fin(Rseg) and Rseg != 0 and last["E"] is not None) else None),
                pond=pond_scale(ev[-1], cells, area, last["E"]), kinsol=(kinsol_pieces(hv["piece_rows"]) if hv else None),
                at8=(e3._limitation(ev[7]) if len(ev) >= 8 else None), end=e3._limitation(ev[-1]))


def read_control(A, member, n_sids):
    ev = _evals_of(A, member)
    if ev is None or not _contiguous(ev):
        return dict(member, read=False)
    E = {int(e_["it"]) + 1: series_point(e_, n_sids)["E"] for e_ in ev}
    return dict(member, read=True, report=control_report(E, len(ev)), at8=e3._limitation(ev[7]))


def read_archive(src=SRC_E, seals=None):
    """Stage A's computation: the populations first (no feature when they fail), then every member's reading, the controls, P1-P3."""
    P = populations(src, seals=seals)
    if not P["pass_"]:
        return dict(populations={k_: P[k_] for k_ in ("pass_", "seals", "counts", "unique")}, predictions=dict(P1="unscored", P2="unscored", P3="unscored"))
    out = dict(populations={k_: P[k_] for k_ in ("pass_", "seals", "counts", "unique")})
    for arm, fkey, ckey in (("A3", "F3", "C3"), ("A1", "F1", "C1")):
        sj = os.path.join(src, arm, "iterates.jsonl")
        hd = next((e_ for e_ in e3._events(sj) if e_.get("event") == "header"), {})
        sids = [int(x) for x in (hd.get("sids") or [])]
        cons = d3.construction(ARM_CASE[arm])
        if sids != cons[0] or len(set(sids)) != len(sids):
            raise SystemExit(f"{arm}: the stream's segment order is not the construction's")
        A = e3._attempts(sj)
        out[fkey] = [read_flag(os.path.join(src, arm), A, m_, len(sids), cons) for m_ in P[fkey]]
        out[ckey] = [read_control(A, m_, len(sids)) for m_ in P[ckey]]
        if arm == "A1":
            out["A1_head"] = [read_flag(os.path.join(src, arm), A, m_, len(sids), cons) for m_ in P["A1_head"]]
    lab = lambda x: (x["tail"]["label"], bool(x["tail"]["oscillating"])) if x.get("read") else ("not read", False)   # noqa: E731
    out["predictions"] = dict(P1=score("P1", [lab(x) for x in out["F3"]]), P2=score("P2", [lab(x) for x in out["F1"]]),
                              P3=score("P3", [(x["scale"]["label"] if x.get("read") else "not read") for x in out["F3"]]))
    return out


# ---- records, the binding, B, A ---------------------------------------------------------------------------------------------------------
TESTS = ("tests/test_w4b3f.py",)
RUN_PATH = ("parflow/cases/w4b3f.py",)
_PREREG_FILE = re.compile(r"(^|/)docs/plans/2026-12-13-W4b-3f-capture-tail-prereg\.md$")
_save, _load = dg._save, dg._load


def _key(x):
    return f"W4b3f_{x}"


def _seal_file(out, name, paths):
    sl = c3.seal([], extra=list(paths))
    _save(out, _key(name), sl)
    return sl


def _verify(out, name):
    sl = _load(out, _key(name))
    return c3.seal_verify(sl) if sl else dict(pass_=False, why=[f"no seal {name}"], n=0)


def bound_files(src=SRC_E):
    """The files this package reads, mandatory: W4b-3e's A3 and A1 streams, archives, records and seals, the correction record and its
    seal; the construction's reference series (§13-2)."""
    fs = []
    for a_ in ("A3", "A1"):
        fs += [os.path.join(src, a_, "iterates.jsonl"), os.path.join(src, a_, "coupled.npz"), os.path.join(src, e3._key(a_) + ".json"),
               os.path.join(src, e3._key(f"seal_{a_}") + ".json")]
        lr = os.path.join(src, e3._key(f"launch_{a_}") + ".json")
        fs.append(lr)
    fs += [os.path.join(src, e3._key(x) + ".json") for x in ("SA_correction", "seal_SA_correction")]
    fs += [os.path.join(REPO, "validation", "sanity", "reference_series", "bp1_2s_open.npz")]   # §13-2: v8_open's construction reads it
    return [os.path.realpath(p_) for p_ in fs]


def _test_helpers():
    import ast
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


def _config():
    return dict(TOL=TOL, NEG=NEG, W=(W0, MID, W1), COUNTS=COUNTS, ALLOWED_SKIPS=ALLOWED_SKIPS, P2_SUCCESS=P2_SUCCESS, SRC_E=SRC_E, ARM_CASE=ARM_CASE)


def _config_sha():
    return hashlib.sha256(json.dumps(dg._canon(_config()), sort_keys=True).encode()).hexdigest()


def build_manifest(source_hashes):
    bf = bound_files()
    missing = [p_ for p_ in bf if not os.path.isfile(p_)]
    eg = d3.exe_gate()
    why = ([f"bound files missing {missing[:3]}"] if missing else []) + ([] if eg["pass_"] else [f"the executable: {eg['why']}"])
    return dict(pass_=not why, why=why, source=dict(source_hashes), comparators=z.hash_files([p_ for p_ in bf if p_ not in missing]),
                exe=dict(ref=z.exe_now()), exe_libs=d.exe_libs(), config=dict(sha256=_config_sha()), n_source=len(source_hashes), n_comparators=len(bf))


def manifest_verify(Mf):
    allp = dict(Mf.get("source") or {})
    allp.update(Mf.get("comparators") or {})
    missing = sorted(p_ for p_ in allp if not os.path.isfile(p_))
    now = z.hash_files([p_ for p_ in allp if p_ not in missing])
    changed = sorted(p_ for p_, s_ in now.items() if s_ != allp[p_])
    member = set(bound_files()) == set(Mf.get("comparators") or {})
    why = (["the manifest is empty"] if not allp else []) + ([f"{len(changed)} files changed (first {changed[0]})"] if changed else []) + \
        ([f"{len(missing)} files missing (first {missing[0]})"] if missing else []) + ([] if member else ["the bound files' membership differs"]) + \
        ([] if _config_sha() == (Mf.get("config") or {}).get("sha256") else ["the configuration differs"])
    return dict(pass_=not why, why=why, n=len(allp), at=time.strftime("%Y-%m-%dT%H:%M:%S"))


def provenance():
    p_ = d.provenance()
    p_["driver_sha256"] = z._sha_file(os.path.abspath(__file__))
    p_["run_path_status"] = [x for x in b3.h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    return p_


def require_B(out, stage):
    B = _load(out, _key("B"))
    if B is None or not B.get("all_pass"):
        raise SystemExit(f"{stage} refuses: B has not passed")
    sv = _verify(out, "seal_B")
    if not sv["pass_"]:
        raise SystemExit(f"{stage} refuses: B's seal does not verify")
    v_ = manifest_verify(B["manifest"])
    if not v_["pass_"]:
        raise SystemExit(f"{stage} refuses: the manifest does not verify: {v_['why'][:3]}")
    a_, p_ = B.get("provenance") or {}, provenance()
    for kk in ("run_path_status", "driver_sha256"):
        if a_.get(kk) != p_.get(kk):
            raise SystemExit(f"{stage} refuses: {kk} differs from B's record")
    if a_.get("git_head") != p_.get("git_head"):
        ch = dg.commits_since(a_.get("git_head"), p_.get("git_head"))
        if not all(all(_PREREG_FILE.search(x) for x in c_) for c_ in ch):
            raise SystemExit(f"{stage} refuses: the commits since B change {[x for c_ in ch for x in c_][:5]}")
    return dict(pass_=True, n=v_["n"], at=v_["at"], git_head=p_.get("git_head"))


def collected_count(stdout):
    """§13-1: pytest's --collect-only -q output as node ids (one per line) or as per-file counts ('path.py: N'); 0 when neither."""
    lines = stdout.splitlines()
    ids = [x for x in lines if "::" in x]
    if ids:
        return len(ids)
    return sum(int(mm.group(1)) for mm in (re.match(r"^\S+\.py: (\d+)$", x.strip()) for x in lines) if mm)


def collected_files(stdout):
    """§13-1: the test files named in the same output, in either format (the batches' list)."""
    files = set()
    for x in stdout.splitlines():
        x = x.strip()
        mm = re.match(r"^(\S+\.py): \d+$", x)
        if "::" in x:
            files.add(x.split("::")[0])
        elif mm:
            files.add(mm.group(1))
    return sorted(files)


def _collected(cmd_base, cwd, args):
    import subprocess
    p_ = subprocess.run(cmd_base + ["--collect-only", "-q"] + list(args), cwd=cwd, capture_output=True, text=True)
    return collected_count(p_.stdout), collected_files(p_.stdout)


def stage_B(out, deviation=None, log=print):
    """The executable guard first; the package tests, the full network suite (unbatched with >= 100 GiB free, else one batch per test file
    with the node assertion) and the cases suite, each with its archive-local temporary directory removed after its record; the frozen
    skips and every collected node's outcome; the source closure frozen; the manifest with the bound W4b-3e files; B sealed."""
    import subprocess
    import xml.etree.ElementTree as ET
    if _load(out, _key("B")) is not None:
        raise SystemExit("B exists (written once)")
    eg = d3.exe_gate()
    if not eg["pass_"]:
        raise SystemExit(f"B refuses before the suites: the executable is not found and hashed: {eg['why']} (set PARFLOW_DIR)")
    pw = d.power_gate(deviation, log)
    os.makedirs(out, exist_ok=True)
    t0 = time.perf_counter()
    _config()
    src0 = z.hash_files(source_files())
    prov = provenance()
    net_dir = os.path.join(REPO, "network")
    py = [sys.executable, "-m", "pytest", "-p", "no:cacheprovider"]

    def run(key_, cwd, args):
        xml = os.path.join(out, f"B_{key_}_junit.xml")
        cmd, tmp = c3.pytest_cmd(out, key_, args, xml)
        p_ = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        c3.remove_basetemp(tmp, out)
        return p_.returncode, cases, p_.stdout.splitlines()[-3:]
    res = {}
    for key_, cwd, args, allowed in (("P", net_dir, list(TESTS), ()), ("cases", HERE, ["."], ())):
        coll, _files = _collected(py, cwd, args)
        rc, cases, tail_ = run(key_, cwd, args)
        res[key_] = dict(returncode=rc, collected=coll, outcomes=len(cases), check=suite_ok(cases, coll, allowed), tail=tail_)
        log(f"  B {key_}: {res[key_]['check']}; rc {rc}")
    nargs = ["tests"] + [f"--ignore={t_}" for t_ in TESTS]
    coll, files = _collected(py, net_dir, nargs)
    free = d.free_gb(out)
    if free >= 100 * 1.073741824:
        rc, cases, tail_ = run("network", net_dir, nargs)
        rcs, batches = [rc], 1
    else:
        cases, rcs = {}, []
        for i, f in enumerate(files):
            rc, cs, tail_ = run(f"network_{i:03d}", net_dir, [f])
            cases.update(cs)
            rcs.append(rc)
        batches = len(files)
    res["network"] = dict(returncode=max(rcs), collected=coll, outcomes=len(cases), batches=batches, free_gb=free,
                          check=suite_ok(cases, coll, ALLOWED_SKIPS))
    log(f"  B network: {res['network']['check']}; batches {batches}")
    tests_pass = bool(all(v_["check"]["pass_"] and v_["returncode"] == 0 for v_ in res.values()) and res["P"]["outcomes"])
    src1 = z.hash_files(list(src0))
    frozen = dict(pass_=src0 == src1, changed=sorted(p_ for p_ in src0 if src0[p_] != src1.get(p_))[:20], n=len(src0))
    mf, err = None, None
    try:
        mf = build_manifest(src0)
        dirty = [x for x in b3.h._git("status", "--porcelain", "--", *[os.path.relpath(p_, REPO) for p_ in mf["source"]]).splitlines() if x.strip()]
        mf["dirty"] = dirty
        if dirty:
            mf["pass_"], mf["why"] = False, mf["why"] + [f"the source closure is not clean in git: {dirty[:5]}"]
    except Exception as e_:                                        # noqa: BLE001 -- recorded: B fails
        err = repr(e_)
    ok = bool(tests_pass and frozen["pass_"] and mf and mf.get("pass_"))
    _save(out, _key("B"), dict(prereg=PREREG, power=pw, power_end=d.power(), provenance=prov, results=res, tests_pass=tests_pass, source_frozen=frozen,
                               manifest=mf, manifest_error=err, exe_gate=eg, wall_s=time.perf_counter() - t0, all_pass=ok))
    _seal_file(out, "seal_B", [os.path.join(out, _key("B") + ".json")])
    log(f"  B: tests {tests_pass}; frozen {frozen['pass_']}; manifest {(mf or {}).get('pass_')}; all pass {ok}")


def stage_A(out, log=print):
    """The reading, written once and sealed: the populations, every member, the controls, P1-P3; the traced inputs asserted against B's
    frozen manifest before anything is saved."""
    if _load(out, _key("A")) is not None:
        raise SystemExit("A exists (written once)")
    mv = require_B(out, "A")
    t0 = time.perf_counter()
    seals = verify_sources(SRC_E)                                  # §13-2: before the trace
    if not all(seals.values()):
        raise SystemExit(f"A refuses before the reading: W4b-3e's seals {seals}")
    with b3.traced_inputs() as seen:
        R_ = read_archive(SRC_E, seals=seals)
    dig = dg.digests_strict(seen)
    tr = e3.assert_traced(dig, (_load(out, _key("B")) or {}).get("manifest") or {}, out)
    v_ = manifest_verify((_load(out, _key("B")) or {}).get("manifest") or {})
    if not v_["pass_"]:
        raise SystemExit(f"A: the exit check failed, nothing saved: {v_['why'][:3]}")
    _save(out, _key("A"), dict(prereg=PREREG, **R_, seals_before=seals, traced=tr, manifest_check=mv, manifest_end=v_, inputs=dig, provenance=provenance(),
                               wall_s=time.perf_counter() - t0))
    _seal_file(out, "seal_A", [os.path.join(out, _key("A") + ".json")])
    log(f"  A: populations {R_['populations']}; " + "; ".join(f"{k_} {x}" for k_, x in R_["predictions"].items()))


STAGES = dict(B=stage_B, A=stage_A)


def main():
    ap = argparse.ArgumentParser(description="W4b-3f: the capture residual's tail under G4, archive only (prereg " + PREREG + ")")
    ap.add_argument("--stage", required=True, choices=sorted(STAGES))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None)
    a_ = ap.parse_args()
    log = lambda m_: print(m_, flush=True)                          # noqa: E731
    if a_.stage == "B":
        return stage_B(a_.out, deviation=a_.battery_deviation, log=log)
    return stage_A(a_.out, log=log)


if __name__ == "__main__":
    main()
