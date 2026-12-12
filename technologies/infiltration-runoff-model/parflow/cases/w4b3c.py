"""W4b-3c -- the depth-2 flags under G3, archive first (prereg docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md, amended §11 and §12).

Stage A reads attempt 3's archive (`~/parflow-runs/w4b3b_a3/`) along the refinement lineages that end in flagged quarters: each attempt's
evaluations, its normalized residual R = max(r, c / 1e-7 m^3), the descriptive scaling over the depths (rho_w, the worse transition) and,
apart from it, the projection used for replay selection (M, sigma, d*). The native identity gate N-I and the conditional replays (B0, B-tile)
follow stage A's committed record. Part 1 (this section): the stage A readers and the archive-structure functions."""
import glob
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import w4b3 as b3                                                  # noqa: E402  (G2r, the constructions, the screen readers)
import w4b3b as bb                                                 # noqa: E402  (G3's call, the name map, the evidence contract)
import w4b3diag as dg                                              # noqa: E402  (the checkpoint loader, the staging, the strict digests)

w = b3.w
ph = b3.ph

PREREG = "docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md"
SRC = os.path.expanduser("~/parflow-runs/w4b3b_a3")                # attempt 3, read only
OUT = os.path.expanduser("~/parflow-runs/w4b3c")
ARM_CASE = dict(A1="v8_open", A2="rc_loam_dry", A3="rc_clay_dry")
CAP_TOL = 1e-7                                                     # M47's capture tolerance [m^3]
LS, NS = 0.6, 0.95                                                 # §11-5: the descriptive readings' conventions
DEPTHS = (3, 4)                                                    # §11-5: the replayable projected depths
EIGHT = 8                                                          # G3's max_iter
# §11-1: root -> (zero-based chunk index k, start checkpoint c{k+1}, end of the committed tiling, cut by the run's stop)
ROOTS = dict(A1={18: (17, "c0018.npz", "c0022.npz", False), 42: (33, "c0034.npz", "c0038.npz", False), 49: (37, "c0038.npz", "c0039.npz", True)},
             A3={102: (96, "c0097.npz", "c0100.npz", False), 108: (100, "c0101.npz", "c0104.npz", False), 114: (104, "c0105.npz", "c0108.npz", True)})
NI_ROOTS = (("A3", 102), ("A1", 18))                               # §12-5: the native identity gate
G3_CK_KEYS = frozenset(("t", "V", "removed_prev", "q_hat", "q_prev", "overflow_rate", "exch_rate", "subs", "dry", "host", "host_k", "dw_E",
                        "handoff", "carry", "drain_pieces", "drain_mode", "refine_meta"))
_RUNK = re.compile(r"^c(\d{4})(?:r(\d+))?p\d+a\d+")


# ---- the stream: attempts, terminal events, lineages, paths (§2, §11-7) ----------------------------------------------------------------------
def events_of(path):
    """The stream's events in order (a cut last line refuses: stage A reads complete streams only)."""
    return [json.loads(x) for x in open(path).read().splitlines() if x.strip()]


def attempts_of(events):
    """Every attempt (by `attempt_id`) with its evaluations in order (updates applied), its terminal events, its commit flag, its accepted
    evaluation. `terminals` counts its terminal events (G-A requires exactly one)."""
    A, idx, accepts, commits, discards = {}, {}, {}, {}, {}
    for e_ in events:
        kind = e_.get("event")
        if kind == "iterate":
            r_ = dict(e_["rec"])
            aid = r_.get("attempt_id")
            if aid is None:
                continue
            a_ = A.setdefault(aid, dict(id=aid, k=r_["k"], ordinal=r_["attempt"], depth=r_.get("depth"), parent=r_.get("parent"), t=r_.get("t"),
                                        dt=r_.get("dt"), evals=[], terminal=None, terminals=0, flagged=None, accepted=None))
            idx[(r_["k"], r_["attempt"], r_["it"])] = (aid, len(a_["evals"]))
            a_["evals"].append(r_)
        elif kind == "update":
            key_ = (e_["k"], e_["attempt"], e_["it"])
            if key_ in idx:
                aid, j = idx[key_]
                A[aid]["evals"][j].update(e_["fields"])
        elif kind == "accept":
            accepts[(e_["k"], e_["attempt"])] = e_["it"]
            key_ = (e_["k"], e_["attempt"], e_["it"])
            if key_ in idx:                                       # as the ladder's reader: the accepted evaluation is retained
                aid, j = idx[key_]
                A[aid]["evals"][j]["retained"] = True
        elif kind == "chunk_commit" and e_.get("attempt_id") is not None:
            commits.setdefault(e_["attempt_id"], []).append(e_)
        elif kind == "attempt_discard" and e_.get("attempt_id") is not None:
            discards.setdefault(e_["attempt_id"], []).append(e_)
    for aid, a_ in A.items():
        a_["evals"].sort(key=lambda r_: int(r_["it"]))
        nc, nd = len(commits.get(aid, [])), len(discards.get(aid, []))
        a_["terminals"] = nc + nd
        a_["terminal"] = "commit" if (nc and not nd) else ("discard" if (nd and not nc) else (None if not (nc or nd) else "both"))
        if nc:
            a_["flagged"] = bool(commits[aid][-1].get("flagged"))
        a_["accepted"] = accepts.get((a_["k"], a_["ordinal"]))
    return A


def lineages(A):
    """Each refined depth-0 attempt (a root) with its descendants' children lists, the children in time order."""
    children = {}
    for aid, a_ in A.items():
        if a_["parent"] is not None:
            children.setdefault(a_["parent"], []).append(aid)
    for p_ in children:
        children[p_].sort(key=lambda i: (A[i]["t"], i))
    out = {}
    for r_ in sorted(aid for aid, a_ in A.items() if a_["depth"] == 0 and aid in children):
        sub, stack = {}, [r_]
        while stack:
            x = stack.pop()
            if x in children:
                sub[x] = list(children[x])
                stack.extend(children[x])
        out[r_] = dict(root=r_, children=dict(sorted(sub.items())))
    return out


def paths(L, A):
    """The maximal root-to-leaf paths, in time order."""
    out = []

    def walk(x, acc):
        ch = L["children"].get(x, [])
        if not ch:
            out.append(acc + [x])
            return
        for c_ in ch:
            walk(c_, acc + [x])
    walk(L["root"], [])
    return out


def flagged_paths(L, A):
    return [p_ for p_ in paths(L, A) if A[p_[-1]]["terminal"] == "commit" and A[p_[-1]]["flagged"]]


# ---- the features (§3 A-1, A-2; §11-6; §12-2) ---------------------------------------------------------------------------------------------
def _fin(*xs):
    return all(isinstance(x, (int, float)) and math.isfinite(float(x)) for x in xs)


def R_of(rec):
    """R = max(r, c / 1e-7 m^3); NaN when either part is missing or not finite."""
    r_ = rec.get("resid_max")
    c_ = (rec.get("m47") or {}).get("cap_resid_m3")
    if r_ is None or c_ is None or not _fin(r_, c_):
        return float("nan")
    return max(float(r_), float(c_) / CAP_TOL)


def _median4(xs):
    t_ = xs[-4:]
    return float(np.median(t_)) if t_ and _fin(*t_) else float("nan")


def _max4(xs):
    t_ = xs[-4:]
    return float(max(t_)) if t_ and _fin(*t_) else float("nan")


def head_component(rec, names):
    """§12-2: the terminal head limiter's index in the stream's `names` vector."""
    nm = rec.get("limiting")
    return names.index(nm) if (names and nm in names) else None


def capture_component(rec):
    """§12-2: the segment with the largest |delivered - target| in M47's per-segment arrays (a tie: the lowest index)."""
    m = rec.get("m47") or {}
    dl, tg = m.get("delivered_m3"), m.get("target_m3")
    if not dl or not tg or len(dl) != len(tg):
        return None
    g_ = [abs(float(x) - float(y)) for x, y in zip(dl, tg)]
    return int(min(range(len(g_)), key=lambda i: (-g_[i], i)))


def attempt_summary(a_, names=None):
    """§3 A-2 with §11-6: the terminal evaluation's r, c, R and status; X (median of the last four R), M (their maximum); q (the median of the
    last three ratios R_{i+1} / R_i) and the increases among them; both limiters; the signed head and capture trajectories with the
    component held fixed."""
    ev = a_["evals"]
    rs = [R_of(e_) for e_ in ev]
    term = ev[-1] if ev else {}
    r_t, c_t = term.get("resid_max"), (term.get("m47") or {}).get("cap_resid_m3")
    R_t = rs[-1] if rs else float("nan")
    if not _fin(R_t):
        status = "not read"
    elif R_t <= 1.0:
        status = "converged"
    else:
        status = "head-limited" if float(r_t) > 1.0 else "capture-limited"
    ratios = []
    for i in range(max(0, len(rs) - 4), len(rs) - 1):
        ratios.append(rs[i + 1] / rs[i] if (_fin(rs[i], rs[i + 1]) and rs[i] > 0) else float("nan"))
    q = float(np.median(ratios)) if (len(ratios) == 3 and _fin(*ratios)) else None
    hc, cc = head_component(term, names), capture_component(term)
    head_sig = [float(e_["resid_raw_m"][hc]) for e_ in ev] if (hc is not None and all("resid_raw_m" in e_ for e_ in ev)) else None
    cap_sig = ([float(e_["m47"]["delivered_m3"][cc]) - float(e_["m47"]["target_m3"][cc]) for e_ in ev]
               if (cc is not None and all((e_.get("m47") or {}).get("delivered_m3") for e_ in ev)) else None)
    return dict(id=a_["id"], depth=a_["depth"], t=a_["t"], dt=a_["dt"], n=len(ev), terminal=a_["terminal"], flagged=a_["flagged"],
                r=r_t, c=c_t, R=R_t, status=status, X=_median4(rs), M=_max4(rs), q=q, increases=sum(1 for x in ratios if _fin(x) and x > 1.0),
                head_limiter=term.get("limiting"), m47_limiter=(term.get("m47") or {}).get("limiting"), head_component=hc,
                capture_component=cc, head_signed=head_sig, capture_signed=cap_sig, R_all=rs)


# ---- the descriptive scaling and the projection (§11-5, §11-6, §12-6) -----------------------------------------------------------------------
def scaling(path, A):
    """§11-5: X along the path; rho1, rho2 and rho_w = max(rho1, rho2) (the child does not cancel); the conventional reading."""
    X = [attempt_summary(A[i])["X"] for i in path]
    if len(X) != 3 or not _fin(*X) or X[0] <= 0 or X[1] <= 0:
        return dict(X=X, rho1=None, rho2=None, rho_w=None, reading="not read")
    r1, r2 = X[1] / X[0], X[2] / X[1]
    rw = max(r1, r2)
    reading = "length-scaling" if rw <= LS else ("weakly scaling" if rw < NS else "not scaling")
    return dict(X=X, rho1=r1, rho2=r2, rho_w=rw, reading=reading)


def family_ratios(path, A):
    """§11-6, §12-6: rho1 and rho2 for the head residual r and the capture c apart; an undefined ratio is reported as such."""
    def ratio(a_, b_):
        return b_ / a_ if (_fin(a_, b_) and a_ > 0) else "undefined"
    out = {}
    for fam, f_ in (("head", lambda e_: e_.get("resid_max")), ("capture", lambda e_: (e_.get("m47") or {}).get("cap_resid_m3"))):
        xs = []
        for i in path:
            v_ = [f_(e_) for e_ in A[i]["evals"]]
            xs.append(_median4([float(x) if x is not None else float("nan") for x in v_]))
        out[fam] = dict(X=xs, rho1=ratio(xs[0], xs[1]) if len(xs) > 1 else "undefined", rho2=ratio(xs[1], xs[2]) if len(xs) > 2 else "undefined")
    return out


def edge_kind(parent, child):
    """§11-6: a first child starts from its parent's state; a later child or quarter starts after an earlier commit."""
    return "shared start" if child["t"] == parent["t"] else "later start"


def projection(path, A):
    """§11-5, §12-6: M (the maximum of R over the last four evaluations) along the path, sigma = max(sigma1, sigma2), and d* = 2 +
    ceil(ln(1 / M(quarter)) / ln sigma) when sigma < 1 and M(quarter) > 1; otherwise 'unsupported'. A flagged quarter whose terminal R <= 1
    is a consistency failure."""
    S = [attempt_summary(A[i]) for i in path]
    M = [s_["M"] for s_ in S]
    out = dict(M=M, sigma1=None, sigma2=None, sigma=None, d_star=None, why=None)
    leaf = S[-1]
    if leaf["flagged"] and _fin(leaf["R"]) and leaf["R"] <= 1.0:
        return dict(out, why="consistency")
    if len(M) != 3 or not _fin(*M) or M[0] <= 0 or M[1] <= 0:
        return dict(out, why="unsupported")
    s1, s2 = M[1] / M[0], M[2] / M[1]
    sg = max(s1, s2)
    out.update(sigma1=s1, sigma2=s2, sigma=sg)
    if not (sg < 1.0 and M[2] > 1.0):
        return dict(out, why="unsupported")
    return dict(out, d_star=int(2 + math.ceil(math.log(1.0 / M[2]) / math.log(sg))), why="projected")


def eligibility(dmap):
    """§11-5: eligible when a flagged path projects d* in {3, 4}; replayed once at the largest qualifying d*."""
    q = [p_ for p_, d_ in dmap.items() if d_ in DEPTHS]
    return dict(eligible=bool(q), depth=(max(dmap[p_] for p_ in q) if q else None), qualifying=q)


# ---- G-A (§11-7) ----------------------------------------------------------------------------------------------------------------------------
REQ_GA = ("it", "k", "attempt", "t", "dt", "resid_max", "limiting")      # W4b-3d (j): the fields the readers read
REQ_GA_NESTED = (("m47", "cap_resid_m3"), ("host", "run_name"))


def _ancestors(A, aid):
    out, x = set(), A.get(aid)
    while x is not None and x["parent"] is not None:
        out.add(x["parent"])
        x = A.get(x["parent"])
    return out


def ga_gate(L, A, cut=False, required=REQ_GA, nested=REQ_GA_NESTED):
    """§11-7: unique attempts with valid depth and parent links; contiguous evaluations from 0; exactly one terminal event, a discard for a
    refined attempt and a commit for a leaf; eight evaluations for every discarded refined attempt and every committed flagged one; an
    acceptance for a converged commit; each refined attempt tiled by its children as refine_split gives (first child, extra unit). A cut
    lineage may lack the attempts after its last run, never mis-tile the present ones. W4b-3d (j): every evaluation holds the fields the
    readers read; a flagged commit ends above R = 1 and a converged commit's accepted evaluation is at most 1; a cut lineage lacks only the
    second children of the last committed attempt's ancestors (its trailing remainder)."""
    from pids_network.sidecar.coupler import refine_split
    why = []
    ids = [L["root"]] + [c_ for ch in L["children"].values() for c_ in ch]
    if len(ids) != len(set(ids)):
        why.append("duplicate attempt ids")
    com = [A[i] for i in ids if i in A and A[i]["terminal"] == "commit"]
    tail = _ancestors(A, max(com, key=lambda a_: a_["t"])["id"]) if com else set()
    for aid in ids:
        a_ = A.get(aid)
        if a_ is None:
            why.append(f"{aid}: missing")
            continue
        miss = sorted({f for e_ in a_["evals"] for f in required if f not in e_} |
                      {f"{a}.{b}" for e_ in a_["evals"] for a, b in nested if b not in (e_.get(a) or {})})
        if miss:
            why.append(f"{aid}: missing fields {miss[:6]}")
        its = [int(e_["it"]) for e_ in a_["evals"] if "it" in e_]
        if not its or its != list(range(len(its))):
            why.append(f"{aid}: evaluations {its[:10]}")
        if a_["terminal"] == "commit" and a_["evals"] and not miss:
            if a_["flagged"] and not (_fin(R_of(a_["evals"][-1])) and R_of(a_["evals"][-1]) > 1.0):
                why.append(f"{aid}: flagged with a terminal R of {R_of(a_['evals'][-1])}")
            if not a_["flagged"] and a_["accepted"] is not None:
                acc = [e_ for e_ in a_["evals"] if int(e_["it"]) == int(a_["accepted"])]
                if not acc or not (_fin(R_of(acc[0])) and R_of(acc[0]) <= 1.0):
                    why.append(f"{aid}: converged with an accepted R of {R_of(acc[0]) if acc else None}")
        if a_["terminals"] != 1:
            why.append(f"{aid}: {a_['terminals']} terminal events")
        refined = aid in L["children"]
        if refined and a_["terminal"] != "discard":
            why.append(f"{aid}: refined but {a_['terminal']}")
        if not refined and a_["terminal"] != "commit":
            why.append(f"{aid}: a leaf but {a_['terminal']}")
        if (refined or (a_["terminal"] == "commit" and a_["flagged"])) and len(a_["evals"]) != EIGHT:
            why.append(f"{aid}: {len(a_['evals'])} evaluations")
        if a_["terminal"] == "commit" and not a_["flagged"] and a_["accepted"] is None:
            why.append(f"{aid}: a converged commit without its acceptance")
        if aid == L["root"]:
            if a_["depth"] != 0 or a_["parent"] is not None:
                why.append(f"{aid}: a root at depth {a_['depth']} with parent {a_['parent']}")
        for c_ in L["children"].get(aid, []):
            ch_ = A.get(c_)
            if ch_ is not None and (ch_["parent"] != aid or ch_["depth"] != a_["depth"] + 1):
                why.append(f"{c_}: parent {ch_['parent']} depth {ch_['depth']} under {aid}")
        if refined:
            halves = refine_split(float(a_["dt"]), quantized=True, drain_pieces=2, dt_h_min=0.0)
            ch = [A[c_] for c_ in L["children"][aid] if c_ in A]
            want = [] if halves is None else [(float(a_["t"]), halves[0]), (float(a_["t"]) + halves[0], halves[1])]
            if halves is None or len(ch) > 2 or (len(ch) < 2 and not (cut and aid in tail)) or not ch:
                why.append(f"{aid}: {len(ch)} children for its split {halves}")
            for x, (t0, L_) in zip(ch, want):
                if abs(float(x["t"]) - t0) > 1e-12 or abs(float(x["dt"]) - L_) > 1e-12:
                    why.append(f"{x['id']}: t {x['t']} dt {x['dt']} against {t0}, {L_}")
    return dict(pass_=not why, why=why[:20], n=len(ids))


# ---- the frozen scoring (§11-11) ------------------------------------------------------------------------------------------------------------
def score(name, inp):
    """A demonstrated failure first (miss), then a hit, otherwise unscored."""
    if name == "P1":
        xs = list(inp.get("statuses") or [])
        return "miss" if any(x not in (None, "not read") and x != "capture-limited" for x in xs) else (
            "hit" if len(xs) == 7 and all(x == "capture-limited" for x in xs) else "unscored")
    if name == "P2":
        xs = list(inp.get("items") or [])
        ok = lambda it: it[0] == "head-limited" and str(it[1]).startswith("far:") and it[2] == "channel"   # noqa: E731
        read = [x for x in xs if x is not None and x[0] != "not read"]
        return "miss" if any(not ok(x) for x in read) else ("hit" if len(xs) == 5 and len(read) == 5 else "unscored")
    if name in ("P3", "P4"):
        want = "length-scaling" if name == "P3" else "not scaling"
        xs = list(inp.get("readings") or [])
        return "miss" if any(x not in (None, "not read") and x != want for x in xs) else (
            "hit" if xs and all(x == want for x in xs) else "unscored")
    if name == "P5":
        xs = list(inp.get("outcomes") or [])
        if any(x == "not resolved at d*" for x in xs):
            return "miss"
        return "hit" if xs and all(x == "resolved at d*" for x in xs) else "unscored"
    raise ValueError(f"not a prediction: {name!r}")


# ---- the archive's structure (§11-1, §11-2, §11-7, §11-8) -----------------------------------------------------------------------------------
def _seg_kinds(case):
    sp, net, ss, info = b3._constructed(case)
    return {int(s_.sid): s_.kind for s_ in net.segments}


def population_manifest(src=SRC):
    """§11-7: the flagged roots and their flagged paths, the resolved roots, the unrefined controls (the last committed depth-0 attempt that
    starts before each flagged root, by its chunk index k)."""
    man = dict(flagged_roots={}, flagged_paths={}, resolved_roots={}, unrefined_controls={})
    for arm in ("A1", "A2", "A3"):
        A = attempts_of(events_of(os.path.join(src, arm, "iterates.jsonl")))
        Ls = lineages(A)
        fl = {r_: L for r_, L in Ls.items() if flagged_paths(L, A)}
        if fl:
            man["flagged_roots"][arm] = sorted(fl)
            man["flagged_paths"][arm] = {r_: flagged_paths(L, A) for r_, L in fl.items()}
            d0 = sorted((a_ for a_ in A.values() if a_["depth"] == 0 and a_["terminal"] == "commit"), key=lambda a_: a_["t"])
            man["unrefined_controls"][arm] = {r_: [a_["k"] for a_ in d0 if a_["t"] < A[r_]["t"]][-1] for r_ in sorted(fl)}
        man["resolved_roots"][arm] = sorted(r_ for r_ in Ls if r_ not in fl)
    return man


def _host_chunk(rec):
    mm = _RUNK.match(str((rec.get("host") or {}).get("run_name", "")))
    return (int(mm.group(1)), int(mm.group(2) or 0)) if mm else None


def start_validate(src, arm, root):
    """§11-1: the start checkpoint c{k+1} -- its time is the root's, its host chunk is the root's, its keys are a G3 checkpoint's with
    M47's handoff and M49's two-piece refresh, its queue is empty, its cursor is 0 (attempt 3 ran on the adaptive rule) and its next id is
    the root."""
    k, start, end, cut = ROOTS[arm][root]
    A = attempts_of(events_of(os.path.join(src, arm, "iterates.jsonl")))
    ck = dg.dd.load_ck(os.path.join(src, arm, "checkpoints", start))
    why = []
    a_ = A.get(root)
    if a_ is None or a_["k"] != k:
        why.append(f"root {root} at k {None if a_ is None else a_['k']} (want {k})")
    else:
        hc = _host_chunk(a_["evals"][0])
        if ck.get("t") != a_["t"]:
            why.append(f"t {ck.get('t')!r} against {a_['t']!r}")
        if hc is None or ck.get("host_k") != hc[0]:
            why.append(f"host chunk {ck.get('host_k')!r} against {hc}")
    if set(ck) != set(G3_CK_KEYS):
        why.append(f"keys {sorted(set(ck) ^ set(G3_CK_KEYS))}")
    if ck.get("handoff") != "same" or ck.get("drain_pieces") != 2 or ck.get("drain_mode") != "refresh":
        why.append("tags")
    rm = ck.get("refine_meta") or {}
    if rm.get("queue") != [] or rm.get("cursor") != 0 or rm.get("next_id") != root:
        why.append(f"refine_meta {dict((x, rm.get(x)) for x in ('queue', 'cursor', 'next_id'))}")
    return dict(pass_=not why, why=why, checkpoint=start)


def committed_offsets(L, A):
    """§11-2, §12-1: per committed attempt of the lineage (in time order), the restores in its host chunk before its first evaluation --
    the evaluations of the lineage's discarded attempts in the same host chunk -- verified against the restore index in its run name."""
    ids = [L["root"]] + [c_ for ch in L["children"].values() for c_ in ch]
    disc = [A[i] for i in ids if A[i]["terminal"] == "discard"]
    out = []
    for c_ in sorted((A[i] for i in ids if A[i]["terminal"] == "commit"), key=lambda a_: a_["t"]):
        hc = _host_chunk(c_["evals"][0])
        off = sum(len(x["evals"]) for x in disc if _host_chunk(x["evals"][0])[0] == hc[0] and x["t"] <= c_["t"])
        if off != hc[1]:
            raise ValueError(f"attempt {c_['id']}: offset {off} against its run name's restore index {hc[1]}")
        out.append(off)
    return out


def launch_join(arm_dir):
    """§11-8: every launch in the host's work log owned by exactly one evaluation (its host chunk and restore index), and the work log's
    names equal to the native deck inventory."""
    A = attempts_of(events_of(os.path.join(arm_dir, "iterates.jsonl")))
    own = {}
    for a_ in A.values():
        for e_ in a_["evals"]:
            hc = _host_chunk(e_)
            if hc is not None:
                own.setdefault(hc, set()).add(a_["id"])
    z_ = np.load(os.path.join(arm_dir, "coupled.npz"), allow_pickle=True)
    wl = json.loads(str(z_["host_work_log"]))
    unowned, amb, per = [], [], {}
    for x in wl:
        mm = _RUNK.match(x["name"])
        o_ = own.get((int(mm.group(1)), int(mm.group(2) or 0))) if mm else None
        if not o_:
            unowned.append(x["name"])
        elif len(o_) > 1:
            amb.append(x["name"])
        else:
            per.setdefault(next(iter(o_)), []).append(x["name"])
    decks = {os.path.basename(p_)[:-len(".pfidb")] for p_ in glob.glob(os.path.join(arm_dir, "c*.pfidb"))}
    inv = decks == {x["name"] for x in wl}
    return dict(pass_=bool(wl and not unowned and not amb and inv), unowned=unowned[:20], ambiguous=amb[:20], inventory_equal=inv,
                n=len(wl), owners=len(per), why=([] if inv else [f"decks only {sorted(decks - {x['name'] for x in wl})[:5]}",
                                                               f"log only {sorted({x['name'] for x in wl} - decks)[:5]}"]))


# ==== Part 2 -- stage B's helpers (§4, §11-1 to §11-4, §11-9, §11-10, §12-1, §12-3, §12-5) and B's temporary directory (carry-forward (i)) ======
DT_H_MIN = 1e-4                                                    # the coupler's refinement floor under G3's call (its default)
LIN_I = ("depth", "parent", "attempt_id", "disposition")
STATE_SERIES = ("times", "V_seg", "seg_carry")                     # §12-3: at boundaries, the interval's start included
CHUNK_SERIES = ("seg_delivered", "seg_capture", "exchange_rate", "fb_flag", "fb_resid", "fb_iters", "outlet_vol", "network_inflow", "pond_sump")
M40_SERIES = ("m40_booked", "m40_proposal")                        # §11-9: by their own chunk index; the refine columns apart


def g3flag_kw(case):
    """§4: G3's call with `on_limit` 'flag' and no `max_refine`; every other setting G3's (the abort rung on)."""
    kw = bb.g3r_kw(case, "L1")
    fb = {k_: x for k_, x in dict(kw["feedback"]).items() if k_ != "max_refine"}
    fb["on_limit"] = "flag"
    kw["feedback"] = fb
    return kw


def tile_schedule(L, depth, dt_h_min=DT_H_MIN, drain_pieces=2):
    """§11-10: the interval split recursively by refine_split (base units, the first child takes the extra unit) to `depth`; a split below
    the floor or below drain_pieces units refuses."""
    from pids_network.sidecar.coupler import refine_split
    leaves = [float(L)]
    for _d in range(int(depth)):
        nxt = []
        for x in leaves:
            h_ = refine_split(x, quantized=True, drain_pieces=drain_pieces, dt_h_min=dt_h_min)
            if h_ is None:
                raise ValueError(f"§11-10: {x!r} d cannot be split (floor {dt_h_min}, {drain_pieces} base units)")
            nxt.extend(h_)
        leaves = nxt
    return leaves


def committed_tiling(L, A):
    """§4 B0: the lineage's committed attempts in time order with their recorded lengths."""
    ids = [L["root"]] + [c_ for ch in L["children"].values() for c_ in ch]
    com = sorted((A[i] for i in ids if A[i]["terminal"] == "commit"), key=lambda a_: a_["t"])
    return [dict(id=a_["id"], k=a_["k"], t=a_["t"], dt=a_["dt"], ordinal=a_["ordinal"]) for a_ in com]


def ordinals_valid(L, A):
    """§12-1: each attempt's archived ordinal equals its index among the lineage's attempts in the same chunk (by id)."""
    ids = [L["root"]] + [c_ for ch in L["children"].values() for c_ in ch]
    byk, why = {}, []
    for i in sorted(ids):
        byk.setdefault(A[i]["k"], []).append(i)
    for k_, xs in byk.items():
        for j, i in enumerate(xs):
            if A[i]["ordinal"] != j or any(int(e_["attempt"]) != j for e_ in A[i]["evals"]):
                why.append(f"{i}: ordinal {A[i]['ordinal']} (want {j} in chunk {k_})")
    return dict(pass_=not why, why=why)


def _map_any(x, mp):
    if isinstance(x, str):
        return bb._safe(mp, x)
    if isinstance(x, list):
        return [_map_any(y, mp) for y in x]
    if isinstance(x, tuple):
        return tuple(_map_any(y, mp) for y in x)
    if isinstance(x, dict):
        return {k_: _map_any(y, mp) for k_, y in x.items()}
    return x


def records_equal_I(rep, arch, offsets):
    """§11-9, §12-1: every committed evaluation, the archive's lineage validated then stripped; only the chunk index (the replay's local j),
    the ordinal (the replay's 0) and the run names (the per-host-chunk offsets) are mapped; `host.rejected` is compared raw."""
    mp = bb.name_map(dict(offsets))
    why = []
    for j, a_ in enumerate(arch):
        old = sorted(a_["evals"], key=lambda r_: int(r_["it"]))
        new = sorted((r_ for r_ in rep if int(r_["k"]) == j), key=lambda r_: int(r_["it"]))
        if len(new) != len(old) or not old:
            why.append(f"{a_['id']}: {len(new)} evaluations against {len(old)}")
        for x, y in zip(new, old):
            if y.get("attempt_id") != a_["id"] or int(y["attempt"]) != int(a_["ordinal"]) or int(x["attempt"]) != 0:
                why.append(f"{a_['id']} it {y['it']}: lineage or ordinal")
            xx = {f: v_ for f, v_ in x.items() if f not in ("k", "attempt")}
            yy = {f: v_ for f, v_ in y.items() if f not in ("k", "attempt") + LIN_I}
            h_ = dict(yy.get("host") or {})
            if "run_name" in h_:
                try:
                    h_["run_name"] = mp(h_["run_name"])
                except ValueError as err:
                    why.append(f"{a_['id']} it {y['it']}: {err}")
            yy["host"] = h_
            if set(xx) != set(yy):
                why.append(f"{a_['id']} it {y['it']}: fields on one side only {sorted(set(xx) ^ set(yy))}")
                continue
            bad = [f for f in sorted(xx) if dg._canon(xx[f]) != dg._canon(yy[f])]
            if bad:
                why.append(f"{a_['id']} it {y['it']}: unequal {bad[:8]}")
    extra = sorted({int(r_["k"]) for r_ in rep} - set(range(len(arch))))
    if extra:
        why.append(f"replay chunks beyond the tiling: {extra}")
    return dict(pass_=not why, why=why[:20], n_why=len(why))


def rows_equal(new_rows, old_rows, offsets):
    """§11-9, §12-1: the host (or piece) rows -- the names mapped, `rejections` minus the frozen offset of the row's host chunk, the rung
    (`attempt`) and everything else compared unchanged."""
    mp = bb.name_map(dict(offsets))
    why = []
    if not old_rows or len(new_rows) != len(old_rows):
        why.append(f"{len(new_rows)} rows against {len(old_rows)}")
    for i, (x, y) in enumerate(zip(new_rows, old_rows)):
        yy = _map_any(dict(y), mp)
        if "rejections" in yy:
            yy["rejections"] = int(yy["rejections"]) - int(dict(offsets).get(int(y["chunk"]), 0))
        if dg._canon(x) != dg._canon(yy):
            why.append(f"row {i}: unequal {[f for f in sorted(set(x) | set(yy)) if dg._canon(x.get(f)) != dg._canon(yy.get(f))][:8]}")
    return dict(pass_=not why, why=why[:20])


def series_equal(new, old, i0, n):
    """§12-3: state series at boundaries (n + 1 samples, the start included); per-chunk series without the replay's initialization row;
    M40's arrays by their own chunk index (n rows). A registered series the archive holds must be in the replay, at the right length."""
    why = []

    def eq(a_, b_):
        a_, b_ = np.asarray(a_), np.asarray(b_)
        return a_.shape == b_.shape and (np.array_equal(a_, b_, equal_nan=True) if a_.dtype.kind == "f" else np.array_equal(a_, b_))
    for f in STATE_SERIES + CHUNK_SERIES + M40_SERIES:              # W4b-3d (k): every registered series on both sides
        if f not in old or f not in new:
            why.append(f"{f}: missing in {'the archive' if f not in old else 'the replay'}")
            continue
        a_ = np.asarray(new[f])
        want = n + 1 if f in STATE_SERIES + CHUNK_SERIES else n
        if a_.shape[0] != want:
            why.append(f"{f}: {a_.shape[0]} rows (want {want})")
            continue
        if f in STATE_SERIES:
            ok = eq(a_, np.asarray(old[f])[i0:i0 + n + 1])
        elif f in CHUNK_SERIES:
            ok = eq(a_[1:], np.asarray(old[f])[i0 + 1:i0 + n + 1])
        else:
            ok = eq(a_, np.asarray(old[f])[i0:i0 + n])
        if not ok:
            why.append(f"{f}: unequal")
    return dict(pass_=not why, why=why)


def m49_equal(new, old, i0, n):
    """W4b-3d (k): the exported M49 book (one entry per committed chunk), the replay's n entries against the archive's from i0."""
    if new is None or old is None:
        return dict(pass_=False, why=["the M49 book is missing on a side"])
    why = [] if (len(new) == n and len(old) >= i0 + n) else [f"{len(new)} entries against the archive's {len(old[i0:i0 + n])} (want {n})"]
    why += [f"entry {j}: unequal" for j, (x, y) in enumerate(zip(new, old[i0:i0 + n])) if dg._canon(x) != dg._canon(y)]
    return dict(pass_=not why, why=why[:20])


def stream_outcome(run_dir, t_end):
    """W4b-3d (m): a run's committed chunk read from its stream (a killed run's too): the commits, the last commit's status at the
    prescribed end ('success' unflagged with its retained R <= 1, 'flagged'), and whether the stream ended. W4b-3d review finding 3: a
    flagged commit before the end is a demonstrated flag ('flagged (before the end)'), recovered before any censoring."""
    p_ = os.path.join(run_dir, "iterates.jsonl")
    if not os.path.exists(p_):
        return None
    st = w.read_iterates_jsonl(p_)
    com = sorted(st["commits"] or [], key=lambda x: int(x["k"]))
    out = dict(commits=len(com), flagged_commits=sum(1 for c_ in com if c_.get("flagged")), status=None, complete=bool(st.get("complete")),
               truncated=bool(st.get("truncated")))
    if com and abs(float(com[-1].get("t_end", float("nan"))) - float(t_end)) <= 1e-9:
        last = com[-1]
        ret = [r_ for r_ in (st["records"] or []) if int(r_["k"]) == int(last["k"]) and r_.get("retained")]
        if last.get("flagged"):
            out["status"] = "flagged"
        elif ret and _fin(R_of(ret[-1])) and R_of(ret[-1]) <= 1.0:
            out["status"] = "success"
        else:
            out["status"] = "inconsistent"
    if out["status"] is None and out["flagged_commits"]:
        out["status"] = "flagged (before the end)"
    return out


def seal_run(out, run):
    """W4b-3d (o): a run's directory and record sealed (written once)."""
    sl = seal([os.path.join(out, run)], extra=[os.path.join(out, _key(run) + ".json")])
    _save(out, _key(f"seal_{run}"), sl)
    return sl


def verify_run_seal(out, run):
    """W4b-3d (o): the run's sealed inventory verified before its record or outputs are reused."""
    sl = _load(out, _key(f"seal_{run}"))
    return seal_verify(sl) if sl else dict(pass_=False, why=["no seal"], n=0)


def end_equal(new_ck, old_end, old_start, offsets, remainder=None):
    """§11-1, §11-3: the replay's end against the archived end -- the archived queue empty, or (a cut lineage) equal to its unrun remainder,
    then excluded; the host's `ic` mapped; `n_near` compared as the interval's increment; every other state field as W4b-3-diag's
    state_equal compares it."""
    why = [] if "refine_meta" not in new_ck else ["the replay carries refinement metadata"]   # W4b-3d (k)
    q = [list(x) for x in ((old_end.get("refine_meta") or {}).get("queue") or [])]
    want = [list(x) for x in (remainder or [])]
    if len(q) != len(want) or any(abs(float(a_[0]) - float(b_[0])) > 1e-12 or list(a_[1:]) != list(b_[1:]) for a_, b_ in zip(q, want)):
        why.append(f"the archived queue {q} against the remainder {want}")
    x = {f: y for f, y in new_ck.items() if f != "refine_meta"}
    y = {f: v_ for f, v_ in old_end.items() if f != "refine_meta"}
    hy = dict(y.get("host") or {})
    ic = hy.get("ic")
    if isinstance(ic, (tuple, list)) and len(ic) == 2 and ic[0] == "pfb":
        hy["ic"] = (ic[0], bb._safe(bb.name_map(dict(offsets)), ic[1]))
    inc = int(hy.get("n_near", 0)) - int(((old_start.get("host") or {}).get("n_near", 0)))
    if int((x.get("host") or {}).get("n_near", 0)) != inc:
        why.append(f"n_near {(x.get('host') or {}).get('n_near')} against the increment {inc}")
    y["host"] = hy
    st = dg.state_equal(x, y, exempt=dg.END_EXEMPT + ("n_near",))
    if not st["pass_"]:
        why.append(f"state: {st.get('why') or st.get('differ') or st}"[:300])
    return dict(pass_=not why, why=why)


def tile_success(leaves, n_leaves, reached):
    """§11-10: success = the complete prescribed interval reached and every committed leaf converged under M47 (R <= 1); a flagged leaf is
    a failure whatever follows."""
    att = len(leaves)
    fl = sum(1 for x in leaves if x.get("flagged"))
    ok = bool(reached and att == n_leaves and all(x.get("committed") and not x.get("flagged") and _fin(x.get("R")) and x["R"] <= 1.0 for x in leaves))
    return dict(success=ok, attempted=att, flagged=fl, unrun=max(0, n_leaves - att),
                why=None if ok else ("a flagged leaf" if fl else ("not reached" if not reached or att < n_leaves else "a leaf above R = 1")))


def ni_outcome(res):
    """§12-5: N-I passes when both B0 replays pass gate I; any other outcome stops stage B (the first by severity)."""
    order = (("missing record", lambda X: X is None), ("crash", lambda X: str(X.get("outcome", "")).startswith("error")),
             ("deadline", lambda X: str(X.get("outcome", "")).startswith("censored")), ("mismatch", lambda X: X.get("gate") is not True))
    for why, bad in order:
        if any(bad(X) for X in res.values()):
            return dict(outcome="stop", why=why, runs={k_: (None if X is None else X.get("gate")) for k_, X in res.items()})
    return dict(outcome="pass", why=None, runs={k_: X.get("gate") for k_, X in res.items()})


def pytest_cmd(out, key_, args, xml):
    """Carry-forward (i): a suite's pytest command with its temporary directory inside the archive."""
    tmp = os.path.join(out, f"pytest_tmp_{key_}")
    return [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}", "--basetemp", tmp] + list(args), tmp


def remove_basetemp(tmp, out):
    """Carry-forward (i): the suite's temporary directory removed after its record is written; never a path outside the archive."""
    import shutil
    rt, ro = os.path.realpath(tmp), os.path.realpath(out)
    if not rt.startswith(ro + os.sep):
        raise ValueError(f"{tmp} is not inside {out}")
    if os.path.exists(rt):
        shutil.rmtree(rt)


# ==== Part 3 -- the natives, the boundaries, the seals, the binding, the order, the stage records ===========================================
import contextlib                                                  # noqa: E402
import time                                                        # noqa: E402

import pf_logs                                                     # noqa: E402

z, d, v = b3.z, b3.d, b3.v
REPO = b3.REPO
TESTS = ("tests/test_w4b3c.py", "tests/test_w4b3c_carry.py", "tests/test_w4b3c_carry2.py")
RUN_PATH = ("parflow/cases/w4b3c.py",)
ALLOW_S = 7200.0                                                   # §7: stage B's allowance (N-I included)
LAUNCH_CAP_S = 1800.0
_NOTE = re.compile(r"(^|/)validation/sanity/W4b-3c_stageA__\d{4}-\d{2}-\d{2}\.md$")
_PREREG_FILE = re.compile(r"(^|/)docs/plans/2026-12-07-W4b-3c-late-flags-prereg\.md$")
LOCK = "W4b3c.lock"


def _key(x):
    return f"W4b3c_{x}"


_save, _load = dg._save, dg._load


def natives_equal_I(rep_dir, arch_dir, owned, offsets, outcomes_old=None, outcomes_new=None):
    """§11-4, §12-4 with §14-1: the launches owned by the lineage's committed evaluations (the archive's names), mapped by the
    per-host-chunk offsets, equal to the replay's deck inventory; each deck's keys equal after the map, its referenced inputs byte for byte,
    its evidence by the per-launch contract of its archived work-log outcome, and the replay's outcome equal to the archive's."""
    mp = bb.name_map(dict(offsets))
    why = []
    if not owned:
        return dict(pass_=False, why=["an empty inventory"], n=0)
    try:
        mapped = {mp(x): x for x in owned}
    except ValueError as err:
        return dict(pass_=False, why=[str(err)], n=len(owned))
    rep = {os.path.basename(p_)[:-len(".pfidb")] for p_ in glob.glob(os.path.join(rep_dir, "c*.pfidb"))}
    if set(mapped) != rep:
        why.append(f"inventory: only the replay {sorted(rep - set(mapped))[:5]}, only the archive {sorted(set(mapped) - rep)[:5]}")
    for nm_n in sorted(set(mapped) & rep):
        nm_o = mapped[nm_n]
        dbn, dbo = pf_logs.read_pfidb(os.path.join(rep_dir, nm_n + ".pfidb")), pf_logs.read_pfidb(os.path.join(arch_dir, nm_o + ".pfidb"))
        if {k_: bb._safe(mp, x) for k_, x in dbo.items()} != dbn:
            why.append(f"{nm_n}: deck keys differ after the map")
        for key_ in sorted(k_ for k_ in dbo if k_.endswith(".FileName")):
            fa, fb = os.path.join(rep_dir, dbn.get(key_, "")), os.path.join(arch_dir, dbo[key_])
            if not (os.path.isfile(fa) and os.path.isfile(fb)) or open(fa, "rb").read() != open(fb, "rb").read():
                why.append(f"{nm_n}: input {key_}")
        oc = None if outcomes_old is None else outcomes_old.get(nm_o, "missing")
        if outcomes_old is not None and outcomes_new is not None and (outcomes_new.get(nm_n) != oc or oc == "missing"):
            why.append(f"{nm_n}: outcome {outcomes_new.get(nm_n)!r} against the archive's {oc!r}")
        try:
            why += [f"{nm_n}: {x}" for x in bb.launch_equal(bb.launch_evidence(rep_dir, nm_n), bb.launch_evidence(arch_dir, nm_o),
                                                             outcome=(None if oc == "missing" else oc))]
        except ValueError as err:
            why.append(f"{nm_n}: {err}")
    return dict(pass_=not why, why=why[:20], n_why=len(why), n=len(owned))


def work_outcomes(run_dir):
    """§12-4: each launch's work-log outcome (coupled.npz's host_work_log, or the durable host_work_log.jsonl)."""
    zp, jp = os.path.join(run_dir, "coupled.npz"), os.path.join(run_dir, "host_work_log.jsonl")
    z_ = np.load(zp, allow_pickle=True) if os.path.exists(zp) else None
    if z_ is not None and "host_work_log" in z_.files:
        wl = json.loads(str(z_["host_work_log"]))
    elif os.path.exists(jp):
        wl = [json.loads(x) for x in open(jp).read().splitlines() if x.strip()]
    else:
        return None
    return {x["name"]: x["outcome"] for x in wl}


def boundaries_equal(new_cks, old_cks, top_fn):
    """§12-3: top storage (rebuilt from each checkpoint's host fields) and the pond at every boundary, n + 1 samples on both sides."""
    def samples(cks):
        return [(float(ck["t"]), float(top_fn(np.asarray(ck["host"]["press"]), np.asarray(ck["host"].get("satur")))),
                 np.asarray(ck["host"]["pond"], float)) for ck in cks]
    a_, b_ = samples(new_cks), samples(old_cks)
    why = [] if (a_ and len(a_) == len(b_)) else [f"{len(a_)} boundaries against {len(b_)}"]
    for i, (x, y) in enumerate(zip(a_, b_)):
        if x[0] != y[0] or x[1] != y[1] or not np.array_equal(x[2], y[2]):
            why.append(f"boundary {i} (t {y[0]}): " + ", ".join(n_ for n_, ok in (("t", x[0] == y[0]), ("top", x[1] == y[1]),
                                                                                   ("pond", np.array_equal(x[2], y[2]))) if not ok))
    return dict(pass_=not why, why=why[:20], n=len(b_))


def seal(dirs, extra=()):
    """§11-12 (g): every file under the bound directories (and the named extra files) with its sha256 -- a sealed inventory."""
    fs = set(extra)
    for d_ in dirs:
        fs |= {p_ for p_ in glob.glob(os.path.join(d_, "**"), recursive=True) if os.path.isfile(p_)}
    return dict(dirs=list(dirs), extra=list(extra), files=z.hash_files(sorted(fs)))


def seal_verify(sl):
    """A file added, removed or changed under a sealed directory refuses."""
    fs = set(sl.get("extra") or [])
    for d_ in sl.get("dirs") or []:
        fs |= {p_ for p_ in glob.glob(os.path.join(d_, "**"), recursive=True) if os.path.isfile(p_)}
    old = dict(sl.get("files") or {})
    added, removed = sorted(fs - set(old)), sorted(set(old) - fs)
    now = z.hash_files(sorted(fs & set(old)))
    changed = sorted(p_ for p_, s_ in now.items() if s_ != old[p_])
    why = ([f"{len(added)} added (first {added[0]})"] if added else []) + ([f"{len(removed)} removed (first {removed[0]})"] if removed else []) + \
        ([f"{len(changed)} changed (first {changed[0]})"] if changed else []) + ([] if old else ["an empty seal"])
    return dict(pass_=not why, why=why, n=len(old))


# ---- the binding (§11-12) -------------------------------------------------------------------------------------------------------------------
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
    for t_ in TESTS:
        fs.add(os.path.realpath(os.path.join(REPO, "network", t_)))
    fs |= set(b3._test_helpers()) | set(dg._test_helpers())
    fs.add(os.path.realpath(os.path.join(REPO, PREREG)))
    return sorted(fs)


def bound_seal():
    """§11-12: attempt 3's three arm directories (streams, coupled.npz, checkpoints, natives) and its W4b3b records, sealed."""
    return seal([os.path.join(SRC, a_) for a_ in ("A1", "A2", "A3")], extra=sorted(glob.glob(os.path.join(SRC, "W4b3b_*.json"))))


def build_manifest(source_hashes):
    en, libs = z.exe_now(), d.exe_libs()
    why = [] if not (libs.get("error") or any(x is None for x in (libs.get("libs") or {}).values())) else ["the executable's libraries are not all hashed"]
    return dict(pass_=not why, why=why, source=dict(source_hashes), seal=bound_seal(), exe=dict(ref=en, now=en), exe_libs=libs,
                config=dict(sha256=bb._config_sha()), n_source=len(source_hashes))


def manifest_verify(Mf):
    src = dict(Mf.get("source") or {})
    missing = sorted(p_ for p_ in src if not os.path.isfile(p_))
    now = z.hash_files([p_ for p_ in src if p_ not in missing])
    changed = sorted(p_ for p_, s_ in now.items() if s_ != src[p_])
    sv = seal_verify(Mf.get("seal") or {})
    en = z.exe_now()
    ew = [kk for kk in z.EXE_KEYS if en.get(kk) != ((Mf.get("exe") or {}).get("ref") or {}).get(kk)]
    why = (["no source"] if not src else []) + ([f"{len(changed)} source files changed (first {changed[0]})"] if changed else []) + \
        ([f"{len(missing)} source files missing"] if missing else []) + [f"seal: {x}" for x in sv["why"]] + \
        ([f"the executable differs: {ew}"] if ew else []) + ([] if d.exe_libs() == Mf.get("exe_libs") else ["the executable's libraries differ"]) + \
        ([] if bb._config_sha() == (Mf.get("config") or {}).get("sha256") else ["the configuration differs"])
    return dict(pass_=not why, why=why, n_source=len(src), n_sealed=sv["n"], at=time.strftime("%Y-%m-%dT%H:%M:%S"))


def provenance():
    p_ = d.provenance()
    p_["driver_sha256"] = z._sha_file(os.path.abspath(__file__))
    p_["run_path_status"] = [x for x in b3.h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    return p_


def _binding(out, rec, stage):
    """B's manifest verified (source, seal, executable, configuration); the driver as recorded; commits since B may change only stage A's
    note and this prereg (deviations)."""
    v_ = manifest_verify(rec["manifest"])
    if not v_["pass_"]:
        raise SystemExit(f"{stage} refuses: the manifest does not verify: {v_['why'][:3]}")
    a_, p_ = rec.get("provenance") or {}, provenance()
    for kk in ("run_path_status", "driver_sha256"):
        if a_.get(kk) != p_.get(kk):
            raise SystemExit(f"{stage} refuses: {kk} differs from B's record")
    if a_.get("git_head") != p_.get("git_head"):
        ch = dg.commits_since(a_.get("git_head"), p_.get("git_head"))
        if not all(all(_NOTE.search(x) or _PREREG_FILE.search(x) for x in c_) for c_ in ch):
            raise SystemExit(f"{stage} refuses: the commits since B change {[x for c_ in ch for x in c_][:5]}")
    return dict(pass_=True, n_source=v_["n_source"], n_sealed=v_["n_sealed"], at=v_["at"], git_head=p_.get("git_head"))


def require_B(out, stage):
    B = _load(out, _key("B"))
    if B is None or not B.get("all_pass"):
        raise SystemExit(f"{stage} refuses: B has not passed")
    return _binding(out, B, stage)


def note_committed(out):
    """Stage A's note is committed at HEAD and names stage A's record by its sha256."""
    p_ = os.path.join(out, _key("A") + ".json")
    if not os.path.exists(p_):
        return False
    sha = z._sha_file(p_)
    for f in dg._git_checked("ls-files", "--", "validation/sanity").splitlines():
        if _NOTE.search(f) and sha in dg._git_checked("show", f"HEAD:./{f}"):
            return True
    return False


def order_check(out, stage):
    """§7 with §12-5: A after B; N-I after stage A's record and its committed note; stage B after N-I's pass; R after stage B (or N-I's
    stop)."""
    B = _load(out, _key("B"))
    if B is None or not B.get("all_pass"):
        raise SystemExit(f"{stage} refuses: B has not passed")
    mv = _binding(out, B, stage)
    if stage == "A":
        return mv
    if _load(out, _key("A")) is None:
        raise SystemExit(f"{stage} refuses: stage A's record is missing")
    if not note_committed(out):
        raise SystemExit(f"{stage} refuses: stage A's note is not committed")
    if stage == "NI":
        return mv
    NI = _load(out, _key("NI"))
    if NI is None:
        raise SystemExit(f"{stage} refuses: N-I has not run")
    if stage == "Bt":
        if NI.get("outcome") != "pass":
            raise SystemExit(f"{stage} refuses: N-I stopped ({NI.get('why')}) -- Arik's call")
        return mv
    if stage == "R":
        if NI.get("outcome") == "pass" and _load(out, _key("Bt")) is None:
            raise SystemExit(f"{stage} refuses: stage B has not run")
        return mv
    raise SystemExit(f"not a W4b-3c stage: {stage!r}")


# ---- stage A: one lineage's record (§3, §11-5 to §11-7, §12-2, §12-6) ----------------------------------------------------------------------
def read_lineage(L, A, names=None, kinds=None, cut=False):
    """A lineage's G-A, every attempt's summary, every maximal path (flagged or not) with its edges, X and ratios; for a flagged path the
    descriptive scaling, the per-family ratios and the projection; the lineage's eligibility at the largest qualifying d*."""
    ids = [L["root"]] + [c_ for ch in L["children"].values() for c_ in ch]
    S = {str(i): {k_: x for k_, x in attempt_summary(A[i], names).items() if k_ != "R_all"} for i in sorted(ids)}
    for i in sorted(ids):
        S[str(i)]["R_all"] = attempt_summary(A[i], names)["R_all"]
        lim = S[str(i)]["head_limiter"]
        mm = re.match(r"^(?:far|fill):(\d+)", str(lim or ""))
        S[str(i)]["head_segment_kind"] = (kinds or {}).get(int(mm.group(1))) if mm else None
    P, dmap = [], {}
    for p_ in paths(L, A):
        fl = bool(A[p_[-1]]["terminal"] == "commit" and A[p_[-1]]["flagged"])
        item = dict(path=p_, flagged=fl, edges=[edge_kind(A[a], A[b]) for a, b in zip(p_[:-1], p_[1:])],
                    X=[S[str(i)]["X"] for i in p_], M=[S[str(i)]["M"] for i in p_],
                    ratios=[(S[str(b)]["X"] / S[str(a)]["X"]) if (_fin(S[str(a)]["X"], S[str(b)]["X"]) and S[str(a)]["X"] > 0) else None
                            for a, b in zip(p_[:-1], p_[1:])])
        if fl:
            item.update(scaling=scaling(p_, A), family=family_ratios(p_, A), projection=projection(p_, A))
            dmap["-".join(str(i) for i in p_)] = item["projection"]["d_star"]
        P.append(item)
    ga = ga_gate(L, A, cut=cut)
    if not ga["pass_"]:                                             # §12-6: a path through an attempt that fails G-A is unsupported
        dmap = {k_: None for k_ in dmap}
    return dict(root=L["root"], ga=ga, attempts=S, paths=P, eligibility=eligibility(dmap), cut=bool(cut))


# ==== Part 4 -- the stages: B, A, N-I, the replays (B0 with gate I, B-tile), stage B, R; the CLI ==========================================
def _exit(out, name):
    """The exit check: B's manifest still verifies, or nothing is saved."""
    B = _load(out, _key("B")) or {}
    v_ = manifest_verify(B.get("manifest") or {})
    if not v_["pass_"]:
        raise SystemExit(f"{name}: the exit check failed, nothing saved: {v_['why'][:3]}")
    return v_


def stage_B(out, deviation=None, log=print):
    """§7, §12-5: the package tests, the network suite and the cases suite (each in its own temporary directory inside the archive, removed
    after its record), the source closure before and after them, and the manifest with attempt 3's sealed inventory. No native run."""
    import concurrent.futures as cf
    import subprocess
    import xml.etree.ElementTree as ET
    if _load(out, _key("B")) is not None:
        raise SystemExit("B exists (written once)")
    pw = d.power_gate(deviation, log)
    os.makedirs(out, exist_ok=True)
    t0 = time.perf_counter()
    for case in ARM_CASE.values():
        g3flag_kw(case)
    src0 = z.hash_files(source_files())
    prov = provenance()
    net_dir = os.path.join(REPO, "network")

    def suite(key_, cwd, args):
        xml = os.path.join(out, f"B_{key_}_junit.xml")
        cmd, tmp = pytest_cmd(out, key_, args, xml)
        p_ = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {x: sum(1 for v_ in cases.values() if v_ == x) for x in ("passed", "failed", "skipped")}
        remove_basetemp(tmp, out)                                    # carry-forward (i): after the suite's record
        return key_, dict(returncode=p_.returncode, counts=counts, failed=[x for x, v_ in cases.items() if v_ == "failed"],
                          tail=p_.stdout.splitlines()[-3:], wall_s=time.perf_counter() - t0, basetemp_removed=not os.path.exists(tmp))
    jobs = [("P", net_dir, list(TESTS)), ("network", net_dir, ["tests"] + [f"--ignore={t_}" for t_ in TESTS]), ("cases", HERE, ["."])]
    with cf.ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        res = dict(f_.result() for f_ in [ex.submit(suite, *jb) for jb in jobs])
    for x, v_ in res.items():
        log(f"  B {x}: {v_['counts']}; rc {v_['returncode']}; {v_['wall_s']:.0f} s")
    tests_pass = bool(all(v_["returncode"] == 0 and v_["counts"]["failed"] == 0 for v_ in res.values()) and res["P"]["counts"]["skipped"] == 0
                      and res["P"]["counts"]["passed"])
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
    rec = dict(prereg=PREREG, power=pw, power_end=d.power(), provenance=prov, results=res, tests_pass=tests_pass, source_frozen=frozen,
               manifest=mf, manifest_error=err, wall_s=time.perf_counter() - t0, all_pass=ok)
    _save(out, _key("B"), rec)
    log(f"  B: tests {tests_pass}; frozen {frozen['pass_']}; manifest {(mf or {}).get('pass_')} ({(mf or {}).get('n_source')} source, "
        f"{len(((mf or {}).get('seal') or {}).get('files') or {})} sealed); all pass {ok}; free {d.free_gb(out):.0f} GB")


def host_census(arm_dir, L, A, failures):
    """§3 A-2, §11-8: per attempt of the lineage, its launches (by outcome and rung) from the work log, owned through §11-8's join, and the
    KINSOL failures of its decks; a launch without its deck is 'missing evidence', never zero."""
    z_ = np.load(os.path.join(arm_dir, "coupled.npz"), allow_pickle=True)
    wl = json.loads(str(z_["host_work_log"]))
    ids = [L["root"]] + [c_ for ch in L["children"].values() for c_ in ch]
    key_of = {}
    for i in ids:
        for e_ in A[i]["evals"]:
            hc = _host_chunk(e_)
            if hc is not None:
                key_of[hc] = i
    out = {str(i): dict(launches=0, by_outcome={}, by_rung={}, kinsol_failures=0, missing_evidence=[]) for i in ids}
    for x in wl:
        mm = _RUNK.match(x["name"])
        own = key_of.get((int(mm.group(1)), int(mm.group(2) or 0))) if mm else None
        if own is None:
            continue
        c_ = out[str(own)]
        c_["launches"] += 1
        c_["by_outcome"][x["outcome"]] = c_["by_outcome"].get(x["outcome"], 0) + 1
        c_["by_rung"][str(x["rung"])] = c_["by_rung"].get(str(x["rung"]), 0) + 1
        if not os.path.exists(os.path.join(arm_dir, x["name"] + ".pfidb")):
            c_["missing_evidence"].append(x["name"])
        c_["kinsol_failures"] += int(failures.get(x["name"], 0))
    return out


def stage_A(out, log=print):
    """§3 with §11-5 to §11-8, §12-2, §12-6: the archive reading, written once -- the population manifest; for every lineage of A1, A2 and A3
    its record; for the six flagged roots their start checkpoints, offsets, ordinals, launch join and host census; the unrefined controls;
    the eligible lineages, their depths and the replay order; P1-P4."""
    if _load(out, _key("A")) is not None:
        raise SystemExit("A exists (written once)")
    mv = order_check(out, "A")
    t0 = time.perf_counter()
    with b3.traced_inputs() as seen:
        man = population_manifest(SRC)
        arms = {}
        for arm in ("A1", "A2", "A3"):
            ev = events_of(os.path.join(SRC, arm, "iterates.jsonl"))
            names = next((e_["names"] for e_ in ev if e_.get("event") == "names"), None)
            A = attempts_of(ev)
            Ls = lineages(A)
            kinds = _seg_kinds(ARM_CASE[arm])
            cuts = {r_ for r_, x in ROOTS.get(arm, {}).items() if x[3]}
            ar = dict(lineages={str(r_): read_lineage(L, A, names, kinds, cut=(r_ in cuts)) for r_, L in Ls.items()})
            if arm in ROOTS:
                fails = {x["name"]: x["failures"] for x in v._native_failures(os.path.join(SRC, arm))}
                ar["starts"] = {str(r_): start_validate(SRC, arm, r_) for r_ in ROOTS[arm]}
                ar["offsets"], ar["ordinals"], ar["census"] = {}, {}, {}
                for r_ in ROOTS[arm]:
                    try:
                        ar["offsets"][str(r_)] = dict(pass_=True, offsets=committed_offsets(Ls[r_], A))
                    except ValueError as err:
                        ar["offsets"][str(r_)] = dict(pass_=False, why=str(err))
                    ar["ordinals"][str(r_)] = ordinals_valid(Ls[r_], A)
                    ar["census"][str(r_)] = host_census(os.path.join(SRC, arm), Ls[r_], A, fails)
                ar["join"] = launch_join(os.path.join(SRC, arm))
                ctl = man["unrefined_controls"].get(arm, {})
                byk = {a_["k"]: a_ for a_ in A.values() if a_["depth"] == 0 and a_["terminal"] == "commit"}
                ar["controls"] = {str(r_): {k_: x for k_, x in attempt_summary(byk[kc], names).items()} for r_, kc in ctl.items()}
            arms[arm] = ar
        elig, order = [], []
        for arm in ("A3", "A1"):
            for r_ in sorted(ROOTS[arm], key=lambda r_: ROOTS[arm][r_][0]):
                Lr = arms[arm]["lineages"][str(r_)]
                e_ = Lr["eligibility"]
                if e_["eligible"] and Lr["ga"]["pass_"]:
                    elig.append(dict(arm=arm, root=r_, depth=e_["depth"], qualifying=e_["qualifying"]))
                    order.append(f"{arm}_{r_}")
        leaves = {arm: [(r_, p_["path"][-1]) for r_ in ROOTS[arm] for p_ in arms[arm]["lineages"][str(r_)]["paths"] if p_["flagged"]]
                  for arm in ("A1", "A3")}

        def st(arm, r_, i):
            Lr = arms[arm]["lineages"][str(r_)]
            return Lr["attempts"][str(i)] if Lr["ga"]["pass_"] else None
        P = dict(P1=score("P1", dict(statuses=[(st("A3", r_, i) or {}).get("status") for r_, i in leaves["A3"]])),
                 P2=score("P2", dict(items=[(None if st("A1", r_, i) is None else (st("A1", r_, i)["status"], st("A1", r_, i)["head_limiter"],
                                                                                  st("A1", r_, i)["head_segment_kind"])) for r_, i in leaves["A1"]])),
                 P3=score("P3", dict(readings=[p_["scaling"]["reading"] if arms["A3"]["lineages"][str(r_)]["ga"]["pass_"] else "not read"
                                               for r_ in ROOTS["A3"] for p_ in arms["A3"]["lineages"][str(r_)]["paths"] if p_["flagged"]])),
                 P4=score("P4", dict(readings=[p_["scaling"]["reading"] if arms["A1"]["lineages"][str(r_)]["ga"]["pass_"] else "not read"
                                               for r_ in ROOTS["A1"] for p_ in arms["A1"]["lineages"][str(r_)]["paths"] if p_["flagged"]])))
    rec = dict(prereg=PREREG, manifest_population=man, arms=arms, eligible=elig, order=order, predictions=P, manifest_check=mv,
               manifest_end=_exit(out, "A"), inputs=dg.digests_strict(seen), wall_s=time.perf_counter() - t0)
    _save(out, _key("A"), rec)
    log(f"  A: eligible {[(x['arm'], x['root'], x['depth']) for x in elig]}; " + "; ".join(f"{k_} {x}" for k_, x in P.items()))


# ---- the replays ------------------------------------------------------------------------------------------------------------------------------
def _used_s(out):
    return sum(float((((_load(out, os.path.basename(p_)[:-5]) or {}).get("launch")) or {}).get("wall_s", 0.0))
               for p_ in glob.glob(os.path.join(out, _key("launch_") + "*.json")))


@contextlib.contextmanager
def _locked(out, name):
    lk = os.path.join(out, LOCK)
    fd = os.open(lk, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.write(fd, f"{name} {os.getpid()}\n".encode())
    os.close(fd)
    try:
        yield
    finally:
        os.remove(lk)


def _launch_child(out, name, deviation, log):
    """A replay in a child under its deadline (the smaller of 30 min and the allowance left, failed and killed launches charged); the launch
    record with its command and AC check; a child that exits without its record is a crash, one killed at its deadline is censored."""
    left = ALLOW_S - _used_s(out)
    if left <= 0:
        _save(out, _key(name), dict(prereg=PREREG, run=name, outcome="not attempted (allowance)"))
        return None
    pw = d.power_gate(deviation, log)
    dl = min(LAUNCH_CAP_S, left)
    cmd = ["caffeinate", "-s", "-i", sys.executable, os.path.abspath(__file__), "--stage", "child", "--run", name, "--out", out]
    with _locked(out, name):
        res = d.launch(cmd, dl, env=os.environ.copy(), cwd=HERE, log=log)
    _save(out, _key(f"launch_{name}"), dict(prereg=PREREG, run=name, launch=res, power=pw, deadline_s=dl, cmd=cmd))
    if _load(out, _key(name)) is None:
        why = "terminated at its deadline" if res.get("killed") else f"the child exited {res.get('rc')} without a record"
        _save(out, _key(name), dict(prereg=PREREG, run=name, outcome=("censored (deadline)" if res.get("killed") else f"error: {why}"), launch=res))
        if not res.get("killed"):
            raise SystemExit(f"{name}: {why} -- a stage crash, Arik's call")
    return res


def _parse(run):
    mm = re.match(r"^(B0|T[34])_(A[13])_(\d+)$", run)
    if not mm or int(mm.group(3)) not in ROOTS[mm.group(2)]:
        raise SystemExit(f"not a W4b-3c run: {run!r}")
    return mm.group(1), mm.group(2), int(mm.group(3))


def stage_start(out, run, arm, start):
    """§11-1, §11-12: the start checkpoint and the pressure file it names (with .dist) copied into this archive, with their digests."""
    import shutil
    sd = os.path.join(out, f"{run}_src")
    if os.path.exists(sd):
        raise SystemExit(f"{sd} exists: staging is fresh")
    os.makedirs(sd)
    src_ck = os.path.join(SRC, arm, "checkpoints", start)
    shutil.copyfile(src_ck, os.path.join(sd, start))
    ck = dg.dd.load_ck(os.path.join(sd, start))
    staged = [start]
    ic = tuple(ck["host"]["ic"])
    if ic[0] == "pfb":
        for suf in ("", ".dist"):
            s_ = os.path.join(SRC, arm, ic[1] + suf)
            if not os.path.exists(s_):
                raise SystemExit(f"{run}: the staged input {ic[1] + suf} is missing in the source")
            shutil.copyfile(s_, os.path.join(sd, ic[1] + suf))
            staged.append(ic[1] + suf)
    return sd, ck, {f: z._sha_file(os.path.join(sd, f)) for f in staged}


def project_start(ck, root):
    """§4 with §11-1: the G3 start projected for a fresh prescribed replay -- `refine_meta` dropped only with an empty queue, cursor 0 and the
    root as the next id; nothing else changes."""
    rm = ck.get("refine_meta") or {}
    if rm.get("queue") != [] or rm.get("cursor") != 0 or rm.get("next_id") != root or set(ck) != set(G3_CK_KEYS):
        raise SystemExit(f"the start does not project: {dict((x, rm.get(x)) for x in ('queue', 'cursor', 'next_id'))}")
    return {f: y for f, y in ck.items() if f != "refine_meta"}


def remainder(L, A):
    """§11-1: a cut lineage's unrun remainder, as the coupler's queue holds it (deepest first): each refined ancestor of the last committed
    attempt whose second child never ran, as [L2, depth + 1, its id]."""
    from pids_network.sidecar.coupler import refine_split
    com = committed_tiling(L, A)
    out, x = [], A[com[-1]["id"]]
    while x["parent"] is not None:
        p_ = A[x["parent"]]
        if len(L["children"].get(p_["id"], [])) == 1:
            out.append([refine_split(float(p_["dt"]), quantized=True, drain_pieces=2, dt_h_min=0.0)[1], p_["depth"] + 1, p_["id"]])
        x = p_
    return out


def owned_launches(arm_dir, A, til):
    """§12-4: the archive's launches that belong to the committed attempts' evaluations (§11-8's join)."""
    keys = {_host_chunk(e_) for x in til for e_ in A[x["id"]]["evals"]}
    z_ = np.load(os.path.join(arm_dir, "coupled.npz"), allow_pickle=True)
    out = []
    for x in json.loads(str(z_["host_work_log"])):
        mm = _RUNK.match(x["name"])
        if mm and (int(mm.group(1)), int(mm.group(2) or 0)) in keys:
            out.append(x["name"])
    return out


def gate_I(wd, arm, root, A, L, til, case):
    """§11-9 with §11-1 to §11-4, §12-1, §12-3, §12-4: the replay of the committed tiling against the archive, object by object."""
    k, start, end, cut = ROOTS[arm][root]
    arm_dir = os.path.join(SRC, arm)
    offs_list = committed_offsets(L, A)
    offsets = {}
    for x, off in zip(til, offs_list):
        hc = _host_chunk(A[x["id"]]["evals"][0])[0]
        if offsets.get(hc, off) != off:
            raise SystemExit(f"two offsets for host chunk {hc}")
        offsets[hc] = off
    st = w.read_iterates_jsonl(os.path.join(wd, "iterates.jsonl"))
    G = dict(ordinals=ordinals_valid(L, A),
             records=records_equal_I(st["records"] + st["partial"], [A[x["id"]] for x in til], offsets))
    zn, zo = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True), np.load(os.path.join(arm_dir, "coupled.npz"), allow_pickle=True)
    to = np.asarray(zo["times"], float)
    hit = np.flatnonzero(to == float(A[root]["t"]))
    if hit.size != 1:
        return dict(G, start=dict(pass_=False, why=f"{hit.size} archive rows at the root's time"), pass_=False)
    i0, n = int(hit[0]), len(til)
    G["series"] = series_equal({f: zn[f] for f in zn.files}, {f: zo[f] for f in zo.files}, i0, n)
    rows_o = json.loads(str(zo["rows"]))[i0:i0 + n]
    G["rows"] = rows_equal(json.loads(str(zn["rows"])), rows_o, offsets)
    chunks_o = [int(r_["chunk"]) for r_ in rows_o]
    G["piece_rows"] = rows_equal(json.loads(str(zn["piece_rows"])), [p_ for p_ in json.loads(str(zo["piece_rows"])) if int(p_["chunk"]) in chunks_o],
                                 offsets)
    G["m49_book"] = m49_equal(json.loads(str(zn["m49_pieces"])) if "m49_pieces" in zn.files else None,
                              json.loads(str(zo["m49_pieces"])) if "m49_pieces" in zo.files else None, i0, n)   # W4b-3d (k)
    G["natives"] = natives_equal_I(wd, arm_dir, owned_launches(arm_dir, A, til), offsets,
                                   outcomes_old=work_outcomes(arm_dir), outcomes_new=(work_outcomes(wd) or {}))   # §14-1
    cks_n = sorted(glob.glob(os.path.join(wd, "checkpoints", "c*.npz")))
    old_end, old_start = (dg.dd.load_ck(os.path.join(arm_dir, "checkpoints", x)) for x in (end, start))
    G["end"] = (end_equal(dg.dd.load_ck(cks_n[-1]), old_end, old_start, offsets, remainder=(remainder(L, A) if cut else None)) if cks_n
                else dict(pass_=False, why=["no checkpoints"]))
    cs = b3.case_spec(case)
    old_cks = [dg.dd.load_ck(os.path.join(arm_dir, "checkpoints", f"c{j:04d}.npz")) for j in range(int(start[1:5]), int(end[1:5]) + 1)]
    G["boundaries"] = boundaries_equal([dg.dd.load_ck(p_) for p_ in cks_n], old_cks,
                                       lambda p_, s_: w.top_storage(cs["cfg"], p_, s_, cs["top_cells"]))
    nc = len(st["commits"] or [])
    G["counts"] = dict(pass_=bool(nc == n), commits=nc, want=n)
    return dict(G, pass_=bool(all(x["pass_"] for x in G.values())))


def tile_read(wd, sched, t_end):
    """§11-10: the replay's leaves -- each commit's flag and the R of its retained evaluation -- and whether the interval's end was reached."""
    st = w.read_iterates_jsonl(os.path.join(wd, "iterates.jsonl"))
    commits = sorted(st["commits"] or [], key=lambda x: int(x["k"]))
    leaves = []
    for c_ in commits:
        ret = [r_ for r_ in st["records"] if int(r_["k"]) == int(c_["k"]) and r_.get("retained")]
        leaves.append(dict(k=int(c_["k"]), committed=True, flagged=bool(c_.get("flagged")), R=(R_of(ret[-1]) if ret else float("nan")),
                           dt=float(c_.get("dt", float("nan")))))
    reached = bool(commits and abs(float(commits[-1]["t_end"]) - float(t_end)) <= 1e-9)
    return dict(tile_success(leaves, len(sched), reached), leaves=leaves, reached=reached, n_leaves=len(sched))


def stage_child(out, run, deviation=None, log=print):
    """One replay (§4, §11-10, §12-5): B0 (the committed tiling, gate I) or T<d> (the parent's interval as 2^d sub-chunks) from the staged and
    projected start, under G3-flag, in a fresh directory. A model failure inside is the replay's reading; any other exception a crash."""
    kind, arm, root = _parse(run)
    if _load(out, _key(run)) is not None:
        raise SystemExit(f"{run} exists (written once)")
    in_ni = kind == "B0" and (arm, root) in NI_ROOTS and _load(out, _key("NI")) is None
    mv = order_check(out, "NI" if in_ni else "Bt")
    pw = d.power_gate(deviation, log)
    k, start, end, cut = ROOTS[arm][root]
    case = ARM_CASE[arm]
    cs = b3.case_spec(case)
    A = attempts_of(events_of(os.path.join(SRC, arm, "iterates.jsonl")))
    L = lineages(A)[root]
    til = committed_tiling(L, A)
    sv = start_validate(SRC, arm, root)
    if not sv["pass_"]:
        raise SystemExit(f"{run}: the start does not validate: {sv['why']}")
    sd, ck, staged = stage_start(out, run, arm, start)
    ckp = project_start(ck, root)
    sched = [float(x["dt"]) for x in til] if kind == "B0" else tile_schedule(float(A[root]["dt"]), int(kind[1:]))
    kw = g3flag_kw(case)
    t_end = ph.rnd(float(ckp["t"]) + float(sum(sched)))
    kw.update(start=ckp, src_dir=sd, schedule=sched, t_end=t_end, log_header=dict(prereg=PREREG, run=run, arm=arm, root=root, kind=kind))
    wd = os.path.join(out, run)
    rec = dict(prereg=PREREG, run=run, kind=kind, arm=arm, root=root, schedule=sched, t_end=t_end, staged=staged, start_check=sv, power=pw,
               manifest_check=mv, provenance=provenance(), aborted=None)
    t0 = time.perf_counter()
    try:
        w.run_coupled(cs["cfg"], cs["kind"], cs["S_eff"], w.fresh(wd), log=log, ic=cs["ic"], **kw)
    except (RuntimeError, SystemExit) as err:
        cl = b3.classify_failure(err, wd)
        rec["failure_evidence"] = cl
        if cl["kind"] != "infeasible":
            rec.update(outcome=f"error: {err!r}", wall_s=time.perf_counter() - t0, power_end=d.power())
            _save(out, _key(run), rec)
            raise
        rec["aborted"] = f"{type(err).__name__}: {err}"
    rec["wall_s"] = time.perf_counter() - t0
    with b3.traced_inputs() as seen:
        if kind == "B0":
            rec["gate"] = (gate_I(wd, arm, root, A, L, til, case) if not rec["aborted"]
                           else dict(pass_=False, why=["the replay aborted; the archive holds no such failure"]))
        else:
            rec["tile"] = (tile_read(wd, sched, t_end) if os.path.exists(os.path.join(wd, "iterates.jsonl"))
                           else dict(success=False, why="no stream"))
    rec.update(outcome=("aborted" if rec["aborted"] else "ran"), power_end=d.power(), inputs=dg.digests_strict(seen), manifest_end=_exit(out, run))
    _save(out, _key(run), rec)
    log(f"  {run}: {rec['outcome']}; " + (f"gate I {rec['gate']['pass_']}" if kind == "B0" else f"tile {rec['tile'].get('success')}")
        + f"; {rec['wall_s']:.0f} s")


def stage_NI(out, deviation=None, log=print):
    """§12-5: B0 on A3 root 102 and A1 root 18 after stage A's committed record; N-I passes when both pass gate I. The second runs after a
    mismatch in the first; a crash stops at once."""
    if _load(out, _key("NI")) is not None:
        raise SystemExit("NI exists (written once)")
    mv = order_check(out, "NI")
    res = {}
    for arm, root in NI_ROOTS:
        run = f"B0_{arm}_{root}"
        try:
            _launch_child(out, run, deviation, log)
        except SystemExit:
            res[run] = _load(out, _key(run))
            break
        X = _load(out, _key(run))
        res[run] = None if X is None else dict(X, gate=(X.get("gate") or {}).get("pass_"))
    for arm, root in NI_ROOTS:
        res.setdefault(f"B0_{arm}_{root}", None)
    oc = ni_outcome(res)
    sha = {r_: (z._sha_file(os.path.join(out, _key(r_) + ".json")) if os.path.exists(os.path.join(out, _key(r_) + ".json")) else None) for r_ in res}
    _save(out, _key("NI"), dict(prereg=PREREG, outcome=oc["outcome"], why=oc["why"], runs=oc["runs"], sha256=sha, manifest_check=mv,
                                manifest_end=_exit(out, "NI")))
    log(f"  N-I: {oc['outcome']} ({oc['why']}); {oc['runs']}")


def stage_Bt(out, deviation=None, log=print):
    """§4 with §11-5, §11-10, §12-5: per frozen eligible lineage in stage A's order, B0 (N-I's, reused after its digest verifies) then the
    tile at the lineage's depth; the reading per lineage."""
    if _load(out, _key("Bt")) is not None:
        raise SystemExit("Bt exists (written once)")
    mv = order_check(out, "Bt")
    Ar, NI = _load(out, _key("A")), _load(out, _key("NI"))
    out_l = {}
    for e_ in Ar["eligible"]:
        arm, root, dep = e_["arm"], int(e_["root"]), int(e_["depth"])
        b0 = f"B0_{arm}_{root}"
        if (arm, root) in NI_ROOTS:
            if z._sha_file(os.path.join(out, _key(b0) + ".json")) != (NI.get("sha256") or {}).get(b0):
                raise SystemExit(f"{b0}: N-I's record does not verify")
        elif _load(out, _key(b0)) is None:
            _launch_child(out, b0, deviation, log)
        X = _load(out, _key(b0)) or {}
        if str(X.get("outcome", "")).startswith("censored") or X.get("outcome") == "not attempted (allowance)":
            out_l[f"{arm}_{root}"] = dict(reading="censored", depth=dep)
            continue
        if not (X.get("gate") or {}).get("pass_"):
            out_l[f"{arm}_{root}"] = dict(reading="unread", depth=dep)
            continue
        tr = f"T{dep}_{arm}_{root}"
        _launch_child(out, tr, deviation, log)
        T = _load(out, _key(tr)) or {}
        tile = T.get("tile") or {}
        if T.get("outcome") == "aborted" or (tile.get("flagged") or 0) > 0 or (T.get("outcome") == "ran" and not tile.get("success")):
            reading = "not resolved at d*"
        elif tile.get("success"):
            reading = "resolved at d*"
        else:
            reading = "censored"
        out_l[f"{arm}_{root}"] = dict(reading=reading, depth=dep, tile={k_: tile.get(k_) for k_ in ("success", "attempted", "flagged", "unrun", "why")})
    _save(out, _key("Bt"), dict(prereg=PREREG, eligible=Ar["eligible"], lineages=out_l, used_s=_used_s(out), manifest_check=mv,
                                manifest_end=_exit(out, "Bt")))
    log(f"  stage B: {out_l}")


def stage_R(out, log=print):
    """The readings, written once: P1-P4 from stage A, P5 from stage B (unscored when N-I stopped or no lineage was eligible)."""
    if _load(out, _key("R")) is not None:
        raise SystemExit("R exists (written once)")
    mv = order_check(out, "R")
    Ar, NI, Bt = _load(out, _key("A")), _load(out, _key("NI")), _load(out, _key("Bt"))
    P = dict(Ar["predictions"])
    outs = [x["reading"] for x in (Bt or {}).get("lineages", {}).values()] if NI.get("outcome") == "pass" else []
    if NI.get("outcome") == "pass":
        outs += [None] * (len(Ar["eligible"]) - len(outs))
    P["P5"] = score("P5", dict(outcomes=outs))
    _save(out, _key("R"), dict(prereg=PREREG, predictions=P, ni=dict(outcome=NI.get("outcome"), why=NI.get("why")),
                               stage_B=(Bt or {}).get("lineages"), eligible=Ar["eligible"], manifest_check=mv, manifest_end=_exit(out, "R")))
    log("  R: " + "; ".join(f"{k_} {x}" for k_, x in P.items()))


STAGES = dict(B=stage_B, A=stage_A, NI=stage_NI, child=stage_child, Bt=stage_Bt, R=stage_R)


def main():
    import argparse
    ap = argparse.ArgumentParser(description="W4b-3c: the depth-2 flags under G3, archive first (prereg " + PREREG + ")")
    ap.add_argument("--stage", required=True, choices=sorted(STAGES))
    ap.add_argument("--run", default=None)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None)
    a_ = ap.parse_args()
    log = lambda m_: print(m_, flush=True)                          # noqa: E731
    if a_.stage == "child":
        if not a_.run:
            raise SystemExit("--stage child needs --run")
        return stage_child(a_.out, a_.run, deviation=a_.battery_deviation, log=log)
    if a_.stage in ("B", "NI", "Bt"):
        return STAGES[a_.stage](a_.out, deviation=a_.battery_deviation, log=log)
    return STAGES[a_.stage](a_.out, log=log)


if __name__ == "__main__":
    main()
