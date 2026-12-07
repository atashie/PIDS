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
def ga_gate(L, A, cut=False):
    """§11-7: unique attempts with valid depth and parent links; contiguous evaluations from 0; exactly one terminal event, a discard for a
    refined attempt and a commit for a leaf; eight evaluations for every discarded refined attempt and every committed flagged one; an
    acceptance for a converged commit; each refined attempt tiled by its children as refine_split gives (first child, extra unit). A cut
    lineage may lack the attempts after its last run, never mis-tile the present ones."""
    from pids_network.sidecar.coupler import refine_split
    why = []
    ids = [L["root"]] + [c_ for ch in L["children"].values() for c_ in ch]
    if len(ids) != len(set(ids)):
        why.append("duplicate attempt ids")
    for aid in ids:
        a_ = A.get(aid)
        if a_ is None:
            why.append(f"{aid}: missing")
            continue
        its = [int(e_["it"]) for e_ in a_["evals"]]
        if not its or its != list(range(len(its))):
            why.append(f"{aid}: evaluations {its[:10]}")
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
            if halves is None or len(ch) > 2 or (len(ch) < 2 and not cut) or not ch:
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
        return "miss" if any(x is not None and x != "capture-limited" for x in xs) else (
            "hit" if len(xs) == 7 and all(x == "capture-limited" for x in xs) else "unscored")
    if name == "P2":
        xs = list(inp.get("items") or [])
        ok = lambda it: it[0] == "head-limited" and str(it[1]).startswith("far:") and it[2] == "channel"   # noqa: E731
        return "miss" if any(x is not None and not ok(x) for x in xs) else ("hit" if len(xs) == 5 and all(x is not None for x in xs) else "unscored")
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
