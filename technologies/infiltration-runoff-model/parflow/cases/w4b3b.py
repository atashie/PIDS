"""W4b-3b (prereg docs/plans/2026-12-02-W4b-3b-refine-on-flag-prereg.md; §11 and §12 govern): refine on flag (M50) and a host-abort rung
(M51), then W4b-3's screen again under G3 = G2r + M50 + M51.

B: the package's tests, the network and cases suites, the source closure and the manifest, then the native gates -- N0 (W4b-3-diag's B0
replays under G2r still equal W4b-3's archive), N50 (G3 refines each first flag into two children that equal W4b-3-diag's B2, §11-3 and
§12-2), N51 (A1's chunk 20 under G3, reported). Stage A: A0a (G3 on C_id's schedule, the projected identity with G2, §11-5 and §12-3), A0b,
A4, A2, A3, A1 with their matched controls and the FO meters; W4b-3's reference chains reused (§3); SA (the proceed table, P1, P3-P5, P6a,
P7). Stage B (V8 only): V8 blocked at L1, open and blocked at L2; E; S. W4b-3's pure readers and W4b-3-diag's replay helpers are reused."""
import argparse
import contextlib
import copy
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

import w4b3 as b3                                                  # noqa: E402  (G2r, the screen, A0's readers, the meters, V8's criteria)
import w4b3diag as dg                                              # noqa: E402  (the replay staging, the gates, the strict digests)
import pf_logs                                                     # noqa: E402

w, z, d, n2, ph, g, k = b3.w, b3.z, b3.d, b3.n2, b3.ph, b3.g, b3.k
u, v, i_ = b3.u, b3.v, b3.i_

PREREG = "docs/plans/2026-12-02-W4b-3b-refine-on-flag-prereg.md"
REPO = b3.REPO
OUT = os.path.expanduser("~/parflow-runs/w4b3b")
SRC3 = dg.SRC                                                      # W4b-3's attempt-2 archive (read only)
SRCD = dg.OUT                                                      # W4b-3-diag's archive (read only)
TESTS = ("tests/test_w4b3b.py", "tests/test_w4b3b_host.py", "tests/test_w4b3b_coupler.py", "tests/test_w4b3b_ladder.py")
RUN_PATH = ("parflow/cases/w4b3b.py",)
LOCK = "W4b3b_running.lock"

ARM_RUN, ORDER_A, CONTROLLED = b3.ARM_RUN, b3.ORDER_A, b3.CONTROLLED
B_CASES = (("v8_amp", "L1"), ("v8_open", "L2"), ("v8_amp", "L2"))   # §4: A1 is V8 open at L1
B_RUNS = tuple(f"{c_}_{lv}" for c_, lv in B_CASES)
N_FIRST = dict(A1=15, A2=44, A3=32)                               # §2, §11-3: W4b-3-diag's first flags
N_OFFSET = 8                                                       # §12-2: the first child's restore offset
N51 = ("A1", 20)
N_RUNS = tuple(f"N0_{a_}" for a_ in ("A2", "A3", "A1")) + tuple(f"N50_{a_}" for a_ in ("A2", "A3", "A1")) + ("N51_A1",)
N_CAP_S, N_ALLOW_S = 1800.0, 7200.0                                # §11-9
CAP_S = dict(b3.CAP_S, v8_amp_L1=2 * 3600.0, v8_open_L2=4 * 3600.0, v8_amp_L2=4 * 3600.0)
ALLOW_S = dict(A=20 * 3600.0, B=12 * 3600.0)
LIN = ("depth", "parent", "attempt_id", "disposition")
_NOTE = re.compile(r"(^|/)validation/sanity/W4b-3b_stageA__\d{4}-\d{2}-\d{2}\.md$")
_RUN = re.compile(r"^(c(\d{4}))(?:r(\d+))?(p\d+a\d+(?:d\d+)?)(.*)$")
_SRC = re.compile(r"^(src(\d{4}))(?:r(\d+))?(p\d+\.pfb)$")


# ---- G3 (§1, §11-4) -------------------------------------------------------------------------------------------------------------------------
def g3r_kw(case, lv="L1"):
    """G2r's call with on_limit 'refine', max_refine 2, and the host's abort rung; nothing else changes."""
    kw = b3.g2r_kw(case, lv)
    kw["feedback"] = dict(kw["feedback"], on_limit="refine", max_refine=2)
    kw["host_abort_rung"] = True
    return kw


def g3_a0a_kw():
    """A0a: G3 on C_id's 80 chunks (no M44)."""
    kw = g3r_kw("FOw", "L1")
    kw["schedule"] = b3.cid_schedule()
    return kw


# ---- §12-2: the name bijection and the mapped comparisons ---------------------------------------------------------------------------------
def name_map(offset, k=None):
    """`c<k>r<n+offset>p<i>a<a>[d<m>]...` -> `c<k>[r<n>]p<i>a<a>[d<m>]...` and `src<k>r<n+offset>p<i>.pfb` likewise (chunk k only when given);
    `offset` may be a dict {chunk: offset} (§14-1: each chunk by its own offset, other chunks unchanged); a name below its offset raises;
    other names pass unchanged."""
    offs = {int(c_): int(o_) for c_, o_ in offset.items()} if isinstance(offset, dict) else None

    def m(name):
        if offs is None and not offset:
            return name
        for rx in (_RUN, _SRC):
            mm = rx.match(str(name))
            if mm:
                ch = int(mm.group(2))
                if offs is not None:
                    o_ = offs.get(ch, 0)
                elif k is not None and ch != int(k):
                    return name
                else:
                    o_ = int(offset)
                if not o_:
                    return name
                n = int(mm.group(3) or 0) - o_
                if n < 0:
                    raise ValueError(f"{name}: restore index below the offset {o_}")
                tail = mm.group(5) if rx is _RUN else ""
                return mm.group(1) + ("" if n == 0 else f"r{n}") + mm.group(4) + tail
        return name
    return m


def _safe(mp, x):
    try:
        return mp(x)
    except ValueError:
        return x


def child_records_equal(new, old, offset, k_map=None, depth=1, parent_id=None, *, expect_id):
    """§12-2: a child's committed evaluations against B2's -- its lineage checked (depth, an integer parent and attempt id, committed), then
    every field equal with only these mapped: the chunk index and attempt, and the host's run name (the bijection). §14-1: the record's
    `host.rejected` is the drain policy's count and is compared raw (the offset concerns the host rows' `rejections`)."""
    why = []
    if len(new) != len(old) or not old:
        why.append(f"{len(new)} evaluations against {len(old)}")
    ids = {x.get("attempt_id") for x in new}
    if len(ids) != 1:                                                 # W4b-3c (e): one attempt per child
        why.append(f"attempt ids {sorted(ids, key=str)}")
    if ids != {expect_id}:                                            # W4b-3d (n), review finding 3: the child's own id, required
        why.append(f"attempt ids {sorted(ids, key=str)} against {expect_id}")
    if parent_id is not None and parent_id in ids:
        why.append(f"a child carries its parent's id {parent_id}")
    if parent_id is not None and any(x.get("parent") != parent_id for x in new):
        why.append(f"parents {sorted({x.get('parent') for x in new}, key=str)} against {parent_id}")   # W4b-3c (e): exact lineage
    mp = name_map(offset)
    for a_, b_ in zip(sorted(new, key=lambda x: int(x["it"])), sorted(old, key=lambda x: int(x["it"]))):
        if a_.get("depth") != depth or a_.get("disposition", "committed") != "committed" or not isinstance(a_.get("parent"), int) \
                or isinstance(a_.get("parent"), bool) or not isinstance(a_.get("attempt_id"), int):
            why.append(f"it {a_.get('it')}: lineage {[a_.get(x) for x in LIN]}")
        if k_map is not None and (int(a_["k"]) != int(k_map) or int(b_["k"]) != int(k_map)):
            why.append(f"it {a_.get('it')}: chunk {a_['k']} / {b_['k']} against {k_map}")
        x = {f: y for f, y in a_.items() if f not in LIN + ("k", "attempt")}
        y = {f: q for f, q in b_.items() if f not in LIN + ("k", "attempt")}
        hx = dict(x.get("host") or {})
        if "run_name" in hx:
            try:
                hx["run_name"] = mp(hx["run_name"])
            except ValueError as err:
                why.append(f"it {a_.get('it')}: {err}")
        x["host"] = hx
        if set(x) != set(y):
            why.append(f"it {a_.get('it')}: fields on one side only {sorted(set(x) ^ set(y))}")
            continue
        bad = [f for f in sorted(x) if dg._canon(x[f]) != dg._canon(y[f])]
        if bad:
            why.append(f"it {a_.get('it')}: unequal {bad[:8]}")
    return dict(pass_=not why, why=why[:20], n_why=len(why), n=len(old))


def parent_records_equal(parent, old, k):
    """§12-2, §14-1: the discarded parent against the source chunk k's evaluations -- every field equal except `retained` (the source booked
    its last iterate; G3 discards the parent), the lineage stripped; apart from that, every parent evaluation booked discarded and not
    retained."""
    why = [] if parent else ["no parent evaluation"]
    if len({x.get("attempt_id") for x in parent}) > 1:                # W4b-3c (e): the lineage validated before it is stripped
        why.append(f"attempt ids {sorted({x.get('attempt_id') for x in parent}, key=str)}")
    for x in parent:
        if x.get("disposition") != "discarded" or x.get("retained") is not False:
            why.append(f"it {x.get('it')}: disposition {x.get('disposition')!r}, retained {x.get('retained')!r}")
        if x.get("depth") != 0 or x.get("parent") is not None or not isinstance(x.get("attempt_id"), int):
            why.append(f"it {x.get('it')}: lineage depth {x.get('depth')!r}, parent {x.get('parent')!r}, id {x.get('attempt_id')!r}")
    drop = lambda r_: {f: y for f, y in r_.items() if f != "retained"}   # noqa: E731
    eq = dg.records_equal([dict(drop(_strip(x)), k=0) for x in parent], [drop(r_) for r_ in old], k)
    why += eq["why"]
    return dict(pass_=bool(not why and eq["pass_"]), why=why[:20], n_why=len(why), n=len(old))


_RK = re.compile(r"^c(\d{4})(?:r(\d+))?p\d+a\d+")


def native_by_disposition(wd, failures=None):
    """W4b-3c (a): the host's native launches and the decks with KINSOL failures, each owned by the evaluation whose run name holds its
    chunk and restore index (`c<k>[r<n>]`), counted by that attempt's disposition (committed, discarded, partial). Every launch must
    have one owner; the work log comes from coupled.npz or, failing that, the durable host_work_log.jsonl."""
    st = w.read_iterates_jsonl(os.path.join(wd, "iterates.jsonl"))
    own = {}
    for lab in ("records", "partial", "discarded"):
        for r_ in st.get(lab) or []:
            mm = _RK.match(str((r_.get("host") or {}).get("run_name", "")))
            if mm:
                own.setdefault((int(mm.group(1)), int(mm.group(2) or 0)), set()).add(r_.get("disposition", lab))
    amb = [f"c{k_[0]:04d}r{k_[1]}" for k_, x in sorted(own.items()) if len(x) > 1]
    zp, jp = os.path.join(wd, "coupled.npz"), os.path.join(wd, "host_work_log.jsonl")
    z_ = np.load(zp, allow_pickle=True) if os.path.exists(zp) else None
    if z_ is not None and "host_work_log" in z_.files:
        wl = json.loads(str(z_["host_work_log"]))
    elif os.path.exists(jp):
        wl = [json.loads(x) for x in open(jp).read().splitlines() if x.strip()]
    else:
        wl = []

    def owner(name):
        mm = _RK.match(str(name))
        d_ = own.get((int(mm.group(1)), int(mm.group(2) or 0))) if mm else None
        return next(iter(d_)) if d_ and len(d_) == 1 else None
    launches, unowned = {}, []
    for x in wl:
        lab = owner(x["name"])
        if lab is None:
            unowned.append(x["name"])
        else:
            launches[lab] = launches.get(lab, 0) + 1
    fails = failures if failures is not None else {x["name"]: x["failures"] for x in v._native_failures(wd)}
    failed, unowned_f = {}, []
    for nm in fails:
        lab = owner(os.path.basename(str(nm)))
        if lab is None:
            unowned_f.append(nm)
        else:
            failed[lab] = failed.get(lab, 0) + 1
    return dict(pass_=bool(wl and not unowned and not amb and not unowned_f), launches=launches, failed_decks=failed, total=len(wl),
                unowned=unowned[:20], ambiguous=amb[:20], unowned_failed=unowned_f[:20])


def _table_rows(log):
    """A native log's step table, row by row (time, step, flag, the dump column where present, recompute), or None without a log."""
    if not os.path.exists(log):
        return None
    rows, in_t = [], False
    for line in open(log, errors="replace"):
        if line.startswith("Sequence #"):
            in_t = True
            continue
        if in_t:
            parts = line.split()
            if parts and parts[0].isdigit():
                rows.append(parts[1:])
            elif rows:
                break
    return rows


def launch_evidence(wd, name):
    """W4b-3c (e), W4b-3c prereg §11-4, §12-4: one native launch's evidence -- its deck, its .out.txt and whether it says 'Problem
    solved', its last KINSOL return, its endpoint pressure file (sha256), its step table with the dump markers."""
    f = lambda ext: os.path.join(wd, name + ext)                     # noqa: E731
    kl, pp = f(".out.kinsol.log"), f(".out.press.00001.pfb")
    rc = pf_logs.kinsol_returns(kl) if os.path.exists(kl) else None
    db = pf_logs.read_pfidb(f(".pfidb")) if os.path.exists(f(".pfidb")) else {}
    try:
        stop = float(db["TimingInfo.StopTime"]) if "TimingInfo.StopTime" in db else None
    except (TypeError, ValueError):
        stop = None
    return dict(deck=os.path.exists(f(".pfidb")), out_txt=os.path.exists(f(".out.txt")), stop=stop,
                solved=(("Problem solved" in open(f(".out.txt"), errors="replace").read()) if os.path.exists(f(".out.txt")) else None),
                kinsol=(rc[-1] if rc else None), press=(hashlib.sha256(open(pp, "rb").read()).hexdigest() if os.path.exists(pp) else None),
                table=_table_rows(f(".out.log")))


LAUNCH_OUTCOMES = ("completed", "early_dump", "failed", "caught_abort")   # W4b-3c §14-1: the host's work-log outcomes


def _rows_t(table):
    out = []
    for r_ in table or []:
        try:
            t_ = float(r_[0])
        except (ValueError, IndexError):
            continue
        out.append((t_, len(r_) >= 5 and str(r_[3]).isdigit()))
    return out


def outcome_evidence(e_, outcome, tol=1e-9):
    """W4b-3d (l): what a work-log outcome requires of a launch's evidence -- 'completed': its endpoint and a dump at the stop time;
    'early_dump': its endpoint and a dump before the stop; 'failed': no endpoint, a step table, and a table short of the stop or a failing
    last KINSOL return; 'caught_abort': no endpoint, a failing last KINSOL return, no 'Problem solved' (no table needed)."""
    rows, stop = _rows_t(e_.get("table")), e_.get("stop")
    dumps = [t_ for i, (t_, dmp) in enumerate(rows) if dmp and i > 0]
    bad_k = e_.get("kinsol") is not None and e_.get("kinsol") not in pf_logs.KINSOL_OK
    if stop is None:
        return ["no stop time in the deck"]
    if outcome == "completed":
        return [] if (e_["press"] is not None and any(abs(t_ - stop) <= tol for t_ in dumps)) else ["a 'completed' launch without its dump at the stop"]
    if outcome == "early_dump":
        return [] if (e_["press"] is not None and any(t_ < stop - tol for t_ in dumps)) else ["an 'early_dump' launch without an early dump"]
    if outcome == "failed":
        short = bool(rows) and rows[-1][0] < stop - tol
        return [] if (e_["press"] is None and rows and (short or bad_k)) else ["a 'failed' launch without its failure evidence"]
    if outcome == "caught_abort":
        return [] if (e_["press"] is None and bad_k and not e_.get("solved")) else ["a 'caught_abort' launch without its abort evidence"]
    return [f"not a work-log outcome: {outcome!r}"]


def launch_equal(new, old, outcome=None):
    """The evidence contract: each side complete (a deck, an .out.txt, a log; an endpoint has its step table); with the archived work-log
    `outcome` (W4b-3c §12-4, §14-1), 'completed' and 'early_dump' leave their endpoint and 'failed' and 'caught_abort' leave none --
    'Problem solved' is printed by failed ladder launches too, so it decides nothing; then the two sides equal on the solve, the last
    KINSOL return, the endpoint and the table with its dump markers. A required file missing on both sides fails."""
    if outcome is not None and outcome not in LAUNCH_OUTCOMES:
        raise ValueError(f"not a work-log outcome: {outcome!r}")
    why = []
    if outcome is not None:                                           # W4b-3d (l): the outcome validated against its evidence
        for side, e_ in (("replay", new), ("archive", old)):
            why += [f"{side}: {x}" for x in outcome_evidence(e_, outcome)]
    for side, e_ in (("replay", new), ("archive", old)):
        if not e_["deck"]:
            why.append(f"{side}: no deck")
        if not e_["out_txt"]:
            why.append(f"{side}: no .out.txt")
        if e_["table"] is None:
            why.append(f"{side}: no log")
        if e_["press"] is not None and not e_["table"]:
            why.append(f"{side}: an endpoint without a step table")
        if outcome in ("completed", "early_dump") and e_["press"] is None:
            why.append(f"{side}: a {outcome} launch without its endpoint")
        if outcome in ("failed", "caught_abort") and e_["press"] is not None:
            why.append(f"{side}: a {outcome} launch with an endpoint")
    why += [f"{f_} differs" for f_ in ("solved", "kinsol", "press", "table") if new[f_] != old[f_]]
    return why


def _restore_index(name):
    mm = _RUN.match(name)
    return int(mm.group(3) or 0) if mm else -1


def child_natives_equal(dn, do, k, offset, step_tables=True, ref_offsets=None):
    """§12-2: a child's complete native inventory (the decks of chunk k at restore index >= offset) against B2's, after the name map: the
    deck keys (file names mapped), every referenced input and the pressure output byte for byte, the step tables. §14-1: `ref_offsets`
    {chunk: offset} maps the names of other chunks inside these decks (the second child's decks name the first child's last output)."""
    offs = {int(k): int(offset)}
    offs.update({int(c_): int(o_) for c_, o_ in (ref_offsets or {}).items()})
    mp = name_map(offs)
    nn = [x for x in dg._decks(dn, k) if not offset or _restore_index(x) >= int(offset)]
    no = dg._decks(do, k)
    why = []
    try:
        mapped = {mp(x): x for x in nn}
    except ValueError as err:
        return dict(pass_=False, why=[str(err)], n_why=1, decks=len(no))
    if not no or sorted(mapped) != no:
        why.append(f"inventory: {len(nn)} decks against {len(no)}; only new {sorted(set(mapped) - set(no))[:5]}, only B2 {sorted(set(no) - set(mapped))[:5]}")
    for nm_o in sorted(set(mapped) & set(no)):
        nm_n = mapped[nm_o]
        dbn, dbo = (pf_logs.read_pfidb(os.path.join(dd_, nm + ".pfidb")) for dd_, nm in ((dn, nm_n), (do, nm_o)))
        if {k_: _safe(mp, v_) for k_, v_ in dbn.items()} != dbo:
            why.append(f"{nm_o}: deck keys differ after the map")
        for key in sorted(k_ for k_ in dbo if k_.endswith(".FileName")):
            fa, fb = os.path.join(dn, dbn.get(key, "")), os.path.join(do, dbo[key])
            if os.path.isfile(fa) != os.path.isfile(fb) or (os.path.isfile(fa) and open(fa, "rb").read() != open(fb, "rb").read()):
                why.append(f"{nm_o}: input {key}")
        en, eo = launch_evidence(dn, nm_n), launch_evidence(do, nm_o)   # W4b-3c (e): the per-launch evidence contract
        if not step_tables:                                           # the tables' presence is still required, their rows not compared
            en, eo = dict(en, table=(en["table"] and ["present"])), dict(eo, table=(eo["table"] and ["present"]))
        why += [f"{nm_o}: {x}" for x in launch_equal(en, eo)]
    return dict(pass_=not why, why=why[:20], n_why=len(why), decks=len(no))


def _map_ck(ck, offset, k):
    """A G3 checkpoint for the comparison with B2's: its refinement metadata dropped, the host's `ic` mapped by the bijection."""
    x = {f: y for f, y in ck.items() if f != "refine_meta"}
    h_ = dict(x.get("host") or {})
    ic = h_.get("ic")
    if isinstance(ic, (tuple, list)) and len(ic) == 2 and ic[0] == "pfb":
        h_["ic"] = (ic[0], _safe(name_map(offset, k=k), ic[1]))
    x["host"] = h_
    return x


# ---- §11-5, §12-3: A0a's projected copy -----------------------------------------------------------------------------------------------------
_NPZ_G3 = ("refine_log", "refine_depths", "host_work_log", "host_caught_aborts")


def _strip(rec):
    return {f: y for f, y in rec.items() if f not in LIN}


def project_a0a(src, dst, call=None):
    """Step 1: zero G3 activity (no refinement, every depth 0, empty queues, no caught abort, no rung-4 run, M40's refine columns zero, no
    discard event, the lineage at its no-trigger values). Step 2: a copy for W4b-3's identity -- the checkpoints without refine_meta;
    coupled.npz without the G3 keys and M40's refine columns; the stream and iterates.json without the lineage, the header's on_limit
    back to G2's 'flag' and max_refine dropped; every other file linked."""
    why = []
    z_ = np.load(os.path.join(src, "coupled.npz"), allow_pickle=True)
    js = lambda key: json.loads(str(z_[key])) if key in z_.files else []   # noqa: E731
    why += [f"missing G3 record {key_}" for key_ in _NPZ_G3 if key_ not in z_.files]   # W4b-3c (d): absent is not empty
    n_ch = int(np.asarray(z_["times"]).size - 1) if "times" in z_.files else -1
    if js("refine_log"):
        why.append("a refinement")
    if "refine_depths" in z_.files and np.any(np.asarray(z_["refine_depths"]) != 0):
        why.append("a chunk at depth > 0")
    if js("host_caught_aborts"):
        why.append("a caught abort")
    if any(int(x.get("rung", 0)) >= 4 for x in js("host_work_log")):
        why.append("a rung-4 run")
    names = [str(x) for x in z_["m40_names"]] if "m40_names" in z_.files else []
    onames = [x for x in names if x.startswith("other:")]
    keep_o = [i for i, x in enumerate(onames) if not x.startswith("other:refine_")]
    if names and "m40_other" in z_.files:
        oo = np.asarray(z_["m40_other"], float).reshape(-1, len(onames)) if onames else np.zeros((0, 0))
        drop_o = [i for i in range(len(onames)) if i not in keep_o]
        if drop_o and np.any(oo[:, drop_o] != 0):
            why.append("M40 refine work")
    cks = sorted(glob.glob(os.path.join(src, "checkpoints", "c*.npz")))
    loaded = []
    for p_ in cks:
        ck = np.load(p_, allow_pickle=True)["ck"].item()
        if (ck.get("refine_meta") or {}).get("queue"):
            why.append(f"{os.path.basename(p_)}: a forced queue")
        rm, jj = ck.get("refine_meta"), int(os.path.basename(p_)[1:5]) - 1   # W4b-3c (d): c<j+1> = the start of chunk j
        if not isinstance(rm, dict):
            why.append(f"{os.path.basename(p_)}: no refine_meta")
        else:
            for key_, want in (("cursor", jj), ("next_id", jj), ("flag_run", 0)):
                if rm.get(key_) != want:
                    why.append(f"{os.path.basename(p_)}: {key_} {rm.get(key_)!r} (want {want})")
            if "next" in rm and rm["next"] != dict(depth=0, parent=None, attempt_id=jj):
                why.append(f"{os.path.basename(p_)}: next {rm['next']!r}")
        loaded.append((p_, ck))
    lines = []
    for ln in open(os.path.join(src, "iterates.jsonl")):
        if not ln.strip():
            continue
        e_ = json.loads(ln)
        if e_.get("event") == "attempt_discard":
            why.append("a discard event")
        if e_.get("event") == "iterate" and (e_["rec"].get("depth", 0) != 0 or e_["rec"].get("parent") is not None):
            why.append("an evaluation off depth 0")
        if e_.get("event") == "iterate" and e_["rec"].get("attempt_id") != e_["rec"].get("k"):   # W4b-3c (d): one attempt per chunk
            why.append("an evaluation's attempt id off its chunk")
        if e_.get("event") == "chunk_commit" and (e_.get("depth", 0) != 0 or e_.get("parent") is not None or e_.get("attempt_id") != e_.get("k")):
            why.append("a commit off depth 0 or off its attempt id")
        if e_.get("event") == "header":                               # W4b-3c (d): the policy the projection rewrites, validated first
            st_ = e_.get("settings") or {}
            fbh = st_.get("feedback") or {}
            if fbh.get("on_limit") != "refine" or fbh.get("max_refine") != 2:
                why.append(f"header feedback {fbh.get('on_limit')!r} / max_refine {fbh.get('max_refine')!r}")
            ar = st_.get("host_abort_rung")
            if ar is None and call is not None:
                ar = call.get("host_abort_rung", (call.get("kw") or {}).get("host_abort_rung"))
            if ar is not True:
                why.append("the abort rung is recorded neither in the header nor in the call")
        lines.append(e_)
    commits = sorted(int(e_["k"]) for e_ in lines if e_.get("event") == "chunk_commit")
    if commits != list(range(n_ch)):
        why.append(f"commits {commits[:5]}... against {n_ch} chunks")
    if not any(e_.get("event") == "header" for e_ in lines):          # W4b-3d (n): the population, complete
        why.append("no stream header")
    want_ck = [f"c{j + 1:04d}.npz" for j in range(n_ch + 1)]
    if [os.path.basename(p_) for p_, _c in loaded] != want_ck:
        why.append(f"checkpoints {len(loaded)} against {n_ch + 1} (c0001..c{n_ch + 1:04d})")
    if "refine_depths" in z_.files and np.asarray(z_["refine_depths"]).size != n_ch:
        why.append(f"refine_depths of {np.asarray(z_['refine_depths']).size} against {n_ch} chunks")
    act = dict(pass_=not why, why=sorted(set(why))[:20])
    if os.path.exists(dst):
        raise SystemExit(f"{dst} exists: the projection is fresh")
    os.makedirs(os.path.join(dst, "checkpoints"))
    for p_, ck in loaded:
        np.savez(os.path.join(dst, "checkpoints", os.path.basename(p_)), ck=np.array({f: y for f, y in ck.items() if f != "refine_meta"}, dtype=object))
    arr = {f: z_[f] for f in z_.files if f not in _NPZ_G3}
    if names:
        keep_names = [x for x in names if not x.startswith("other:refine_")]
        arr["m40_names"] = np.array(keep_names, dtype=object)
        if "m40_other" in arr and onames:
            arr["m40_other"] = np.asarray(z_["m40_other"], float).reshape(-1, len(onames))[:, keep_o]
    np.savez(os.path.join(dst, "coupled.npz"), **arr)

    def fb_back(fb):
        fb = dict(fb or {})
        if fb.get("on_limit") == "refine":
            fb["on_limit"] = "flag"
        fb.pop("max_refine", None)
        return fb
    with open(os.path.join(dst, "iterates.jsonl"), "w") as fh:
        for e_ in lines:
            e_ = dict(e_)
            if e_.get("event") == "header" and isinstance((e_.get("settings") or {}).get("feedback"), dict):
                e_["settings"] = dict(e_["settings"], feedback=fb_back(e_["settings"]["feedback"]))
                e_["settings"].pop("host_abort_rung", None)           # W4b-3c (d): G2's header has no M51 option
            if e_.get("event") == "iterate":
                e_["rec"] = _strip(e_["rec"])
            if e_.get("event") == "chunk_commit":
                e_ = {f: y for f, y in e_.items() if f not in LIN}
            fh.write(json.dumps(e_) + "\n")
    pj = os.path.join(src, "iterates.json")
    if os.path.exists(pj):
        J = json.load(open(pj))
        J["feedback"] = fb_back(J.get("feedback")) if J.get("feedback") is not None else None
        J["records"] = [_strip(r_) for r_ in J.get("records", [])]
        json.dump(J, open(os.path.join(dst, "iterates.json"), "w"))
    for f in os.listdir(src):
        if f in ("checkpoints", "coupled.npz", "iterates.jsonl", "iterates.json"):
            continue
        os.symlink(os.path.abspath(os.path.join(src, f)), os.path.join(dst, f))
    return dict(activity=act, dst=dst)


# ---- §11-7, §12-7: the scoring --------------------------------------------------------------------------------------------------------------
def score(name, inp):
    """The frozen decision table: a demonstrated failure first, then a hit, otherwise unscored."""
    if name in ("P1", "P3"):
        xs = [inp.get(a_) for a_ in (("A0a", "A0b") if name == "P1" else ("A4", "A2"))]
        return "miss" if "fail" in xs else ("hit" if all(x == "pass" for x in xs) else "unscored")
    if name == "P2":
        xs = list(inp.get("N50") or [])
        return "miss" if any(x is False for x in xs) else ("hit" if len(xs) == 3 and all(x is True for x in xs) else "unscored")
    if name == "P4":
        x = inp.get("A3")
        return {"fail": "hit", "pass": "miss"}.get(x, "unscored")
    if name == "P5":
        x = inp.get("A1")
        return {"pass": "hit", "fail": "miss"}.get(x, "unscored")
    if name == "P6a":
        x = inp.get("V8")
        return "unscored" if x is None else ("hit" if x == "proceeds" else "miss")
    if name == "P6b":
        if not inp.get("proceeds"):
            return "unscored"
        out = list(inp.get("out") or [])                          # [ratio L1, ratio L2, S_eq L1, S_eq L2]
        want = ["pass", "pass", "fail", "fail"]
        bad = ("chunk-sensitive", "numerically unresolved")
        if any(o_ in bad or (o_ in ("pass", "fail") and o_ != w_) for o_, w_ in zip(out, want)):
            return "miss"
        return "hit" if out == want else "unscored"
    if name == "P7":
        s_ = []
        for a_ in ("A1", "A2"):
            x = inp.get(a_)
            if not x or not x[2]:
                s_.append(None)
            else:
                s_.append(float(x[0]) / float(x[1]) <= 0.10)
        return "miss" if False in s_ else ("hit" if all(x is True for x in s_) else "unscored")
    raise ValueError(name)


# ---- the references reused (§3, §11-8) ------------------------------------------------------------------------------------------------------
def reused_refs(src=SRC3):
    """W4b-3's ten A-R chain records, bound by their sha256 (not rerun: they do not depend on the coupled configuration)."""
    out = {}
    for r_ in b3.AR_REFS:
        p_ = os.path.join(src, f"W4b3_AR_{r_['ref']}.json")
        X = json.load(open(p_))
        out[r_["ref"]] = dict(complete=bool(X.get("complete")), stands=X.get("stands"), outcome=X.get("outcome"), sha256=z._sha_file(p_))
    return out


def _ck(arm, k_):
    return dg._ck_path(SRC3, arm, k_)


# ---- records, the binding, the order ------------------------------------------------------------------------------------------------------
def _key(x):
    return f"W4b3b_{x}"


_save, _load = dg._save, dg._load


def _crashed(X):
    return str((X or {}).get("outcome", "")).startswith("error")


def _config():
    return dict(G3=g3r_kw("FOw", "L1"), ARM_RUN=ARM_RUN, B_CASES=B_CASES, N_FIRST=N_FIRST, N_OFFSET=N_OFFSET, CAP_S=CAP_S, ALLOW_S=ALLOW_S,
                N_CAP_S=N_CAP_S, N_ALLOW_S=N_ALLOW_S, SRC3=SRC3, SRCD=SRCD)


def _config_sha():
    return hashlib.sha256(json.dumps(dg._canon(_config()), sort_keys=True).encode()).hexdigest()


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


def comparator_files():
    """§11-8: W4b-3's comparators (the A0 references, the reference registry), the reused A-R records and chain directories, the W4b-3
    checkpoints, streams and records the N gates start from, and W4b-3-diag's B0 / B2 directories."""
    fs = set(b3.comparator_files())
    for r_ in b3.AR_REFS:
        fs.add(os.path.join(SRC3, f"W4b3_AR_{r_['ref']}.json"))
        fs |= {p_ for p_ in glob.glob(os.path.join(SRC3, f"AR_{r_['ref']}", "**"), recursive=True) if os.path.isfile(p_)}
    fs.add(os.path.join(SRC3, "W4b3_B.json"))
    for a_, k_ in list(N_FIRST.items()) + [N51]:
        fs |= {p_ for p_ in (os.path.join(SRC3, f"W4b3_{a_}.json"), os.path.join(SRC3, a_, "iterates.jsonl"), _ck(a_, k_), _ck(a_, k_ + 1))
               if os.path.isfile(p_)}
        fs |= {p_ for p_ in glob.glob(os.path.join(SRC3, a_, f"c{k_:04d}*")) if os.path.isfile(p_)}
        fs |= {p_ for p_ in glob.glob(os.path.join(SRC3, a_, f"c{k_ - 1:04d}*")) if os.path.isfile(p_)}
    for a_ in N_FIRST:
        for t_ in ("B0", "B2"):
            fs |= {p_ for p_ in glob.glob(os.path.join(SRCD, f"{t_}_{a_}", "**"), recursive=True) if os.path.isfile(p_)}
    return sorted(fs)


def build_manifest(source_hashes):
    cmp_ = comparator_files()
    en, libs = z.exe_now(), d.exe_libs()
    why = [] if not (libs.get("error") or any(x is None for x in (libs.get("libs") or {}).values())) else ["the executable's libraries are not all hashed"]
    return dict(pass_=not why, why=why, source=dict(source_hashes), comparators=z.hash_files(cmp_), exe=dict(ref=en, now=en), exe_libs=libs,
                config=dict(sha256=_config_sha()), n_source=len(source_hashes), n_comparators=len(cmp_))


def manifest_verify(Mf):
    allp = dict(Mf.get("source") or {})
    allp.update(Mf.get("comparators") or {})
    missing = sorted(p_ for p_ in allp if not os.path.isfile(p_))
    now = z.hash_files([p_ for p_ in allp if p_ not in missing])
    changed = sorted(p_ for p_, s_ in now.items() if s_ != allp[p_])
    en = z.exe_now()
    ew = [kk for kk in z.EXE_KEYS if en.get(kk) != ((Mf.get("exe") or {}).get("ref") or {}).get(kk)]
    why = (["the manifest is empty"] if not allp else []) + ([f"{len(changed)} files changed (first {changed[0]})"] if changed else []) + \
        ([f"{len(missing)} files missing (first {missing[0]})"] if missing else []) + ([f"the executable differs: {ew}"] if ew else []) + \
        ([] if d.exe_libs() == Mf.get("exe_libs") else ["the executable's libraries differ"]) + \
        ([] if _config_sha() == (Mf.get("config") or {}).get("sha256") else ["the configuration differs"])
    return dict(pass_=not why, why=why, changed=changed[:20], missing=missing[:20], n=len(allp), at=time.strftime("%Y-%m-%dT%H:%M:%S"))


def provenance():
    p_ = d.provenance()
    p_["driver_sha256"] = z._sha_file(os.path.abspath(__file__))
    p_["run_path_status"] = [x for x in b3.h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    return p_


def _binding(out, rec, stage):
    """The manifest frozen in `rec` verified; the driver and run path as recorded; commits since then may change stage A's note alone."""
    v_ = manifest_verify(rec["manifest"])
    if not v_["pass_"]:
        raise SystemExit(f"{stage} refuses: the manifest does not verify: {v_['why'][:3]}")
    a_, p_ = rec.get("provenance") or {}, provenance()
    for kk in ("run_path_status", "driver_sha256"):
        if a_.get(kk) != p_.get(kk):
            raise SystemExit(f"{stage} refuses: {kk} differs from the binding's record")
    if a_.get("git_head") != p_.get("git_head"):
        ch = dg.commits_since(a_.get("git_head"), p_.get("git_head"))
        if not all(all(_NOTE.search(x) for x in c_) for c_ in ch):
            raise SystemExit(f"{stage} refuses: the commits since the binding change {[x for c_ in ch for x in c_][:5]}")
    return dict(pass_=True, n=v_["n"], at=v_["at"], git_head=p_.get("git_head"))


def require_B(out, stage):
    B = _load(out, _key("B"))
    if B is None or not B.get("all_pass"):
        raise SystemExit(f"{stage} refuses: B has not passed")
    return _binding(out, B, stage)


def _exit(out, name, rec_key="B"):
    R = _load(out, _key(rec_key)) or {}
    v_ = manifest_verify(R.get("manifest") or {})
    if not v_["pass_"]:
        raise SystemExit(f"{name}: the exit check failed, nothing saved: {v_['why'][:3]}")
    return v_


def order_check(out, run):
    """§7, §11-9: stage A in order (a crash stops it); stage B after SA lets V8 proceed and B2 has passed, in its order."""
    require_B(out, run)
    if run in ORDER_A:
        for prev in ORDER_A[:ORDER_A.index(run)]:
            X = _load(out, _key(prev))
            if X is None:
                raise SystemExit(f"{run} refuses: {prev} has not run")
            if _crashed(X):
                raise SystemExit(f"{run} refuses: {prev} ended in a stage crash -- Arik's call")
        return
    if run in B_RUNS:
        SA = _load(out, _key("SA")) or {}
        if not ((SA.get("table") or {}).get("V8") or {}).get("proceeds"):
            raise SystemExit(f"{run} refuses: V8 does not proceed at SA")
        if not (_load(out, _key("B2")) or {}).get("pass_"):
            raise SystemExit(f"{run} refuses: B2 has not passed")
        for prev in B_RUNS[:B_RUNS.index(run)]:
            if _load(out, _key(prev)) is None:
                raise SystemExit(f"{run} refuses: {prev} has not run")
        return
    raise SystemExit(f"not a W4b-3b run: {run!r}")


def run_spec(name):
    if name in ARM_RUN:
        case, lv = ARM_RUN[name]
        return dict(name=name, case=case, lv=lv, stage="A", controlled=name in CONTROLLED, cap_s=CAP_S[name], fo=b3._family(case) == "rc_fo")
    for c_, lv in B_CASES:
        if name == f"{c_}_{lv}":
            return dict(name=name, case=c_, lv=lv, stage="B", controlled=True, cap_s=CAP_S[name], fo=False)
    raise SystemExit(f"not a W4b-3b run: {name!r}")


def _used_s(out, stage):
    pre = {"A": ORDER_A, "B": B_RUNS, "N": N_RUNS}[stage]
    tot = 0.0
    for nm in pre:
        X = _load(out, _key(f"launch_{nm}"))
        tot += float(((X or {}).get("launch") or {}).get("wall_s", 0.0))
    return tot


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


def _launch_child(out, name, stage_arg, cap, allow, used, deviation, log):
    """A child under its hard deadline (min(cap, the allowance left)); the launch record; a child that exits without its record is a crash."""
    left = allow - used
    if left <= 0:
        _save(out, _key(name), dict(prereg=PREREG, run=name, outcome="not attempted (allowance)"))
        return None
    pw = d.power_gate(deviation, log)
    dl = min(cap, left)
    cmd = ["caffeinate", "-s", "-i", sys.executable, os.path.abspath(__file__), "--stage", stage_arg, "--run", name, "--out", out]
    res = d.launch(cmd, dl, env=os.environ.copy(), cwd=HERE, log=log)
    _save(out, _key(f"launch_{name}"), dict(prereg=PREREG, run=name, launch=res, power=pw, deadline_s=dl, cmd=cmd))
    if _load(out, _key(name)) is None:
        why = "terminated at its deadline" if res.get("killed") else f"the child exited {res.get('rc')} without a record"
        _save(out, _key(name), dict(prereg=PREREG, run=name, outcome=("censored (deadline)" if res.get("killed") else f"error: {why}"), launch=res))
        if not res.get("killed"):
            raise SystemExit(f"{name}: {why} -- a stage crash, Arik's call")
    return res


# ---- the native gates (§2, §11-3, §12-2) ---------------------------------------------------------------------------------------------------
def _n_kw(arm, dt, ck, sd, g3):
    kw = g3r_kw(ARM_RUN[arm][0], "L1") if g3 else b3.g2r_kw(ARM_RUN[arm][0], "L1")
    kw.update(start=ck, src_dir=sd, schedule=[float(dt)], t_end=ph.rnd(float(ck["t"]) + float(dt)))
    return kw


def next_length(arm, ck, tmp):
    """§12-2: the adaptive rule's next length from a state, with the case's own horizon and switches."""
    case = ARM_RUN[arm][0]
    cs = b3.case_spec(case)
    kw = b3.g2r_kw(case, "L1")
    host = ph.ParFlowHost(cs["cfg"], tmp, ic=cs["ic"] or ("const", -150.0), tol_factor=kw["host_tol_factor"],
                          max_step_frac=kw["host_max_step_frac"], restart_split=int(kw["host_restart_split"]))
    c_, _net, _info, _rain, _dd = w.coupler_for(cs["cfg"], cs["kind"], cs["S_eff"], host, **b3.coupler_kw(kw))
    return float(c_.chunk_length(float(ck["t"]), float(kw["t_end"]), dict(ck["q_hat"]), dict(ck["q_prev"])))


def stage_nchild(out, run, deviation=None, log=print):
    """One native gate run: N0 (G2r) or N50 / N51 (G3) from W4b-3's checkpoint, staged copies, a fresh directory; then its reading."""
    tag, arm = run.split("_")
    Bp = _load(out, _key("Bpre"))
    if Bp is None or not Bp.get("pass_"):
        raise SystemExit(f"{run} refuses: B's tests and manifest have not passed")
    mv = _binding(out, Bp, run)
    pw = d.power_gate(deviation, log)
    k_ = N51[1] if tag == "N51" else N_FIRST[arm]
    st0 = dg._stream(SRC3, arm)
    old = dg._chunk(st0["records"] if tag != "N51" else st0["partial"], k_)
    dt = float(old[0]["dt"])
    sd, ck, staged, ck_sha = dg._stage_src(out, run, arm, k_)
    kw = _n_kw(arm, dt, ck, sd, g3=(tag != "N0"))
    cs = b3.case_spec(ARM_RUN[arm][0])
    kw["log_header"] = dict(prereg=PREREG, run=run, arm=arm, k=k_, checkpoint_sha256=ck_sha)
    wd = os.path.join(out, run)
    rec = dict(prereg=PREREG, run=run, arm=arm, k=k_, dt=dt, staged=staged, checkpoint_sha256=ck_sha, power=pw, manifest_check=mv,
               provenance=provenance(), aborted=None)
    t0 = time.perf_counter()
    try:
        w.run_coupled(cs["cfg"], cs["kind"], cs["S_eff"], w.fresh(wd), log=log, ic=cs["ic"], **kw)
    except (RuntimeError, SystemExit) as err:
        cl = b3.classify_failure(err, wd)
        rec["failure_evidence"] = cl
        if cl["kind"] != "infeasible":
            rec.update(outcome=f"error: {err!r}", wall_s=time.perf_counter() - t0)
            _save(out, _key(run), rec)
            raise
        rec["aborted"] = f"{type(err).__name__}: {err}"
    rec["wall_s"] = time.perf_counter() - t0
    with b3.traced_inputs() as seen:
        st = w.read_iterates_jsonl(os.path.join(wd, "iterates.jsonl"))
        commits = sorted(st["commits"] or [], key=lambda x: int(x["k"]))
        cks = sorted(glob.glob(os.path.join(wd, "checkpoints", "c*.npz")))
        if tag == "N0":
            I = dict(records=dg.records_equal(dg._chunk(st["records"] + st["partial"], 0), old, k_),
                     natives=dg.natives_equal(wd, os.path.join(SRC3, arm), k_),
                     end=(dg.state_equal(dg.dd.load_ck(cks[-1]), dg.dd.load_ck(_ck(arm, k_ + 1))) if len(cks) >= 2 else dict(pass_=False)))
            rec["gate"] = dict(I, pass_=bool(all(x["pass_"] for x in I.values())))
        elif tag == "N50":
            b2 = os.path.join(SRCD, f"B2_{arm}")
            s2 = w.read_iterates_jsonl(os.path.join(b2, "iterates.jsonl"))
            parent = [x for x in st.get("discarded", []) if int(x["k"]) == 0 and int(x["attempt"]) == 0]
            pid = parent[0].get("attempt_id") if parent else None     # W4b-3c (e): the children must name this parent
            cid = [c_.get("attempt_id") for c_ in commits] + [None, None]   # W4b-3d review finding 3: each child's id from its commit event
            c1 = [x for x in st["records"] if int(x["k"]) == 0]
            c2 = [x for x in st["records"] if int(x["k"]) == 1]
            b1 = dg._chunk(s2["records"], 0)
            bb2 = dg._chunk(s2["records"], 1)
            ckb = sorted(glob.glob(os.path.join(b2, "checkpoints", "c*.npz")))
            z_ = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
            rl = json.loads(str(z_["refine_log"])) if "refine_log" in z_.files else []
            G = dict(parent=parent_records_equal(parent, old, k_),
                     structure=dict(pass_=bool(len(commits) == 2 and [c_.get("depth") for c_ in commits] == [1, 1]
                                               and not any(c_.get("flagged") for c_ in commits) and len(rl) == 1
                                               and len(cks) >= 3 and dg.dd.load_ck(cks[-1]).get("refine_meta", {}).get("queue") == []),
                                    commits=[dict(depth=c_.get("depth"), flagged=c_.get("flagged")) for c_ in commits], refinements=len(rl)),
                     child1=child_records_equal(c1, b1, N_OFFSET, k_map=0, parent_id=pid, expect_id=cid[0]),
                     child2=child_records_equal(c2, bb2, 0, k_map=1, parent_id=pid, expect_id=cid[1]),
                     natives1=child_natives_equal(wd, b2, k_, N_OFFSET), natives2=child_natives_equal(wd, b2, k_ + 1, 0, ref_offsets={k_: N_OFFSET}))
            if len(cks) >= 3 and len(ckb) >= 3:
                G["state1"] = dg.state_equal(_map_ck(dg.dd.load_ck(cks[1]), N_OFFSET, k_), dg.dd.load_ck(ckb[1]))
                G["state2"] = dg.state_equal(_map_ck(dg.dd.load_ck(cks[-1]), 0, k_ + 1), dg.dd.load_ck(ckb[-1]))
                tmp = os.path.join(out, f"{run}_rule")
                n_g3, n_b2 = next_length(arm, dg.dd.load_ck(cks[-1]), tmp + "_g3"), next_length(arm, dg.dd.load_ck(ckb[-1]), tmp + "_b2")
                G["next"] = dict(pass_=bool(n_g3 == n_b2), g3=n_g3, b2=n_b2)
            else:
                G["states"] = dict(pass_=False, why="checkpoints missing")
            rec["gate"] = dict(G, pass_=bool(all(x["pass_"] for x in G.values())))
        else:
            z_ = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True) if os.path.exists(os.path.join(wd, "coupled.npz")) else None
            wl = json.loads(str(z_["host_work_log"])) if z_ is not None and "host_work_log" in z_.files else []
            rec["report"] = dict(commits=[dict(depth=c_.get("depth"), flagged=c_.get("flagged"), dt=c_.get("dt")) for c_ in commits],
                                 reached=bool(commits and abs(float(commits[-1]["t_end"]) - float(kw["t_end"])) <= 1e-9),
                                 refinements=(json.loads(str(z_["refine_log"])) if z_ is not None and "refine_log" in z_.files else None),
                                 caught_aborts=(json.loads(str(z_["host_caught_aborts"])) if z_ is not None and "host_caught_aborts" in z_.files else None),
                                 rung4=[x for x in wl if int(x.get("rung", 0)) >= 4])
    rec.update(outcome=("aborted" if rec["aborted"] else "ran"), power_end=d.power(), inputs=dg.digests_strict(seen),
               manifest_end=_exit(out, run, "Bpre"))
    _save(out, _key(run), rec)
    log(f"  {run}: {rec['outcome']}; gate {(rec.get('gate') or {}).get('pass_')}; {rec['wall_s']:.0f} s")


# ---- B (§6, §7, §11-9) ---------------------------------------------------------------------------------------------------------------------
def stage_B(out, deviation=None, log=print):
    """The package's tests, the network and cases suites (the coupler and the host changed), the source closure before and after them, the
    manifest (Bpre); then N0, N50 and N51 in children under their deadlines; B passes when the tests, the closure, the manifest, N0 and N50
    pass (N51 is reported)."""
    import concurrent.futures as cf
    import subprocess
    import xml.etree.ElementTree as ET
    if _load(out, _key("B")) is not None or _load(out, _key("Bpre")) is not None:
        raise SystemExit("B exists (written once)")
    pw = d.power_gate(deviation, log)
    os.makedirs(out, exist_ok=True)
    t0 = time.perf_counter()
    for c_ in ("FOw",) + b3.V4_CASES + b3.V8_CASES:
        g3r_kw(c_, "L1")
    src0 = z.hash_files(source_files())
    prov = provenance()
    net_dir = os.path.join(REPO, "network")

    def suite(key_, cwd, args):
        xml = os.path.join(out, f"B_{key_}_junit.xml")
        p_ = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd, capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {x: sum(1 for v_ in cases.values() if v_ == x) for x in ("passed", "failed", "skipped")}
        return key_, dict(returncode=p_.returncode, counts=counts, failed=[x for x, v_ in cases.items() if v_ == "failed"], tail=p_.stdout.splitlines()[-3:],
                          wall_s=time.perf_counter() - t0)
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
    pre_ok = bool(tests_pass and frozen["pass_"] and mf and mf.get("pass_"))
    _save(out, _key("Bpre"), dict(prereg=PREREG, power=pw, provenance=prov, results=res, tests_pass=tests_pass, source_frozen=frozen, manifest=mf,
                                  manifest_error=err, pass_=pre_ok))
    log(f"  Bpre: tests {tests_pass}; frozen {frozen['pass_']}; manifest {(mf or {}).get('pass_')} ({(mf or {}).get('n_source')} source, "
        f"{(mf or {}).get('n_comparators')} comparators); pass {pre_ok}")
    if not pre_ok:
        raise SystemExit("B failed before the native gates: nothing runs")
    gates = {}
    for run in N_RUNS:
        _launch_child(out, run, "nchild", N_CAP_S, N_ALLOW_S, _used_s(out, "N"), deviation, log)
        X = _load(out, _key(run)) or {}
        gates[run] = dict(outcome=X.get("outcome"), gate=(X.get("gate") or {}).get("pass_"), report=X.get("report"),
                          sha256=z._sha_file(os.path.join(out, _key(run) + ".json")))
    n_ok = all(gates[r_]["gate"] is True for r_ in N_RUNS if not r_.startswith("N51"))
    rec = dict(prereg=PREREG, power=pw, power_end=d.power(), provenance=prov, results=res, tests_pass=tests_pass, source_frozen=frozen, manifest=mf,
               manifest_error=err, gates=gates, wall_s=time.perf_counter() - t0, all_pass=bool(pre_ok and n_ok))
    _save(out, _key("B"), rec)
    log(f"  B: N gates {[(r_, gates[r_]['gate']) for r_ in N_RUNS]}; all pass {rec['all_pass']}")
    if not rec["all_pass"]:
        raise SystemExit("B failed: stage A does not run (§11-9)")


# ---- stage A and stage B runs ------------------------------------------------------------------------------------------------------------
def _activity(wd):
    """§3: a run's refinements, depths, caught aborts and rung-4 runs (from its archive)."""
    p_ = os.path.join(wd, "coupled.npz")
    if not os.path.exists(p_):
        return None
    z_ = np.load(p_, allow_pickle=True)
    js = lambda key: json.loads(str(z_[key])) if key in z_.files else []   # noqa: E731
    dep = [int(x) for x in z_["refine_depths"]] if "refine_depths" in z_.files else []
    return dict(refinements=len(js("refine_log")), committed=len(dep), depth_positive=sum(1 for x in dep if x > 0),
                max_depth=max(dep) if dep else 0, flagged=int(np.sum(np.asarray(z_["fb_flag"], bool)[1:])) if "fb_flag" in z_.files else None,
                caught_aborts=len(js("host_caught_aborts")), rung4=sum(1 for x in js("host_work_log") if int(x.get("rung", 0)) >= 4))


def log_header_of(name, case, lv):
    """§14-3: the stream header's caller -- W4b-3's rule: A0a and A0b in G2's shape (`prereg`, `arm` and `change` free in the identity), the
    other runs by run, case and level."""
    if name in b3.A0_CHANGE:
        return dict(prereg=PREREG, arm=name, window="fo", contact_override=b3.G2R["contact_override"], change=f"G3 (W4b-3b): {b3.A0_CHANGE[name]}")
    return dict(prereg=PREREG, run=name, case=case, level=lv)


def m2_logs(recs, n_):
    """§14-3: the M2 record's `logs` as W4b-3's stage_M2 writes them."""
    eq = [bool((x.get("logs") or {}).get("equal")) for x in recs if not x.get("stalled")]
    return dict(all_equal=bool(recs and len(eq) == n_ and all(eq)),
                not_equal=[x["k"] for x in recs if not x.get("stalled") and not (x.get("logs") or {}).get("equal")])


def run_readings(rec, wd, case, kw, log=print):
    """W4b-3's readings of a run from its archive, written into `rec`; returns the traced inputs. §14-2: M40 by W4b-3's `m40_of`."""
    zp = os.path.join(wd, "coupled.npz")
    with b3.traced_inputs() as seen:
        if os.path.exists(zp):
            zz = np.load(zp, allow_pickle=True)
            n_ = int(np.asarray(zz["times"]).size - 1)
            if case == "FOw":                                      # W4b-3 §11-2: the record W4b-2v's own-schedule readers read
                rec.update(schedule=[ph.rnd(float(x)) for x in np.diff(np.asarray(zz["times"], float))], host_tol_factor=kw["host_tol_factor"])
                i_._finish(rec, wd, log)
            else:
                rec.update(rungs=(b3.rungs_by_piece(wd, kw["host_tol_factor"], abort_rung=True) if kw.get("host_abort_rung")
                                  else v.rungs(wd, kw["host_tol_factor"])),   # W4b-3c (c): five rungs, piece by piece, under M51
                           native_failures=v._native_failures(wd), M40=b3.m40_of(wd),
                           accepted_steps=v.accepted_steps(json.loads(str(zz["rows"]))))
            rec["M43"] = u.m43_check_u(zz, [int(kw["network_substeps"])] * n_)
            rec["chunks"] = n_
        rec["g3_activity"] = _activity(wd)
        if os.path.exists(os.path.join(wd, "iterates.jsonl")) and kw.get("host_abort_rung"):
            rec["native_by_disposition"] = native_by_disposition(wd)   # W4b-3c (a): the native work by attempt disposition
    return seen


def stage_child(out, name, deviation=None, log=print):
    """One screen or stage B run under G3 (A0a on C_id's schedule) with its matched control where registered; a model failure is a reading
    ('infeasible'), any other exception a crash; then W4b-3's readings and the run's G3 activity."""
    sp = run_spec(name)
    if _load(out, _key(name)) is not None:
        raise SystemExit(f"{name} exists (written once)")
    order_check(out, name)
    mv = require_B(out, name)
    pw = d.power_gate(deviation, log)
    case, lv = sp["case"], sp["lv"]
    cs = b3.case_spec(case)
    kw = g3_a0a_kw() if name == "A0a" else g3r_kw(case, lv)
    kw["log_header"] = log_header_of(name, case, lv)
    wd = os.path.join(out, name)
    rec = dict(prereg=PREREG, run=name, arm=name, case=case, level=lv, stage=sp["stage"], call=z.call_record((cs["cfg"], cs["kind"], cs["S_eff"], name), kw),
               ic=cs["ic"], power=pw, provenance=provenance(), manifest_check=mv, error=None, infeasible=None)
    saved = w.Coupler_stop_rule
    w.Coupler_stop_rule = d.disk_rule(saved, out)
    t0 = time.perf_counter()
    cpl = ctl = None
    try:
        if sp["controlled"]:
            dd_ = w.pair(out, name, cs["cfg"], cs["kind"], cs["S_eff"], log, ic_of=((lambda _c: cs["ic"]) if cs["ic"] is not None else None), **kw)
            cpl, ctl = dd_["coupled"], dd_["control"]
        else:
            cpl, _res, _host = w.run_coupled(cs["cfg"], cs["kind"], cs["S_eff"], w.fresh(wd), log=log, ic=cs["ic"], **kw)
    except (RuntimeError, SystemExit) as err:
        cl = b3.classify_failure(err, wd)
        rec["failure_evidence"] = cl
        if cl["kind"] != "infeasible":
            rec.update(outcome=f"error: {err!r}", error=repr(err), wall_s=time.perf_counter() - t0, power_end=d.power())
            _save(out, _key(name), rec)
            raise
        rec["infeasible"] = f"{type(err).__name__}: {err}"
    except BaseException as err:                                   # noqa: BLE001 -- a crash: recorded, raised
        rec.update(outcome=f"error: {err!r}", error=repr(err), wall_s=time.perf_counter() - t0, power_end=d.power())
        _save(out, _key(name), rec)
        raise
    finally:
        w.Coupler_stop_rule = saved
    rec["wall_s"] = time.perf_counter() - t0
    rec["native"] = n2.native_totals(wd)
    rec["stopped"] = (cpl or {}).get("stopped")
    if cpl is not None:
        rec.update(t_end_coupler=cpl["t_end_coupler"], t_end_host=cpl["t_end_host"], coupled=b3._scalars(cpl))
    if ctl is not None:
        rec["control"] = b3._scalars(ctl)
    seen = run_readings(rec, wd, case, kw, log)
    rec.update(outcome=("ran" if cpl is not None else "ran (infeasible)"), power_end=d.power(), inputs=dg.digests_strict(seen),
               manifest_end=_exit(out, name))
    _save(out, _key(name), rec)
    log(f"  {name}: {rec['wall_s']:.0f} s; stopped {rec['stopped']}; infeasible {rec['infeasible']}; activity {rec['g3_activity']}")


def stage_run(out, name, deviation=None, log=print):
    """A run's parent: the order, the deadline min(cap, the stage's allowance left), the child under it."""
    sp = run_spec(name)
    order_check(out, name)
    if _load(out, _key(name)) is not None:
        raise SystemExit(f"{name} exists (written once)")
    for p_ in (os.path.join(out, name), os.path.join(out, name + "_ctl")):
        if os.path.exists(p_):
            raise SystemExit(f"{p_} exists: a run directory is fresh")
    if d.free_gb(out) < d.DISK_MIN_GB:
        raise SystemExit(f"{name} refuses: fewer than {d.DISK_MIN_GB:.0f} GB free")
    with _locked(out, name):
        _launch_child(out, name, "child", sp["cap_s"], ALLOW_S[sp["stage"]], _used_s(out, sp["stage"]), deviation, log)


def stage_M(out, name, deviation=None, log=print):
    """W4b-3 §11-5, §12-3: the M2 meter of an FO run (A0a, A0b, A4) in W4b-2g's format, then the per-piece link and the sink report."""
    sp = run_spec(name)
    if not sp["fo"]:
        raise SystemExit(f"{name}: the M2 meter reads the FO network only")
    jkey, lkey = _key(f"M2_{name}"), _key(f"link_{name}")
    for kk in (jkey, lkey):
        if _load(out, kk) is not None:
            raise SystemExit(f"{kk} exists (written once)")
    md, wd = os.path.join(out, f"M2_{name}"), os.path.join(out, name)
    if _load(out, _key(name)) is None or not os.path.exists(os.path.join(wd, "coupled.npz")):
        raise SystemExit(f"{name} has no archive to meter")
    if os.path.exists(md):
        raise SystemExit(f"{md} exists: fresh")
    mv = require_B(out, f"M2 {name}")
    pw = d.power_gate(deviation, log)
    ds = float(b3.M_DEADLINE_S[sp["lv"]])
    rec = dict(prereg=PREREG, arm=name, kind="M2", power=pw, provenance=provenance(), deadline_s=ds, manifest_check=mv,
               rule="W4b-2u §8-7's no-solve terminal-step rule on every booked piece; the pieces aggregated per coupled chunk (W4b-2g §10-5)")
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    t = np.asarray(zz["times"], float)
    rows = json.loads(str(zz["piece_rows"]))
    n_ = len(rows)
    t0 = time.perf_counter()
    with _locked(out, f"M2_{name}"):
        try:
            g_, reg = b3.meter_geom(sp["case"])
            with u._no_solve_patch():
                recs, meters, info = k.replay_set(out, f"M2_{name}", wd, rows, n_, 1.0, g_, reg, True, deadline=u._clock() + ds, clock=u._clock,
                                                  log=log, booked=True)
        except Exception as err:                                   # noqa: BLE001 -- recorded
            recs, meters, info = [], [], dict(deadline_hit=False, error=repr(err), n=n_, n_done=0)
    rec["no_solve"] = u._no_solve_check(wd, md, recs)
    pad = [None] * max(0, n_ - len(recs))
    per = [None if x.get("stalled") else x.get("resid_ss_meter") for x in recs] + pad
    cR = [None if x.get("stalled") else x.get("c_R") for x in recs] + pad
    allm = list(meters) + [None] * max(0, n_ - len(meters))
    pnpz = os.path.join(out, f"M2_{name}_pieces_meter.npz")
    u.q._save_meters(pnpz, allm)
    u.q._save_meters(os.path.join(out, f"M2_{name}_meter.npz"), g.aggregate_meters_g(rows, allm, b3.G2R["drain_pieces"]))
    by, byc = {}, {}
    for r_, a_, c_ in zip(rows, per, cR):
        by.setdefault(int(r_["chunk"]), []).append(a_)
        byc.setdefault(int(r_["chunk"]), []).append(c_)
    rec.update(n_coupled=len(by), resid_ss_coupled=[None if any(x is None for x in by[c_]) else float(sum(by[c_])) for c_ in sorted(by)],
               c_R_coupled=[None if any(x is None for x in byc[c_]) else float(sum(byc[c_])) for c_ in sorted(byc)])
    try:
        rec.update(resid_ss_to=u.q._to_endpoints(t, rec["resid_ss_coupled"]), c_R_to=u.q._to_endpoints(t, rec["c_R_coupled"]))
    except Exception as err:                                       # noqa: BLE001
        rec.update(resid_ss_to=None, c_R_to=None, endpoints_error=repr(err))
    rec.update(chunks=recs, info=info, n=n_, metered=sum(1 for x in recs if not x.get("stalled")),
               stalled=[x["k"] for x in recs if x.get("stalled")] + list(range(len(recs), n_)), I1=u.q._gate_summary(recs, "I1"),
               I2=u.q._gate_summary(recs, "I2"), steps=int(sum(int(x.get("steps") or 0) for x in recs)), norms=k.norm_gate([x.get("norms") for x in recs] + pad),
               logs=m2_logs(recs, n_), replay_wall_s=info.get("wall_s"), wall_s=time.perf_counter() - t0,
               cost_limited=bool(info.get("deadline_hit")), power_end=d.power(), manifest_end=_exit(out, f"M2 {name}"))
    _save(out, jkey, rec)
    m49recs = json.loads(str(zz["m49_pieces"])) if "m49_pieces" in zz.files else []
    _save(out, lkey, dict(prereg=PREREG, run=name, link=b3.piece_meter_link(m49recs, rows, pnpz, np.asarray(zz["seg_capture"], float)),
                          sink=b3.sink_report(pnpz, n_)))
    log(f"  M2 {name}: {rec['metered']} / {n_}; I1 {rec['I1']['pass_']}; I2 {rec['I2']['pass_']}")


# ---- SA (§3, §11-5, §11-7, §11-10) ------------------------------------------------------------------------------------------------------------
def _screen_of(out, name):
    X = _load(out, _key(name))
    if X is None or X.get("outcome") == "not attempted (allowance)":
        return None, None
    sp = run_spec(name)
    ev = b3.run_evidence(os.path.join(out, name), sp["case"], X, ctl_dir=(os.path.join(out, name + "_ctl") if sp["controlled"] else None))
    if sp["fo"] and "m49" in ev:
        lk = (_load(out, _key(f"link_{name}")) or {}).get("link")
        ev["m49"] = dict(ev["m49"], meter_link=lk, pass_=bool(ev["m49"].get("pass_") and (lk or {}).get("pass_")))
    return b3.screen(ev, rc=(b3.case_spec(sp["case"])["kind"] == "rc")), ev


def a0a_reading(out):
    """§11-5, §12-3: step 1 zero activity; step 2 W4b-3's repaired identity on the projected copy against G2; the link, the cap, the controls
    and the meter link on the run's own archive."""
    X = _load(out, _key("A0a"))
    wd = os.path.join(out, "A0a")
    if X is None or not os.path.exists(os.path.join(wd, "coupled.npz")):
        return dict(pass_=False, state="not read", outcome=(X or {}).get("outcome"))
    pj = project_a0a(wd, os.path.join(out, "A0a_projected"), call=X.get("call"))
    G2rec = json.load(open(os.path.join(g.OUT, "W4b2g_G2.json")))
    ident = b3.a0a_identity(pj["dst"], b3.G2_DIR, _load(out, _key("M2_A0a")), json.load(open(os.path.join(g.OUT, "W4b2g_M2_G2.json"))),
                            os.path.join(out, "M2_A0a_meter.npz"), os.path.join(g.OUT, "M2_G2_meter.npz"), repaired=True,
                            **b3._native_inventory(X, G2rec))
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    sp, net, ss, _info = b3._constructed("FOw")
    area = float(sp["cfg"].dx * sp["cfg"].dy)
    recs = json.loads(str(zz["m49_pieces"]))
    ret = sorted((r_ for r_ in json.load(open(os.path.join(wd, "iterates.json")))["records"] if r_.get("retained")), key=lambda r_: int(r_["k"]))
    link = b3.m49_link(recs, np.asarray(zz["seg_capture"], float), ss, [s_.sid for s_ in net.segments], area)
    cap = b3.cap_check(recs, [r_["accepted"] for r_ in ret], np.asarray(zz["V_seg"], float), np.asarray(zz["times"], float), net, ss, area)
    ctrl = b3.controls_audit(wd)
    mlink = (_load(out, _key("link_A0a")) or {}).get("link") or dict(pass_=False, why=["no meter link record"])
    ok = bool(pj["activity"]["pass_"] and ident["pass_"] and link["pass_"] and cap["pass_"] and ctrl["pass_"] and mlink.get("pass_"))
    return dict(pass_=ok, state=("pass" if ok else "fail"), activity=pj["activity"], identity=ident, link=link, cap=cap, controls=ctrl, meter_link=mlink)


def a0b_reading(out):
    """W4b-3 §11-2 on G3's A0b: its acceptance, the M49 checks and links, the departure from G2 and the no-deterioration against D160 on the
    frozen 1,640 keys (their sha256 as W4b-3's B froze it)."""
    X = _load(out, _key("A0b"))
    wd = os.path.join(out, "A0b")
    if X is None or not os.path.exists(os.path.join(wd, "coupled.npz")):
        return dict(pass_=False, state="not read", outcome=(X or {}).get("outcome"))
    Xa, items = b3.obs_items(out, "A0b", _key("A0b"), _key("M2_A0b"), os.path.join(out, "M2_A0b_meter.npz"))
    PG, PD = g.part_g2(g.OUT, "G2")["P"]["items"], d.part_d(g.SRC_D, "D160")["P"]["items"]
    pop = b3.obs_population(PG, "G2", PD, "D160")
    frozen = ((json.load(open(os.path.join(SRC3, "W4b3_B.json"))).get("readings") or {}).get("a0b_reader") or {}).get("pop_sha")
    pop_ok = bool(len(pop) == b3.A0B_N and b3.pop_sha(pop) == frozen)
    rd = b3.a0b_reading(b3.obs_distance(items, "A0b", PG, "G2", pop), b3.obs_distance(items, "A0b", PD, "D160", pop))
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    sp, net, ss, _info = b3._constructed("FOw")
    recs = json.loads(str(zz["m49_pieces"]))
    pc = g.piece_checks(json.loads(str(zz["rows"])), json.loads(str(zz["piece_rows"])), b3.G2R["drain_pieces"], b3.G2R["drain_mode"], recs)
    link = b3.m49_link(recs, np.asarray(zz["seg_capture"], float), ss, [s_.sid for s_ in net.segments], float(sp["cfg"].dx * sp["cfg"].dy))
    mlink = (_load(out, _key("link_A0b")) or {}).get("link") or dict(pass_=False, why=["no meter link record"])
    gates = dict(accepted=bool(Xa.get("accepted")), A5=bool(((Xa.get("A") or {}).get("A5") or {}).get("pass_")), piece_checks=pc["pass_"],
                 link=link["pass_"], meter_link=bool(mlink.get("pass_")), population=pop_ok)
    ok = bool(rd["pass_"] and all(gates.values()))
    return dict(pass_=ok, state=("pass" if ok else "fail"), reading=rd, gates=gates, activity=_activity(wd),
                schedule=b3.schedule_diff(np.asarray(zz["times"], float), b3.cid_schedule()))


def _state(X):
    return None if X is None or X.get("state") == "not read" else ("pass" if X.get("pass_") else "fail")


def stage_SA(out, log=print):
    """Stage A's reading, written once: A0, the screens, the reused references, the proceed table, the activity, P1, P3-P5, P6a, P7."""
    if _load(out, _key("SA")) is not None:
        raise SystemExit("SA exists (written once)")
    crashed = [a_ for a_ in ORDER_A if _crashed(_load(out, _key(a_)))]
    missing = [a_ for a_ in ORDER_A if _load(out, _key(a_)) is None]
    missing += [x for a_ in ("A0a", "A0b", "A4") if os.path.exists(os.path.join(out, a_, "coupled.npz"))
                for x in (f"M2_{a_}", f"link_{a_}") if _load(out, _key(x)) is None]
    if crashed or missing:
        raise SystemExit(f"SA refuses: crashed {crashed}, missing {missing}")
    mv = require_B(out, "SA")
    t0 = time.perf_counter()
    with b3.traced_inputs() as seen:
        A0a, A0b = a0a_reading(out), a0b_reading(out)
        screens, evs = {}, {}
        for a_ in ("A4", "A2", "A3", "A1"):
            screens[a_], evs[a_] = _screen_of(out, a_)
        refs = reused_refs()
        A0 = dict(pass_=bool(A0a.get("pass_") and A0b.get("pass_")))
        table = b3.sa_table(A0, screens, refs)
        act = {a_: _activity(os.path.join(out, a_)) for a_ in ORDER_A}
        sc = {a_: (None if screens[a_] is None else ("pass" if b3._screen_ok(screens[a_]) else "fail")) for a_ in screens}
        B = _load(out, _key("B")) or {}
        p7 = {a_: (None if act[a_] is None else (act[a_]["depth_positive"], act[a_]["committed"],
                                                 bool(screens.get(a_) and screens[a_]["S1"]["pass_"]))) for a_ in ("A1", "A2")}
        P = dict(P1=score("P1", dict(A0a=_state(A0a), A0b=_state(A0b))),
                 P2=score("P2", dict(N50=[(B.get("gates") or {}).get(f"N50_{a_}", {}).get("gate") for a_ in ("A2", "A3", "A1")])),
                 P3=score("P3", dict(A4=sc["A4"], A2=sc["A2"])), P4=score("P4", dict(A3=sc["A3"])), P5=score("P5", dict(A1=sc["A1"])),
                 P6a=score("P6a", dict(V8=(table.get("V8") or {}).get("outcome"))), P7=score("P7", p7))
        slim = {a_: (None if e_ is None else {kk: x for kk, x in e_.items() if kk != "c_sub"}) for a_, e_ in evs.items()}
    me = _exit(out, "SA")
    rec = dict(prereg=PREREG, table=table, A0a=A0a, A0b=A0b, screens=screens, evidence=slim, references=refs, activity=act, predictions=P,
               manifest_check=mv, manifest_end=me, inputs=dg.digests_strict(seen), wall_s=time.perf_counter() - t0)
    _save(out, _key("SA"), b3._skeys(rec))
    log(f"  SA: A0 {A0}; V8 {table['V8']['outcome']}; V4 {table['V4']['outcome']}; " + "; ".join(f"{kk} {x}" for kk, x in P.items()))


# ---- stage B (V8 only), E, S (§4, §5) ---------------------------------------------------------------------------------------------------------
def stage_B2(out, deviation=None, log=print):
    """After SA and only when V8 proceeds: the package's tests again, the manifest at entry and exit, the stage A records bound by digest."""
    import subprocess
    if _load(out, _key("B2")) is not None:
        raise SystemExit("B2 exists (written once)")
    SA = _load(out, _key("SA"))
    if SA is None or not ((SA.get("table") or {}).get("V8") or {}).get("proceeds"):
        raise SystemExit("B2 refuses: V8 does not proceed at SA")
    mv = require_B(out, "B2")
    pw = d.power_gate(deviation, log)
    p_ = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q"] + list(TESTS), cwd=os.path.join(REPO, "network"),
                        capture_output=True, text=True)
    dig = {a_: z.hash_files([p2 for p2 in (os.path.join(out, _key(a_) + ".json"), os.path.join(out, a_, "coupled.npz")) if os.path.exists(p2)])
           for a_ in ORDER_A}
    ok = bool(p_.returncode == 0 and mv.get("pass_"))
    _save(out, _key("B2"), dict(prereg=PREREG, pass_=ok, tests=dict(returncode=p_.returncode, tail=p_.stdout.splitlines()[-3:]), digests=dig,
                                sa_sha256=z._sha_file(os.path.join(out, _key("SA") + ".json")), power=pw, manifest_check=mv,
                                manifest_end=_exit(out, "B2"), provenance=provenance()))
    if not ok:
        raise SystemExit("B2 failed: no stage B run")


def stage_E(out, log=print):
    """V8's criteria at L1 and L2 (W4b-3's v8_criteria, its §12-4 order); A1 is V8 open at L1; V4 reads its SA outcome."""
    if _load(out, _key("E")) is not None:
        raise SystemExit("E exists (written once)")
    SA = _load(out, _key("SA"))
    if SA is None:
        raise SystemExit("E refuses: SA has not run")
    tab = SA.get("table") or {}
    v8 = bool((tab.get("V8") or {}).get("proceeds"))
    if v8 and any(_load(out, _key(r_)) is None for r_ in B_RUNS):
        raise SystemExit("E refuses: a stage B run is missing")
    mv = require_B(out, "E")
    with b3.traced_inputs() as seen:
        crit = {}
        if v8:
            runs8 = {}
            for (c_, lv), nm in [(("v8_open", "L1"), "A1")] + [((c_, lv), f"{c_}_{lv}") for c_, lv in B_CASES]:
                scr, _ev = _screen_of(out, nm)
                wd = os.path.join(out, nm)
                rd = b3.v8_run_read(wd, c_) if os.path.exists(os.path.join(wd, "coupled.npz")) else {}
                runs8[(c_, lv)] = dict(screen=scr, books=rd.get("books"), read=rd.get("read"))
            crit.update(b3.v8_criteria(runs8))
        else:
            crit.update({kk: dict(outcome=(tab.get("V8") or {}).get("outcome")) for kk in ("v8_ratio", "v8_s_eq", "v8_gain")})
        crit.update({kk: dict(outcome=(tab.get("V4") or {}).get("outcome")) for kk in ("v4_rc_gt_fo", "v4_clay", "v4_loam")})
    me = _exit(out, "E")
    _save(out, _key("E"), b3._skeys(dict(prereg=PREREG, criteria=crit, v8_proceeds=v8, bound=dict(SA=z._sha_file(os.path.join(out, _key("SA") + ".json"))),
                                         inputs=dg.digests_strict(seen), manifest_check=mv, manifest_end=me)))
    log("  E: " + "; ".join(f"{kk} {(x or {}).get('outcome')}" for kk, x in crit.items()))


def stage_S(out, log=print):
    """The predictions: P1-P7 (P6b from E's V8 criteria per level)."""
    if _load(out, _key("S")) is not None:
        raise SystemExit("S exists (written once)")
    E_, SA = _load(out, _key("E")), _load(out, _key("SA"))
    if E_ is None or SA is None:
        raise SystemExit("S refuses: E or SA has not run")
    if (E_.get("bound") or {}).get("SA") != z._sha_file(os.path.join(out, _key("SA") + ".json")):
        raise SystemExit("S refuses: SA differs from the digest E bound")
    mv = require_B(out, "S")
    P = dict(SA.get("predictions") or {})
    cr = E_.get("criteria") or {}
    lv_out = lambda name, lv: ((cr.get(name) or {}).get("by_level") or {}).get(lv, (cr.get(name) or {}).get("outcome"))   # noqa: E731
    P["P6b"] = score("P6b", dict(proceeds=E_.get("v8_proceeds"), out=[lv_out("v8_ratio", "L1"), lv_out("v8_ratio", "L2"), lv_out("v8_s_eq", "L1"),
                                                                      lv_out("v8_s_eq", "L2")]))
    me = _exit(out, "S")
    _save(out, _key("S"), dict(prereg=PREREG, predictions=P, criteria={kk: (x or {}).get("outcome") for kk, x in cr.items()}, table=SA.get("table"),
                               bound=dict(SA=z._sha_file(os.path.join(out, _key("SA") + ".json")), E=z._sha_file(os.path.join(out, _key("E") + ".json"))),
                               manifest_check=mv, manifest_end=me))
    log("  S: " + "; ".join(f"{kk} {x}" for kk, x in P.items()))


STAGES = dict(B=stage_B, nchild=stage_nchild, run=stage_run, child=stage_child, M=stage_M, SA=stage_SA, B2=stage_B2, E=stage_E, S=stage_S)


def main():
    ap = argparse.ArgumentParser(description="W4b-3b: refine on flag and the host-abort rung, then W4b-3's screen (prereg " + PREREG + ")")
    ap.add_argument("--stage", required=True, choices=sorted(STAGES))
    ap.add_argument("--run", default=None)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None)
    a_ = ap.parse_args()
    log = lambda m_: print(m_, flush=True)                          # noqa: E731
    if a_.stage in ("nchild", "run", "child", "M"):
        if not a_.run:
            raise SystemExit(f"--stage {a_.stage} needs --run")
        return STAGES[a_.stage](a_.out, a_.run, deviation=a_.battery_deviation, log=log)
    if a_.stage in ("B", "B2"):
        return STAGES[a_.stage](a_.out, deviation=a_.battery_deviation, log=log)
    return STAGES[a_.stage](a_.out, log=log)


if __name__ == "__main__":
    main()
