"""W4b-2p: the pathway of the coupling-led change, inside the chunks, from the W4b-2u archive (prereg
docs/plans/2026-11-13-W4b-2p-pathway-prereg.md, amended §13 on Codex's prereg review). Archive only: no ParFlow run.

The stages (prereg §1, §13-15):
- B: the cold discovery (a fresh interpreter with the read hook installed before any project import runs every reader path and lists
  the files it opens), the source closure hashed before and after the three test files, the tests;
- G: the binding (every discovered archive file against its historical hash; the frozen hashes F12; no symbolic link in any path);
- Z: the gates per arm and pair (Z0-Z6 inherited; Z7 M46, the network inside each chunk; Z8 the meters; Z9 the class identities; Z10 the
  halves; Z11 the applicability);
- L: the readings (the boundary, half and dense books, fates, carry shares and labels; the windows; the OBS and dense mappings; the
  host's path inside the chunks; R, the reproduction of W4b-2l);
- S: the decision ("the accounting support for a timing hypothesis", §13-5), the predictions, the carried fields, the output inventory
  and the cross-record digests.

Every stage after B installs the read hook at its start, refuses an archive file outside B's inventory, verifies the frozen hashes, B's
closure and the git HEAD, and binds the predecessor records it reads. No stage rewrites a written record.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2p.py --stage B|G|Z|L|S
"""
import os
import sys

# ---- the read hook (prereg §13-7): installed before any project import; it records only while a stage or the discovery is recording ---
_AUDIT = dict(on=(os.environ.get("W4B2P_DISCOVER") == "1" or "--stage" in sys.argv), seen=set())   # a stage or the discovery: from the start


def _audit(ev, args):
    if ev != "open" or not _AUDIT["on"] or not args:
        return
    p_ = args[0]
    if isinstance(p_, (str, bytes, os.PathLike)):
        try:
            _AUDIT["seen"].add(os.path.abspath(os.fsdecode(p_)))
        except Exception:                                          # noqa: BLE001 -- an unprintable path is not an input
            pass


sys.addaudithook(_audit)

import argparse                                                    # noqa: E402
import copy                                                        # noqa: E402
import glob                                                        # noqa: E402
import hashlib                                                     # noqa: E402
import json                                                        # noqa: E402
import re                                                          # noqa: E402
import subprocess                                                  # noqa: E402
import time                                                        # noqa: E402
import traceback                                                   # noqa: E402
from collections import Counter                                    # noqa: E402

import numpy as np                                                 # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))

import w4b2l as l2                                                 # noqa: E402  (its books, terms, labels and gates: reproduced by Codex)
import w4b2u as u                                                  # noqa: E402
import w4b1dd_diag as dd                                           # noqa: E402

PREREG = "docs/plans/2026-11-13-W4b-2p-pathway-prereg.md"
DOCS = (PREREG, l2.PREREG, "validation/sanity/W4b-2l_localization__2026-11-13.md")
ROOT = os.path.expanduser("~/parflow-runs")                         # the archive root (§13-7); the tests set a toy root
ARMS = l2.ARMS
M_ARM = l2.M_ARM
COMPARISONS = dict(l2.COMPARISONS)
LABELLED = l2.LABELLED
N_ROWS, N_PARENT, N_CANON = 19, 80, 40                              # rows; parents; the canonical samples per parent (W4b-2u)
B_F, B_R = l2.B_F, l2.B_R                                          # m³: 2/9 L and 0.1/9 L
TOL_CHUNK, TOL_CUM, TOL_REC, TOL_T = 1e-12, 1e-10, 2e-10, 1e-12
TIME_TOL_D = u.TIME_TOL_D                                          # 1e-6 d, matched samples of two arms (§13-14)
TOL_DENSE_V, TOL_DEPTH_MM, TOL_INFLOW = 1e-15, 1e-9, 1e-15
LITRE = 1000.0
STAGE_JSON = dict(B="W4b2p_B", G="W4b2p_G", Z="W4b2p_Z", L="W4b2p_L", S="W4b2p_summary")
ARRAYS = "W4b2p_L_arrays.npz"                                      # L's per-sample arrays (a declared generated record, bound in L and S)
GENERATED = re.compile(r"^W4b2p_[A-Za-z0-9_:\-]+\.(json|xml|npz|log)$")
TESTS = ("tests/test_w4b2p.py", "tests/test_w4b2l.py", "tests/test_w4b2u.py")
TEST_HELPERS = ("network/tests/test_w4b_extensions.py", "network/tests/test_w4b2i.py")
OS_EXEMPT = ("/usr/share/zoneinfo/", "/System/", "/Library/", "/dev/")
# F12 and §13-7: the frozen hashes (relative to ROOT, and to the repository for the untracked review documents)
FROZEN_ARCHIVE = {
    "w4b2u/W4b2u_review.json": "19ebf8ae3be4ca4bc1d327c4923ea68d3547f7876c08b8af4320f8a24c7c41cf",
    "w4b2u/W4b2u_E.json": "2e6edcef8148287229c705a2a89f4295f5cd0a618afc4d05e6bbf140644abb18",
    "w4b2u/W4b2u_B5.json": "99850e22861cdecc8b3da6cc9d100809a6f0a0c6f133d5b6034ea685477849e9",
    "w4b2l/W4b2l_L.json": "e3882285d3a7a661dd4c7589086baf80d2156bbbe747fd8b1e953ba4d4aba8c1",
    "w4b2l/W4b2l_summary.json": "f45429fca35de691814228f7e0c766844e72919b04c34a68f6052caed4977f74",
    "w4b2l/W4b2l_Z2.json": "b6760ce899d96ac0f73e365b171ff2a4091d934a8d703e85fe797633a40bdb2a",
    "w4b2l/W4b2l_B2.json": "e1aca5808daf0d7e377c4a2a1575dd0673784def3ac0b9e3914b1bb690187c18",
    "w4b2l/W4b2l_G2.json": "266e488f18ffb08d847941cd2cb9145566f3bc26e7208992ed7d45c1212ca545",
    "w4b2l/W4b2l_B.json": "e63dcdd27f581d74c3fd4617ec97d12483c001801425ff02fa6886966df066a9",
    "w4b2l/W4b2l_G.json": "40f4f944868dc7b8daa03f0439069fd556c777845422d66282ad123129bec7df",
    "w4b2l/W4b2l_Z.json": "7255ace0e9fbcae44918ac8bd222c62ddaa086ea30bb09faa87c59c33d7915af",
    "w4b2l/W4b2l_L_attempt1_refused.log": "25e59c4dc893c62a6b3393958474b4fb59bbe13cd71ac8fac40033e67a1e0847",
}
FROZEN_REPO = {
    "validation/sanity/W4b-2l_critical_review__2026-11-13.md": "c2f6a9def41920ee686fb2e0b1e005d3f132680eca6a76de14180627dafbad39",
    "validation/sanity/W4b-2l_prereg_critical_review__2026-11-13.md": "8eb7dab5162186b2129a0a5f60e1f43b1a115d12e0eb2a90faf8c5228d5e9d08",
    "validation/sanity/W4b-2p_prereg_critical_review__2026-11-13.md": "bc84796f6a8431d7b1c63041811ef4c2a81c04c86ffddbc2e219cef2202be481",
}
CLASS_KEYS = ("rain", "sx_in", "sx_out", "sy_in", "sy_out", "sbnd_out", "infil", "dPond_R", "src_R", "dS_R", "dSs_R", "ii_in", "ii_out",
              "iii_in", "iii_out", "iv_in", "iv_out")
PIECE_ADD = l2.ADD_FIELDS + ("dS_sump_soil", "over_total")
CONFIG = None                                                      # the tests set a toy configuration; None: the W4b-2u run's
OBS_FN = None                                                      # the tests set a fixture; None: W4b-2u's own comparison reader
POWER_FN = None                                                    # the tests set a fixture; None: pmset and the caffeinate assertion
_REAL = None


class Refuse(SystemExit):
    """A precondition does not hold: the stage writes no record (an attempt record only)."""


class Fail(SystemExit):
    """The stage ran and its gate failed: its record is written, then it stops."""


def src_u():
    return os.path.join(ROOT, "w4b2u")


def src_l():
    return os.path.join(ROOT, "w4b2l")


ATTEMPT = 3                                                        # §12-3, §12-4: attempt 3 (attempts 1 and 2 stay as historical records)


def out_dir():
    return os.path.join(ROOT, "w4b2p", f"attempt{ATTEMPT}")


# ==== the configuration ===================================================================================================================
def real_config():
    """The W4b-2u run's geometry and readers, loaded inside the read hook by whichever stage asks (§13-7): the RC chain's flow laws
    (`w4b_ladder.chain`, kind rc_fo), one sump cell per segment, K_fo's parent lengths, the host storage with specific storage, R's soil
    storage per row (W4b-2a's `rep_rows`), the contact's layer-47 share (W4b-2a's `wet_share_L47`), the selected meters (W4b-2u §8-7) and
    the applicability (§13-8)."""
    global _REAL
    if _REAL is None:
        import inspect
        import w4b2 as w2
        import w4b2a as a_
        import w4b2c as c2
        import w4b2r as r2
        import w4b_ladder as w
        from pids_network.sidecar import parflow_host as ph
        base = l2.real_config()
        _psi, cfg, S_eff, kw = w2.v4_kw("loam", "dry", c2._win("fo")["kind"], "L1")
        net, *_rest = w.chain(cfg, "rc_fo", S_eff, profile=kw.get("profile", "discrete"))
        info = _rest[-2]
        geom = a_.rep_geom_of(dict(shape=(cfg.nz, cfg.ny, cfg.nx), dx=cfg.dx, dy=cfg.dy, thick=cfg.thick_k(), por=ph.vg_of(cfg).theta_s,
                                   ss=ph.SS, col=r2.REP_COL, sealed=cfg.sealed_mask()))

        def tau_fn(st0, st, V, pending):
            rr = a_.rep_rows(st, st0, geom, V, pending)
            return np.asarray(rr["top"], float) + np.asarray(rr["sealed"], float)
        src_run, src_cf = inspect.getsource(w.run_coupled), inspect.getsource(w.coupler_for)
        cf_call = src_cf[src_cf.index("Coupler("):]
        meters = {arm: os.path.basename(u._meter_npz(src_u(), arm)) for arm in ARMS}
        _REAL = dict(base, net=net, net_n_f=float(info["n_f_eff"]), share_fn=np.vectorize(a_.wet_share_L47), tau_fn=tau_fn,
                     ic_satur_fn=lambda press: ph.saturation_of_pressure(cfg, np.asarray(press, float)), meters=meters,
                     pieces_meter="M2_Rh_pieces_meter.npz", meter_records=True,
                     applicability=dict(drain_q_hat_weight=(0.0 if ("coupler_for(" in src_run and "drain_q_hat_weight=0.0" in cf_call) else None),
                                        supply=bool(re.search(r"\bsupply\s*=", cf_call)), on_limit=None, hold_rate=None,
                                        source="w4b_ladder.run_coupled -> coupler_for -> Coupler(...)"))
    return _REAL


def config():
    return CONFIG if CONFIG is not None else real_config()


# ==== conduct: the power and the assertion, records, hashes, the read registry ==========================================================
def power_real():
    why = []
    try:
        out = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True, timeout=20).stdout
        m = re.search(r"Now drawing from '([^']+)'", out)
        source = m.group(1) if m else None
        if source is None:
            why.append("pmset -g batt: no power source line")
    except Exception as err:                                       # noqa: BLE001 -- recorded: unknown power refuses
        out, source = "", None
        why.append(f"pmset -g batt: {err!r}")
    try:
        caf = u._caffeinated()
        asserted = bool(caf.get("asserted"))
    except Exception as err:                                       # noqa: BLE001 -- recorded: no assertion refuses
        caf, asserted = dict(error=repr(err)), False
    return dict(source=source, asserted=asserted, why=why, pmset=out.strip().splitlines()[:3], caffeinate=caf)


def power():
    return (POWER_FN or power_real)()


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _sha(p_):
    hh = hashlib.sha256()
    with open(p_, "rb") as f_:
        for blk in iter(lambda: f_.read(1 << 20), b""):
            hh.update(blk)
    return hh.hexdigest()


def _git(*a):
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True).stdout.strip()


def _jd(o):
    return l2._jd(o)


def _path(out, key):
    return os.path.join(out, f"{STAGE_JSON.get(key, key)}.json")


def _save(out, key, rec):
    os.makedirs(out, exist_ok=True)
    p_ = _path(out, key)
    if os.path.exists(p_):
        raise Refuse(f"{p_} exists (a written record is never rewritten)")
    with open(p_, "w") as f_:
        json.dump(rec, f_, default=_jd)
    return p_


def _load(out, key):
    p_ = _path(out, key)
    if not os.path.exists(p_):
        return None
    with open(p_) as f_:
        return json.load(f_)


def _refuse_existing(out, key):
    if os.path.exists(_path(out, key)):
        raise Refuse(f"{_path(out, key)} exists (a written record is never rewritten)")


class recording:
    """The read registry while a stage or the discovery runs: every path opened through Python's `open` audit event (builtins.open,
    io.open, os.open, numpy.load, the pfb reader)."""

    def __enter__(self):
        self.was_on = _AUDIT["on"]
        if not self.was_on:
            _AUDIT["seen"] = set()
            _AUDIT["on"] = True
        self.seen = _AUDIT["seen"]
        return self

    def __exit__(self, *exc):
        if not self.was_on:
            _AUDIT["on"] = False
        return False


class paused:
    """The binding's own hashing (G's directory digests and the supplement's producer inventory): files hashed, not read as inputs
    (prereg §12-1). Recording stops for the hashing only."""

    def __enter__(self):
        self.was_on = _AUDIT["on"]
        _AUDIT["on"] = False
        return self

    def __exit__(self, *exc):
        _AUDIT["on"] = self.was_on
        return False


def _env_prefixes():
    import site
    ps = {sys.prefix, sys.base_prefix, sys.exec_prefix, os.path.join(REPO, ".venv")}
    try:
        ps |= set(site.getsitepackages())
    except Exception:                                              # noqa: BLE001
        pass
    return tuple(sorted(os.path.abspath(p_) + os.sep for p_ in ps if p_))


def classify_opened(seen, root, closure):
    """§13-7: the files a process opened, in classes: under the archive root; the Python environment; named operating-system files; the
    repository's files in the closure, and the bytecode caches of the closure's sources (a clarification, §12-1); the repository's other
    files and every other file fail."""
    root_ = os.path.abspath(root) + os.sep
    env = _env_prefixes()
    clos = {os.path.abspath(c_) for c_ in closure}
    repo_ = os.path.abspath(REPO) + os.sep
    out = dict(archive=[], env=[], os=[], repo=[], bytecode=[], repo_not_in_closure=[], other=[])
    for p_ in sorted({os.path.abspath(x) for x in seen}):
        if p_.startswith(root_):
            out["archive"].append(p_)
        elif p_.startswith(env):
            out["env"].append(p_)
        elif p_.startswith(OS_EXEMPT):
            out["os"].append(p_)
        elif p_.startswith(repo_):
            if p_ in clos:
                out["repo"].append(p_)
            elif os.path.basename(os.path.dirname(p_)) == "__pycache__" and p_.endswith(".pyc") and \
                    os.path.join(os.path.dirname(os.path.dirname(p_)), os.path.basename(p_).split(".")[0] + ".py") in clos:
                out["bytecode"].append(p_)
            else:
                out["repo_not_in_closure"].append(p_)
        else:
            out["other"].append(p_)
    out["pass_"] = not (out["other"] or out["repo_not_in_closure"])
    return out


def closure_guard(files, fn):
    """§1, §13-14: the closure's hashes before and after `fn` (B's test run); equal at both ends only (not proof of no transient edit)."""
    before = {f_: (_sha(f_) if os.path.isfile(f_) else None) for f_ in files}
    res = fn()
    after = {f_: (_sha(f_) if os.path.isfile(f_) else None) for f_ in files}
    changed = sorted(f_ for f_ in files if before[f_] != after[f_])
    return dict(pass_=not changed, changed=changed, before=before, result=res)


def _symlink_in_path(p_):
    """§13-7: a symbolic link anywhere in the path (the leaf or an ancestor below the filesystem root)."""
    cur = os.path.abspath(p_)
    while True:
        if os.path.islink(cur):
            return cur
        nxt = os.path.dirname(cur)
        if nxt == cur:
            return None
        cur = nxt


# ==== the populations (§5, §13-5, §13-9) ===================================================================================================
def populations():
    S = l2.S_SET
    CS = [p_ for p_ in range(N_PARENT) if (p_ in S or p_ == 0) and (p_ + 1) in S]
    windows = dict(W_32=[32], W_A=[62, 63, 64], W_B=[68, 69, 70], W_C=[73, 74, 75])
    used = set(CS) | {c_ for v_ in windows.values() for c_ in v_}
    edges = [p_ for p_ in range(73) if p_ not in used]
    phases = dict(FW=dict(boundaries=list(range(14, 32)), carriers=["Ex"]),
                  filling=dict(boundaries=list(range(34, 50)), carriers=["V", "Ex"]),
                  outlet=dict(boundaries=[b_ for b_ in S if b_ >= 50], carriers=["Out"]))
    for ph_ in phases.values():
        ph_["chunks"] = [p_ for p_ in CS if (p_ + 1) in ph_["boundaries"]]
    units = [int(round(d_ / 1e-6)) for d_ in config()["durs"]] if (CONFIG is not None or _REAL is not None) else None
    odd = [p_ for p_ in range(N_PARENT) if units and units[p_] % 2] if units else [74, 75, 76, 77, 78, 79]
    return dict(S=list(S), CS=CS, windows=windows, edges=edges, dry=[76, 77, 78, 79], phases=phases, interior=list(range(1, N_CANON)),
                odd_halves=odd, pre=list(range(1, 14)), pre_chunks=list(range(13)))


# ==== the pure rules (§4.2-§4.5, §13-4, §13-5, §13-9) ======================================================================================
def fate_state(dQ, D, floor):
    """§4.2 with §13-9: below the floor; undefined (the supply below the floor); fed; opposed."""
    if abs(dQ) < floor:
        return "below the floor"
    if abs(D) < floor:
        return "undefined (supply below the floor)"
    return "fed" if dQ * D > 0 else "opposed"


def carry_state(dQ, D, floor):
    """§13-5: with |D| >= the floor, Q carries the supply when dQ D > 0 and dQ / D >= 1/3."""
    if abs(D) < floor:
        return "undefined (supply below the floor)"
    if dQ * D > 0 and 3.0 * (dQ / D) >= 1.0:
        return "carries"
    if dQ * D < 0 and abs(dQ) >= floor:
        return "opposed"
    if abs(dQ) < floor:
        return "below the floor"
    return "fed (share below 1/3)"


def chunk_state(states):
    """§13-9: the 39 parent-interior samples are the full denominator."""
    if len(states) != N_CANON - 1:
        raise ValueError(f"a chunk's state needs its {N_CANON - 1} interior samples, not {len(states)}")
    c_ = Counter("undefined" if s_.startswith("undefined") else s_ for s_ in states)
    for st in ("carries", "opposed", "below the floor", "undefined"):
        if 3 * c_[st] >= 2 * len(states):
            return st
    return "mixed"


def share_clause(units, need="carries"):
    """A share clause on a full population (§13-5): at least 2/3 of the units, and at least 10 units."""
    n, k = len(units), sum(1 for x in units if x == need)
    if n < l2.MIN_READ:
        return dict(state="unread (too few)", pass_=None, n=n, k=k)
    ok = 3 * k >= 2 * n
    return dict(state=("pass" if ok else "fail"), pass_=bool(ok), n=n, k=k)


def _counts(c_):
    """A count map: label -> count (each label is listed in UNITS with the unit 'count')."""
    return {str(k_): int(v_) for k_, v_ in sorted(c_.items(), key=lambda x: str(x[0]))}


def _dominant(parts, ref):
    return l2._dom(parts, ref)


def regime_label(dcap, dunc, floor):
    """§13-9: the difference of Ex carried by capped or by uncapped substeps."""
    dEx = dcap + dunc
    if abs(dEx) < floor:
        return "below the floor"
    nm = _dominant(dict(capped=dcap, uncapped=dunc), dEx)
    return f"{nm}-carried" if nm else "mixed"


FILL_KEYS = ("arrival", "routing", "exchange", "outlet", "cell")


def fill_label(parts, dP, floor):
    """§4.4: dP = c + l + e + o + d(tau); no timing term."""
    if set(parts) != set(FILL_KEYS):
        raise KeyError(f"the fill-water parts are {FILL_KEYS}, not {sorted(parts)}")
    if abs(dP) < floor:
        return "below the floor"
    nm = _dominant(parts, dP)
    return {"cell": "cell-storage-carried"}.get(nm, f"{nm}-carried") if nm else "mixed"


def inchunk_label(parts, dV, floor, row=False):
    """§4.5 with §13-9: totals (supply, exchange, outlet); rows (delivery, routing, exchange, and outlet on row 18)."""
    allowed = ({"delivery", "routing", "exchange"}, {"delivery", "routing", "exchange", "outlet"}) if row else ({"supply", "exchange", "outlet"},)
    if set(parts) not in allowed:
        raise KeyError(f"the in-chunk parts {sorted(parts)} are not {[sorted(a_) for a_ in allowed]}")
    if abs(dV) < floor:
        return "below the floor"
    nm = _dominant(parts, dV)
    return {"delivery": "supply-carried"}.get(nm, f"{nm}-carried") if nm else "mixed"


def item_label(components, d, floor):
    """§13-4: a directional class item on its own components."""
    if abs(d) < floor:
        return "below the floor"
    nm = _dominant(components, d)
    return f"{nm}-carried" if nm else "mixed"


def decide(cl):
    """§13-5: the precedence -- not run; not current (binding); incomplete (E1); not supported under this rule (a clause evaluated and
    failing); not read (a clause that cannot be evaluated); supported. Every failing and unread clause is reported."""
    failing = [kk for kk in (f"E{i}" for i in range(2, 9)) if cl[kk]["state"] == "fail"]
    unread = [kk for kk in (f"E{i}" for i in range(2, 9)) if cl[kk]["state"] not in ("pass", "fail")]
    base = dict(failing=failing, unread=unread, missing=list(cl["E1"].get("missing") or []))
    if cl["B"]["state"] != "pass":
        return dict(base, row="not run")
    if cl["G"]["state"] != "pass":
        return dict(base, row="not current (binding)")
    if cl["E1"]["state"] != "pass":
        return dict(base, row="incomplete")
    if failing:
        return dict(base, row="not supported under this rule")
    if unread:
        return dict(base, row="not read")
    return dict(base, row="supported")


# ==== loading (the inherited books and this package's extras) ==============================================================================
def _parent_times(cfg):
    return np.concatenate([[0.0], np.cumsum(cfg["durs"])])


def _load_E(src):
    p_ = os.path.join(src, "W4b2u_E.json")
    with open(p_) as f_:
        E = json.load(f_)
    return {arm: list((E.get("runs") or {}).get(arm, {}).get("items") or []) for arm in ARMS}


def _endpoint_index(e_, pt):
    i_ = int(np.argmin(np.abs(pt - float(e_))))
    return i_ if abs(pt[i_] - float(e_)) <= 1e-9 else None


def _state_of(ck, cfg):
    hs = (ck or {}).get("host") or {}
    if hs.get("press") is None:
        return None
    press = np.asarray(hs["press"], float)
    satur = hs.get("satur")
    satur = cfg["ic_satur_fn"](press) if satur is None else np.asarray(satur, float)
    return dict(press=press, satur=satur, pond=np.asarray(hs.get("pond"), float))


def load_extras(A, cfg, src, E=None):
    """This package's inputs of one arm beyond W4b-2l's books: the retained records and the feedback (Z7, Z11), the selected meter
    (Z8, §2.4), R_h's pieces meter and piece-0 outputs (Z10), E's class items and the host states at the OBS endpoints (Z9)."""
    from parflow.tools.io import read_pfb
    arm = A["arm"]
    x = dict(problems=[], ret={}, feedback=None, meter=None, pieces=None, piece0={}, E_items=[], states={})
    try:
        with open(os.path.join(A["dir"], "iterates.json")) as f_:
            R = json.load(f_)
        x["feedback"] = R.get("feedback")
        x["ret"] = {int(r_["k"]): r_ for r_ in R.get("records") or [] if r_.get("retained")}
    except Exception as err:                                       # noqa: BLE001 -- recorded: Z7 and Z11 fail
        x["problems"].append(f"iterates: {err!r}")
    try:
        z = np.load(os.path.join(src, cfg["meters"][arm]))
        x["meter"] = {kk: np.asarray(z[kk]) for kk in z.files}
    except Exception as err:                                       # noqa: BLE001 -- recorded: Z8 fails
        x["problems"].append(f"meter: {err!r}")
    if arm == "Rh":
        try:
            z = np.load(os.path.join(src, cfg["pieces_meter"]))
            x["pieces"] = {kk: np.asarray(z[kk]) for kk in z.files}
        except Exception as err:                                   # noqa: BLE001 -- recorded: Z8 and Z10 fail
            x["problems"].append(f"pieces meter: {err!r}")
        for pr in A.get("pieces") or []:
            if int(pr["piece"]) != 0:
                continue
            rec = dict(name=pr["name"])
            for q in ("press", "satur"):
                try:
                    rec[q] = np.asarray(read_pfb(os.path.join(A["dir"], f"{pr['name']}.out.{q}.00001.pfb")), float)
                except Exception as err:                           # noqa: BLE001 -- recorded: that half is unread
                    rec[f"{q}_error"] = repr(err)
            x["piece0"][int(pr["chunk"])] = rec
    if E is None:
        try:
            E = _load_E(src)
        except Exception as err:                                   # noqa: BLE001 -- recorded: Z9 fails
            x["problems"].append(f"E: {err!r}")
            E = {}
    x["E_items"] = [it for it in E.get(arm) or [] if arm in (it.get("values") or {})]
    pt = _parent_times(cfg)
    js = {0} | {_endpoint_index(it["e"], pt) * A["m"] for it in x["E_items"] if _endpoint_index(it["e"], pt) is not None}
    for j_ in sorted(js):
        x["states"][j_] = _state_of(l2._ck(A["dir"], j_), cfg)
    return x


def load(src, cfg):
    E = _load_E(src)
    arms = {}
    for arm in ARMS:
        A = l2.load_arm(os.path.join(src, arm), arm, cfg)
        A["extras"] = load_extras(A, cfg, src, E) if A.get("ok") else dict(problems=list(A["problems"]), ret={}, meter=None, E_items=[],
                                                                            states={}, piece0={}, pieces=None, feedback=None)
        arms[arm] = A
    return arms


# ==== M46: the network inside each chunk (§2.2, §13-1, §13-2) ===============================================================================
def _schedule(t0, dt, N):
    """The solver's substep times (`solver.run`: steps of dt / N from 0, the last one truncated), absolute."""
    tr, out = 0.0, [t0]
    while tr < dt - 1e-15:
        tr += min(dt / N, dt - tr)
        out.append(t0 + tr)
    return np.array(out)


def _routing(net, V):
    """The flow laws at a state (the solver's backward Euler step uses the end head): per-row net routing, the links, the outlet."""
    h = net.h_of_V_ext(np.asarray(V, float))
    lq = np.asarray(net.link_flows(h)[0], float)
    qo = np.asarray(net.outlet_flows(h)[0], float)
    R = np.zeros(N_ROWS)
    links = getattr(net, "links", None)
    if links is not None:
        for kk, ln in enumerate(links):
            if ln.i < N_ROWS:
                R[ln.i] -= lq[kk]
            if ln.j < N_ROWS:
                R[ln.j] += lq[kk]
    else:                                                          # a chain r -> r + 1
        R[:-1] -= lq[:N_ROWS - 1]
        R[1:] += lq[:N_ROWS - 1]
    for kk, (i_, _o) in enumerate(net.outlets):
        if i_ < N_ROWS:
            R[i_] -= qo[kk]
    return R, lq[:N_ROWS - 1], float(qo.sum())


def m46_arm(A, extras, cfg):
    """The books of one arm at every M43 sample: cumulative from t = 0 (m³). Per fine chunk k: t, V, Del, Cap, Pend (the uniform
    delivery and drain, §2.3), Ex with its capped and uncapped parts, the flow-law routing L and the outlet Out; the numerical residual
    of the identity eps; the cap per substep. Z7 per chunk."""
    arm, n, m, t = A["arm"], A["n"], A["m"], A["t"]
    N = int(cfg["nsub"][arm]) // m
    Z = A["Z"]
    net = cfg["net"]
    why, chunks = [], []
    w = dict(exchange=0.0, links=0.0, outlet=0.0, times=0.0, flowlaw=0.0, eps=0.0, ends=0.0, inflow=0.0, prop=0.0)
    n_cap_rc, n_cap_rs = 0, 0
    try:
        mt, mV, off = np.asarray(Z["m43_t"], float), np.asarray(Z["m43_V"], float), np.asarray(Z["m43_off"], np.int64)
    except KeyError as err:
        return dict(chunks=[], ids={}, z7=dict(pass_=False, why=[f"M43 missing: {err!r}"], **{f"{k_}_m3": None for k_ in w}))
    if off.size != n + 1 or off[0] != 0 or off[-1] != mt.size or mV.shape != (mt.size, N_ROWS):
        why.append(f"samples: offsets {off.size} for {n} chunks, V {mV.shape}")
    ret = extras.get("ret") or {}
    out_row = int(net.outlets[0][0])
    sw = (np.asarray(Z["seg_wet"], float) + np.asarray(Z["seg_dry"], float))
    cumEx, cumCap, cumUnc, cumL, cumOut = np.zeros(N_ROWS), np.zeros(N_ROWS), np.zeros(N_ROWS), np.zeros(N_ROWS), 0.0
    for k_ in range(n):
        if why and why[0].startswith("samples: offsets"):
            break
        s0, e0 = int(off[k_]), int(off[k_ + 1])
        ts, Vs = mt[s0:e0], mV[s0:e0]
        dt = float(t[k_ + 1] - t[k_])
        r_ = ret.get(k_)
        bad = []
        if e0 - s0 != N + 1:
            bad.append(f"chunk {k_}: {e0 - s0} samples, expected {N + 1}")
        elif not (np.all(np.isfinite(ts)) and np.all(np.isfinite(Vs))):
            bad.append(f"chunk {k_}: a sample is not finite")
        elif np.any(np.diff(ts) <= 0):
            bad.append(f"chunk {k_}: the samples are not in time order")
        if r_ is None:
            bad.append(f"chunk {k_}: no retained record")
        if bad:
            why += bad
            chunks.append(None)
            continue
        exp = _schedule(float(t[k_]), dt, N)
        if exp.size != ts.size:
            why.append(f"chunk {k_}: the schedule has {exp.size} samples, M43 {ts.size}")
            chunks.append(None)
            continue
        w["times"] = max(w["times"], float(np.abs(exp - ts).max()))
        if np.abs(exp - ts).max() > TOL_T:
            why.append(f"chunk {k_}: an interior sample is off the substep schedule by {np.abs(exp - ts).max():.3g} d")
        if abs(float(r_.get("t", np.nan)) - t[k_]) > TOL_T or abs(float(r_.get("dt", np.nan)) - dt) > TOL_T:
            why.append(f"chunk {k_}: the retained record's t or dt differs from the coupled chunk's")
        w["ends"] = max(w["ends"], float(np.abs(Vs[0] - A["V"][k_]).max()), float(np.abs(Vs[-1] - A["V"][k_ + 1]).max()))
        I = np.asarray(r_.get("inflow"), float)[:N_ROWS]
        Ep = np.asarray(r_.get("E_proposal"), float)[:N_ROWS]
        acc = np.asarray(r_.get("accepted"), float)[:N_ROWS]
        if I.shape != (N_ROWS,) or Ep.shape != (N_ROWS,) or not (np.all(np.isfinite(I)) and np.all(np.isfinite(Ep))):
            why.append(f"chunk {k_}: the retained inflow or E_proposal is missing or not finite")
            chunks.append(None)
            continue
        w["inflow"] = max(w["inflow"], float(np.abs(I * dt - A["Pend"][k_]).max()))
        clip = np.asarray(((r_.get("wl") or {}).get("books") or {}).get("clip") or np.zeros(N_ROWS), float)
        ns = ts.size - 1
        capped = np.zeros((ns, N_ROWS), bool)
        rows = dict(Ex=np.zeros((ns + 1, N_ROWS)), Ex_cap=np.zeros((ns + 1, N_ROWS)), Ex_unc=np.zeros((ns + 1, N_ROWS)), L=np.zeros((ns + 1, N_ROWS)),
                    eps=np.zeros((ns + 1, N_ROWS)), Out=np.zeros(ns + 1), link=np.zeros((ns + 1, N_ROWS - 1)))
        rows["Ex"][0], rows["Ex_cap"][0], rows["Ex_unc"][0], rows["L"][0], rows["Out"][0] = cumEx, cumCap, cumUnc, cumL, cumOut
        lk_sum = np.zeros(N_ROWS - 1)
        ot_sum = 0.0
        for s_ in range(ns):
            sd = ts[s_ + 1] - ts[s_]
            avail = np.maximum(Vs[s_] / sd + I, 0.0)
            cb = Ep > avail
            e_ = np.minimum(Ep, avail) * sd
            capped[s_] = cb
            Ra, lk, ot = _routing(net, Vs[s_ + 1])
            dR = Vs[s_ + 1] - Vs[s_] - I * sd + e_
            rows["Ex"][s_ + 1] = rows["Ex"][s_] + e_
            rows["Ex_cap"][s_ + 1] = rows["Ex_cap"][s_] + np.where(cb, e_, 0.0)
            rows["Ex_unc"][s_ + 1] = rows["Ex_unc"][s_] + np.where(cb, 0.0, e_)
            Lr = Ra.copy()                                             # the links alone (W4b-2l's L): the outlet is booked apart
            Lr[out_row] += ot
            rows["L"][s_ + 1] = rows["L"][s_] + Lr * sd
            rows["Out"][s_ + 1] = rows["Out"][s_] + ot * sd
            rows["eps"][s_ + 1] = rows["eps"][s_] + dR - Ra * sd
            lk_sum += lk * sd
            ot_sum += ot * sd
        ex_chunk = rows["Ex"][-1] - rows["Ex"][0]
        w["exchange"] = max(w["exchange"], float(np.abs(ex_chunk - acc * dt).max()), float(np.abs(ex_chunk - sw[k_ + 1] * dt).max()))
        w["flowlaw"] = max(w["flowlaw"], float(np.abs(lk_sum - np.asarray(Z["link_vol"], float)[k_ + 1]).max()),
                           abs(ot_sum - float(np.asarray(Z["outlet_vol"], float)[k_ + 1])))
        w["eps"] = max(w["eps"], float(np.abs(rows["eps"] - rows["eps"][0]).max()))
        idl = np.cumsum((Vs[1:] - Vs[:-1] - I * np.diff(ts)[:, None] + np.diff(rows["Ex"], axis=0)), axis=0)[-1]   # the identity routing
        w["links"] = max(w["links"], float(np.abs(-np.cumsum(idl)[:-1] - np.asarray(Z["link_vol"], float)[k_ + 1]).max()))
        w["outlet"] = max(w["outlet"], abs(float(-idl.sum()) - float(np.asarray(Z["outlet_vol"], float)[k_ + 1])))
        never = ~capped.any(axis=0)
        if never.any():
            w["prop"] = max(w["prop"], float(np.abs(Ep[never] - acc[never]).max()))
        if np.any(Ep[~never] < acc[~never] - 1e-12):
            why.append(f"chunk {k_}: a capped row's proposal is below its accepted rate")
        if np.any(clip != 0.0):
            why.append(f"chunk {k_}: a nonzero clip (the flow-law routing is unread)")
        n_cap_rc += int(capped.any(axis=0).sum())
        n_cap_rs += int(capped.sum())
        f_ = (ts - t[k_]) / dt
        P0, P1 = A["Pend"][k_], A["Pend"][k_ + 1]
        rows.update(t=ts, V=Vs, f=f_, Del=A["Del"][k_][None, :] + f_[:, None] * P0[None, :], Cap=A["Cap"][k_][None, :] + f_[:, None] * P1[None, :],
                    Pend=(1 - f_)[:, None] * P0[None, :] + f_[:, None] * P1[None, :], capped=capped)
        cumEx, cumCap, cumUnc, cumL, cumOut = rows["Ex"][-1], rows["Ex_cap"][-1], rows["Ex_unc"][-1], rows["L"][-1], rows["Out"][-1]
        chunks.append(rows)
    for nm, tol in (("exchange", TOL_CHUNK), ("links", TOL_CHUNK), ("outlet", TOL_CHUNK), ("flowlaw", TOL_CHUNK), ("eps", TOL_CHUNK),
                    ("ends", 1e-15), ("inflow", TOL_CHUNK), ("prop", TOL_CHUNK)):
        if not w[nm] <= tol:
            why.append(f"{nm}: largest error {w[nm]:.3g} above {tol:g}")
    if any(c_ is None for c_ in chunks) or len(chunks) != n:
        why.append(f"{sum(1 for c_ in chunks if c_ is None) + n - len(chunks)} chunks unread")
    unit = {"times": "d", "prop": "m3/d"}
    z7 = dict(pass_=not why, why=why[:30], n_why=len(why), n_capped_rowchunks=n_cap_rc, n_capped_rowsubsteps=n_cap_rs,
              **{f"{k_}_{unit.get(k_, 'm3')}": float(v_) for k_, v_ in w.items()})
    z7["exchange_m3"], z7["links_m3"], z7["outlet_m3"], z7["times_d"] = w["exchange"], w["links"], w["outlet"], w["times"]
    z7["flowlaw_m3"], z7["eps_prefix_m3"] = w["flowlaw"], w["eps"]
    return dict(chunks=chunks, z7=z7, N=N, n=n, m=m)


def at_sample(A, M, p_, j_, cfg):
    """The cumulative books of an arm at canonical sample (p, j), j = 0..40 on the 40-per-parent grid (Q_K: its sample 2j). None if
    the chunk is unread."""
    nsub = int(cfg["nsub"][A["arm"]])
    s_ = nsub // N_CANON
    m, Nf = M["m"], M["N"]
    ja = j_ * s_
    i_, l_ = (m - 1, Nf) if ja == nsub else (ja // Nf, ja % Nf)
    k_ = p_ * m + i_
    if k_ >= len(M["chunks"]) or M["chunks"][k_] is None:
        return None
    c_ = M["chunks"][k_]
    return dict(t=float(c_["t"][l_]), V=c_["V"][l_], Del=c_["Del"][l_], Cap=c_["Cap"][l_], Pend=c_["Pend"][l_], Ex=c_["Ex"][l_],
                Ex_cap=c_["Ex_cap"][l_], Ex_unc=c_["Ex_unc"][l_], L=c_["L"][l_], Out=float(c_["Out"][l_]), k=k_, l=l_)


# ==== Z8: the meters (§3, §2.4) ==============================================================================================================
def _meter_record_ok(src, arm):
    """W4b-2u's meter clauses (`coupled_valid_u`) on the selected meter's record."""
    why = []
    M = u._meter_rec(src, arm)
    if M is None or M.get("not_read"):
        return ["no meter record"]
    info = M.get("info") or {}
    if info.get("deadline_hit") or info.get("error"):
        why.append(f"the meter stopped or erred: {info.get('error')}")
    ch = M.get("chunks")
    if not isinstance(ch, list) or M.get("n") != M.get("metered") or M.get("n") != len(ch):
        why.append(f"{M.get('metered')} of {M.get('n')} booked native runs metered")
    else:
        bad = [x.get("k") for x in ch if x.get("stalled") or not (x.get("logs") or {}).get("equal") or (x.get("norms") or {}).get("state") != "pass"
               or not (x.get("I1") or {}).get("pass_") or not (x.get("I2") or {}).get("pass_")]
        if bad:
            why.append(f"{len(bad)} meter records fail (first {bad[0]})")
    for g_ in ("I1", "I2"):
        if not (M.get(g_) or {}).get("pass_"):
            why.append(f"M-{g_} fails")
    if not (M.get("logs") or {}).get("all_equal"):
        why.append("a meter-replay log differs from the booked log")
    if (M.get("norms") or {}).get("state") != "pass":
        why.append("the norm gate does not pass")
    return why


def _msum(Mt, k_, q):
    return np.asarray(Mt[f"c{k_:04d}_cls_{q}"], float).sum(axis=0)[:N_ROWS]


def z8_arm(A, extras, cfg, src=None):
    arm = A["arm"]
    Mt = extras.get("meter")
    why = []
    w = dict(pond=0.0, capture=0.0, balance=0.0, domain=0.0, steps=0.0, pieces=0.0)
    if Mt is None:
        return dict(pass_=False, why=["no meter"], **{f"{k_}_m3": None for k_ in w})
    rows = A["rows"]
    for k_ in range(A["n"]):
        pre = f"c{k_:04d}_"
        need = [pre + "cls_" + q for q in CLASS_KEYS] + [pre + "t", pre + "dt"] + [pre + f"dom_{q}" for q in ("dS", "dSs", "dPond")]
        miss = [x for x in need if x not in Mt]
        if miss:
            why.append(f"chunk {k_} missing from the meter ({len(miss)} keys)")
            continue
        tt = np.asarray(Mt[pre + "t"], float)
        arrs = [np.asarray(Mt[x], float) for x in need]
        if not all(np.all(np.isfinite(a_)) for a_ in arrs):
            why.append(f"chunk {k_}: a meter value is not finite")
            continue
        dt = float(A["t"][k_ + 1] - A["t"][k_])
        if np.any(np.diff(tt) <= 0) or tt.size == 0:
            why.append(f"chunk {k_}: the host steps are not in time order")
        w["steps"] = max(w["steps"], abs(float(tt[-1]) - dt) if tt.size else np.inf)
        g = lambda q: np.asarray(Mt[pre + "cls_" + q], float)[:, :N_ROWS]          # noqa: E731
        w["pond"] = max(w["pond"], float(np.abs(g("dPond_R").sum(axis=0) - (A["W"][k_ + 1] - A["W"][k_])).max()))
        w["capture"] = max(w["capture"], float(np.abs(g("src_R").sum(axis=0) + A["Pend"][k_ + 1]).max()))
        bal = g("dPond_R") - (g("rain") + g("sx_in") - g("sx_out") + g("sy_in") - g("sy_out") - g("sbnd_out") - g("infil"))
        w["balance"] = max(w["balance"], float(np.abs(bal).max()))
        r_ = rows[k_]
        w["domain"] = max(w["domain"], abs(float(np.sum(Mt[pre + "dom_dS"])) - float(r_["dS"])), abs(float(np.sum(Mt[pre + "dom_dSs"])) - float(r_["dS_ss"])),
                          abs(float(np.sum(Mt[pre + "dom_dPond"])) - float(r_["dPond"])))
    if arm == "Rh":
        P_ = extras.get("pieces")
        if P_ is None:
            why.append("pieces: no pieces meter")
        else:
            for k_ in range(A["n"]):
                try:
                    for q in CLASS_KEYS:
                        agg = _msum(Mt, k_, q)
                        w["pieces"] = max(w["pieces"], float(np.abs(agg - (_msum(P_, 2 * k_, q) + _msum(P_, 2 * k_ + 1, q))).max()))
                except KeyError as err:
                    why.append(f"pieces: chunk {k_} missing ({err!r})")
                    break
    for nm, tol, lab in (("pond", TOL_CHUNK, "the sump pond's change"), ("capture", TOL_CHUNK, "the drain against the capture"),
                         ("balance", TOL_CHUNK, "the sump pond's balance per step"), ("domain", TOL_CHUNK, "the domain books against the rows"),
                         ("steps", TOL_T, "the last host step against the chunk's end"), ("pieces", TOL_CHUNK, "the pieces against the chunk")):
        if not w[nm] <= tol:
            why.append(f"{nm}: {lab}, largest error {w[nm]:.3g}")
    if cfg.get("meter_records") and src is not None:
        why += [f"meter record: {x}" for x in _meter_record_ok(src, arm)]
    return dict(pass_=not why, why=why[:20], **{(f"{k_}_d" if k_ == "steps" else f"{k_}_m3"): float(v_) for k_, v_ in w.items()})


# ==== Z9: the class identities (§2.6, §13-4) ==================================================================================================
FAMILIES = dict(P=("P",), ii=("ii_in", "ii_out", "ii_net"), iii=("iii_in", "iii_out", "iii_net"), iv=("iv_in", "iv_out", "iv_net"), X_c=("X_c",))


def class_values(A, extras, cfg, i_):
    """The class values of one arm at fine boundary i (m³), rebuilt from the books (§2.6 as amended §13-4), with their components:
    contact (the lumped contact's allocation, chunk by chunk), host (R's metered host faces), outlet (the network's outlet and
    overflow), and P's parts (V, Pend, W, tau)."""
    ret, Mt = extras["ret"], extras["meter"]
    frac = np.asarray(A["Z"]["seg_wet_frac"], float)
    z19 = np.zeros(N_ROWS)
    c_ = dict(iii_out=z19.copy(), iii_in=z19.copy(), ii_out=z19.copy(), ii_in=z19.copy())
    h_ = {q: z19.copy() for q in ("ii_in", "ii_out", "iii_in", "iii_out", "iv_in", "iv_out")}
    wet_in_all, O = z19.copy(), 0.0
    for k_ in range(i_):
        bk = (ret[k_].get("wl") or {}).get("books") or {}
        wi = np.asarray(bk.get("wet_in"), float)[:N_ROWS]
        wo = (np.asarray(bk.get("wet_out"), float) + np.asarray(bk.get("G"), float))[:N_ROWS]
        sh = np.asarray(cfg["share_fn"](frac[k_ + 1, :N_ROWS]), float)
        c_["iii_out"] += (1.0 - sh) * wi
        c_["iii_in"] += (1.0 - sh) * wo
        c_["ii_out"] += sh * wi
        c_["ii_in"] += sh * wo
        wet_in_all += wi
        if bk.get("O") is not None:
            O += float(np.sum(np.asarray(bk["O"], float)[:N_ROWS]))
        for q in h_:
            h_[q] += _msum(Mt, k_, q)
    Out = float(A["Out"][i_])
    st0, st = extras["states"].get(0), extras["states"].get(i_)
    pend = {r_: float(A["Pend"][i_][r_]) for r_ in range(N_ROWS)}
    tau = np.asarray(cfg["tau_fn"](st0, st, A["V"][i_][:N_ROWS], pend), float)
    P = A["V"][i_][:N_ROWS] + A["Pend"][i_] + A["W"][i_] + tau
    v = {}
    comp = {}

    def put(id_, level, row, val, parts):
        v[(id_, level, row)] = float(val)
        comp[(id_, level, row)] = {kk: float(x) for kk, x in parts.items()}
    for r_ in range(N_ROWS):
        put("P", "row", r_, P[r_], dict(V=A["V"][i_][r_], Pend=A["Pend"][i_][r_], W=A["W"][i_][r_], tau=tau[r_]))
        for fam in ("ii", "iii"):
            co, ci, ho, hi = c_[f"{fam}_out"][r_], c_[f"{fam}_in"][r_], h_[f"{fam}_out"][r_], h_[f"{fam}_in"][r_]
            put(f"{fam}_out", "row", r_, co + ho, dict(contact=co, host=ho))
            put(f"{fam}_in", "row", r_, ci + hi, dict(contact=ci, host=hi))
            put(f"{fam}_net", "row", r_, (ci + hi) - (co + ho), dict(contact=ci - co, host=hi - ho))
    put("P", "total", None, P.sum(), dict(V=A["V"][i_][:N_ROWS].sum(), Pend=A["Pend"][i_].sum(), W=A["W"][i_].sum(), tau=tau.sum()))
    for fam in ("ii", "iii"):
        co, ci, ho, hi = c_[f"{fam}_out"].sum(), c_[f"{fam}_in"].sum(), h_[f"{fam}_out"].sum(), h_[f"{fam}_in"].sum()
        put(f"{fam}_out", "total", None, co + ho, dict(contact=co, host=ho))
        put(f"{fam}_in", "total", None, ci + hi, dict(contact=ci, host=hi))
        put(f"{fam}_net", "total", None, (ci + hi) - (co + ho), dict(contact=ci - co, host=hi - ho))
    ivo_h, ivi_h = h_["iv_out"].sum(), h_["iv_in"].sum()
    put("iv_out", "total", None, ivo_h + Out + O, dict(host=ivo_h, outlet=Out + O))
    put("iv_in", "total", None, ivi_h, dict(host=ivi_h))
    put("iv_net", "total", None, ivi_h - (ivo_h + Out + O), dict(host=ivi_h - ivo_h, outlet=-(Out + O)))
    put("X_c", "total", None, (c_["ii_out"] + c_["iii_out"] + h_["ii_out"] + h_["iii_out"]).sum() + ivo_h + Out + O,
        dict(contact=wet_in_all.sum(), host=(h_["ii_out"] + h_["iii_out"]).sum() + ivo_h, outlet=Out + O))
    return v, comp, tau


def z9_arm(A, extras, cfg):
    pt = _parent_times(cfg)
    fam_of = {id_: fam for fam, ids in FAMILIES.items() for id_ in ids}
    res = {fam: dict(max_m3=0.0, n=0, missing=0) for fam in FAMILIES}
    vals, comps, taus = {}, {}, {}
    arm = A["arm"]
    by_e = {}
    for it in extras.get("E_items") or []:
        if it.get("id") in fam_of:
            by_e.setdefault(str(it["e"]), []).append(it)
    for e_, its in sorted(by_e.items()):
        p_ = _endpoint_index(e_, pt)
        if p_ is None:
            for it in its:
                res[fam_of[it["id"]]]["missing"] += 1
            continue
        i_ = p_ * A["m"]
        try:
            v, comp, tau = class_values(A, extras, cfg, i_)
        except Exception as err:                                   # noqa: BLE001 -- recorded: every family unread at this endpoint
            for it in its:
                res[fam_of[it["id"]]]["missing"] += 1
            res.setdefault("_errors", []).append(f"{e_}: {err!r}")
            continue
        taus[e_] = tau
        for it in its:
            key = (it["id"], it["level"], it.get("row"))
            f_ = res[fam_of[it["id"]]]
            f_["n"] += 1
            if key not in v:
                f_["missing"] += 1
                continue
            d = abs(float(it["values"][arm]) - v[key])
            f_["max_m3"] = max(f_["max_m3"], d) if np.isfinite(d) else np.inf
            vals[(it["id"], it["level"], it.get("row"), e_)] = v[key]
            comps[(it["id"], it["level"], it.get("row"), e_)] = comp[key]
    errs = res.pop("_errors", [])
    fams = {fam: dict(pass_=bool(r_["n"] > 0 and r_["missing"] == 0 and r_["max_m3"] <= TOL_CHUNK), max_m3=float(r_["max_m3"]), n=r_["n"],
                      missing=r_["missing"]) for fam, r_ in res.items()}
    return dict(pass_=all(f_["pass_"] for f_ in fams.values()), families=fams, errors=errs[:5], values=vals, components=comps, tau=taus)


# ==== Z11: the applicability (§13-8) ========================================================================================================
def z11_arm(A, extras, cfg, base):
    why = []
    ap = cfg.get("applicability") or {}
    if ap.get("drain_q_hat_weight") != 0.0:
        why.append("the ladder's drain_q_hat_weight is not 0")
    if ap.get("supply"):
        why.append("a supply term")
    fb = extras.get("feedback") or {}
    if fb.get("on_limit") != "flag":
        why.append(f"the feedback's on_limit is {fb.get('on_limit')!r}, not 'flag'")
    if fb.get("halving") == "hold_rate":
        why.append("a hold_rate halving (hold_carry)")
    ret = extras.get("ret") or {}
    wi = 0.0
    for k_ in range(A["n"]):
        r_ = ret.get(k_)
        if r_ is None:
            why.append(f"chunk {k_}: no retained record")
            break
        wi = max(wi, float(np.abs(np.asarray(r_["inflow"], float)[:N_ROWS] * (A["t"][k_ + 1] - A["t"][k_]) - A["Pend"][k_]).max()))
        if int(r_.get("attempt", 0) or 0) != 0:
            why.append(f"chunk {k_}: a feedback halving (attempt {r_.get('attempt')})")
    if not wi <= TOL_INFLOW:
        why.append(f"the retained inflow x dt against removed_prev: {wi:.3g} m³")
    if not (base.get("z5") or {}).get("pass_"):
        why.append("Z5 fails")
    if cfg.get("net_n_f") is not None and abs(float(cfg["net_n_f"]) - float(cfg["n_f"])) > 1e-9:
        why.append(f"the flow-law network's n_f {cfg['net_n_f']} differs from the run's {cfg['n_f']}")
    return dict(pass_=not why, why=why[:10], inflow_m3=float(wi))


# ==== Z10: the halves (§2.5 as amended §13-3) =================================================================================================
def _ck_host(A, j_, cfg):
    ck = l2._ck(A["dir"], j_)
    return _state_of(ck, cfg)


def half_books(AH, AR, MR, p_, cfg, zH, zR):
    """One half (parent p) at t_h = t_p + d0: H's boundary 2p + 1 against R_h's network at the M43 sample (p, N/2) and its host at the end
    of piece 0. Returns the row: its state (read, unread (odd half...), unread (Z10: ...)), the conditions and, when read, the terms."""
    units = int(round((AR["t"][p_ + 1] - AR["t"][p_]) / 1e-6))
    d0 = units // 2
    t_h = AR["t"][p_] + d0 * 1e-6
    row = dict(parent=p_, units_us=units, t_h=float(t_h))
    if units % 2:
        return dict(row, state="unread (odd half: no common time)", why=[f"dK = {units} µd is odd"])
    why = []
    a_ = d0 / units
    if not ((zH.get("z4") or {}).get("pass_") and (zR.get("z4") or {}).get("pass_")):
        why.append("Z4 fails on H or R_h")
    jh = 2 * p_ + 1
    if abs(AH["t"][jh] - t_h) > TOL_T:
        why.append(f"H's boundary {jh} is not at t_h")
    prs = {(int(x["chunk"]), int(x["piece"])): x for x in AR.get("pieces") or []}
    p0, p1 = prs.get((p_, 0)), prs.get((p_, 1))
    if p0 is None or p1 is None:
        return dict(row, state="unread (Z10: pieces)", why=["piece 0 or 1 missing"])
    if abs(float(p0["dt"]) - d0 * 1e-6) > TOL_T or abs(float(p0["t0"]) - AR["t"][p_]) > TOL_T:
        why.append("pieces: piece 0's start or duration")
    agg = max(abs(float(AR["rows"][p_][q]) - (float(p0[q]) + float(p1[q]))) for q in PIECE_ADD)
    if not agg <= TOL_CHUNK:
        why.append(f"pieces: the aggregated row differs from the pieces' sum by {agg:.3g} m³")
    Pn = A_sum(AR["Pend"][p_ + 1])
    al = abs(-float(p0["deviation_in"]) - a_ * Pn)
    P_ = AR["extras"].get("pieces")
    if P_ is None or f"c{2 * p_:04d}_cls_src_R" not in P_:
        why.append("allocation: no piece-0 meter")
        alr = np.inf
    else:
        alr = float(np.abs(_msum(P_, 2 * p_, "src_R") + a_ * AR["Pend"][p_ + 1]).max())
    if not (al <= TOL_CHUNK and alr <= TOL_CHUNK):
        why.append(f"allocation: piece 0's removal against a Pend(p+1): {al:.3g} m³ total, {alr:.3g} m³ per row")
    bR = at_sample(AR, MR, p_, N_CANON // 2, cfg)
    if bR is None or not np.all(np.isfinite(bR["V"])) or abs(bR["t"] - t_h) > TOL_T:
        why.append("the M43 sample (p, N/2) is missing, not finite, or not at t_h")
    pz = AR["extras"]["piece0"].get(p_) or {}
    cells = [tuple(c_) for c_ in cfg["sump_cells"]][:N_ROWS]
    area = float(cfg["area"])
    if "press" not in pz or "satur" not in pz:
        why.append("two sources: piece 0's outputs are unreadable")
        Wp = None
    else:
        Wp = np.array([max(float(pz["press"][-1][c_]), 0.0) * area for c_ in cells])
        Wm = AR["W"][p_] + (_msum(P_, 2 * p_, "dPond_R") if P_ is not None else np.nan)
        if not float(np.abs(Wp - Wm).max()) <= TOL_CHUNK:
            why.append(f"two sources: the pond from the pressure and from the meter differ by {float(np.abs(Wp - Wm).max()):.3g} m³")
        h0 = _ck_host(AR, p_, cfg)
        try:
            sp = cfg["storage_fn"](h0, dict(press=pz["press"], satur=pz["satur"]))
            if not abs(sp - (float(p0["dS"]) + float(p0["dS_ss"]))) <= TOL_CUM:
                why.append(f"prefix: piece 0's storage change against its output state differs by {abs(sp - float(p0['dS']) - float(p0['dS_ss'])):.3g} m³")
        except Exception as err:                                   # noqa: BLE001 -- recorded: the half is unread
            why.append(f"prefix: {err!r}")
    if why:
        return dict(row, state=f"unread (Z10: {why[0].split(':')[0]})", why=why)
    hb = AR["host"]
    tot = dict(V=float(bR["V"].sum()), Pend=float(bR["Pend"].sum()), W=float(Wp.sum()), Cap=float(bR["Cap"].sum()), Del=float(bR["Del"].sum()),
               Ex=float(bR["Ex"].sum()), Out=float(bR["Out"]), ptot=float(np.maximum(np.asarray(pz["press"][-1], float), 0.0).sum() * area),
               Rain=float(hb["Rain"][p_] + float(p0["net_top_in"]) - float(p0["deviation_in"])), Cap_h=float(hb["Cap_h"][p_] - float(p0["deviation_in"])),
               X=float(hb["X"][p_] + float(p0["source_in"])), B=float(hb["B"][p_] + float(p0["source_booked"])),
               S=float(hb["S"][p_] + float(p0["dS"]) + float(p0["dS_ss"])), P=float(hb["P"][p_] + float(p0["dPond"])),
               R=float(hb["R"][p_] + float(p0["overland_out"])), Res=float(hb["Res"][p_] + float(p0["resid_ss"])),
               Resabs=float(hb["Resabs"][p_] + abs(float(p0["resid_ss"]))), SS=float(hb["SS"][p_] + float(p0["dS_sump_soil"])))
    tot["Sh"] = tot["Cap_h"] - tot["Cap"]
    b_R = dict(tot=tot, row=dict(V=bR["V"].copy(), Pend=bR["Pend"].copy(), W=Wp, Cap=bR["Cap"].copy(), Del=bR["Del"].copy(), Ex=bR["Ex"].copy(),
                                 L=bR["L"].copy(), Out=float(bR["Out"])))
    b_H = l2.book(AH, jh)
    T = l2.terms(b_H, b_R)
    if not (abs(T["rec_V"]) <= TOL_REC and abs(T["rec_c"]) <= TOL_REC and T["rec_rows"] <= TOL_REC):
        return dict(row, state="unread (Z10: recomposition)", why=[f"recomposition: V {T['rec_V']:.3g}, c {T['rec_c']:.3g}, rows {T['rec_rows']:.3g} m³"])
    dX = dict(R_L=LITRE * (tot["Ex"] - tot["X"]), H_L=LITRE * (b_H["tot"]["Ex"] - b_H["tot"]["X"]))
    return dict(row, state="read", why=[], T=T, dX=dX)


def A_sum(x):
    return float(np.sum(x))


def halves(arms, Z, cfg):
    AH, AR = arms["H"], arms["Rh"]
    zH, zR = Z["arms"]["H"], Z["arms"]["Rh"]
    rows = []
    for p_ in range(N_PARENT):
        if not (zH["pass_"] and zR["pass_"]):
            rows.append(dict(parent=p_, state="unread (Z10: Z fails on H or R_h)", why=["Z fails on H or R_h"]))
            continue
        try:
            rows.append(half_books(AH, AR, AR["M46"], p_, cfg, zH, zR))
        except Exception as err:                                   # noqa: BLE001 -- recorded: that half is unread
            rows.append(dict(parent=p_, state="unread (Z10: error)", why=[repr(err)]))
    return rows


# ==== the gates of every arm and pair ===========================================================================================================
def gates(arms, cfg, src):
    Z = dict(arms={}, pairs={})
    for arm, A in arms.items():
        base = l2.z_arm(A, cfg)
        ex = A.get("extras") or {}
        if A.get("ok"):
            M = m46_arm(A, ex, cfg)
            z8 = z8_arm(A, ex, cfg, src)
            try:
                z9 = z9_arm(A, ex, cfg)
            except Exception as err:                               # noqa: BLE001 -- recorded: every family unread
                z9 = dict(pass_=False, families={f_: dict(pass_=False, max_m3=None, n=0, missing=0) for f_ in FAMILIES}, errors=[repr(err)],
                          values={}, components={}, tau={})
            z11 = z11_arm(A, ex, cfg, base)
        else:
            M = dict(chunks=[], z7=dict(pass_=False, why=["the arm is not read"]), N=None, n=0, m=A["m"])
            z8 = dict(pass_=False, why=["the arm is not read"])
            z9 = dict(pass_=False, families={f_: dict(pass_=False, max_m3=None, n=0, missing=0) for f_ in FAMILIES}, errors=[], values={},
                      components={}, tau={})
            z11 = dict(pass_=False, why=["the arm is not read"])
        A["M46"], A["Z9"], A["Zbase"] = M, z9, base
        ok = bool(base["pass_"] and base["z5"]["pass_"] and M["z7"]["pass_"] and z8["pass_"] and z11["pass_"])
        why = list(base.get("why") or []) + [f"Z7: {x}" for x in M["z7"]["why"][:3]] + [f"Z8: {x}" for x in z8.get("why", [])[:3]] + \
            [f"Z11: {x}" for x in z11.get("why", [])[:3]]
        Z["arms"][arm] = dict(pass_=ok, why=why[:20], gates=base["gates"], z4=base["z4"], z5=base["z5"], z7=M["z7"], z8=z8,
                              z9=dict(pass_=z9["pass_"], families=z9["families"], errors=z9.get("errors")), z11=z11)
    for nm, (x, y_) in COMPARISONS.items():
        Z["pairs"][nm] = l2.pair_check(arms[x], arms[y_])
    hr = halves(arms, Z, cfg)
    Z["halves_full"] = hr
    Z["halves"] = dict(rows=[{kk: v_ for kk, v_ in r_.items() if kk not in ("T",)} for r_ in hr], n_read=sum(1 for r_ in hr if r_["state"] == "read"),
                       odd=[r_["parent"] for r_ in hr if r_["state"].startswith("unread (odd")])
    Z["pass_"] = bool(all(z_["pass_"] for z_ in Z["arms"].values()) and all(pc["pass_"] for pc in Z["pairs"].values()))
    return Z


# ==== the readings (§4, §13-4 to §13-10) ===================================================================================================
def _regime_at(M, i_):
    """The cumulative capped and uncapped exchange per row at fine boundary i (m³)."""
    ch = M["chunks"]
    if i_ < len(ch) and ch[i_] is not None:
        return ch[i_]["Ex_cap"][0], ch[i_]["Ex_unc"][0]
    if i_ == len(ch) and ch and ch[-1] is not None:
        return ch[-1]["Ex_cap"][-1], ch[-1]["Ex_unc"][-1]
    return np.full(N_ROWS, np.nan), np.full(N_ROWS, np.nan)


def _fc(dV, dEx, dOut, D, floor):
    fates = dict(V=fate_state(dV, D, floor), Ex=fate_state(dEx, D, floor), Out=fate_state(dOut, D, floor))
    carry = {q: dict(state=carry_state(dq, D, floor), share=(float(dq / D) if D else None))
             for q, dq in (("V", dV), ("Ex", dEx), ("Out", dOut))}
    return fates, carry


def boundary_extras(b_, T, MX, MY, iX, iY):
    """§13-5, §13-9 at a boundary: the fates and carry shares of V, Ex and Out (totals) and of V_r, Ex_r (rows, D_r = u_r + c_r + l_r); the
    regime split of dEx; the capture split of D."""
    fates, carry = _fc(T["dV"], T["dEx"], T["dOut"], T["D"], B_F)
    R_ = T["rows"]
    b_["fates"], b_["carry"] = fates, carry
    b_["row_fates"] = dict(V=[fate_state(R_["dV"][r_], R_["D"][r_], B_R) for r_ in range(N_ROWS)],
                           Ex=[fate_state(-R_["e"][r_], R_["D"][r_], B_R) for r_ in range(N_ROWS)])
    cx, ux = _regime_at(MX, iX)
    cy, uy = _regime_at(MY, iY)
    dcap, dunc = float(np.sum(cx - cy)), float(np.sum(ux - uy))
    b_["regime"] = dict(dcap_L=LITRE * dcap, dunc_L=LITRE * dunc, label=regime_label(dcap, dunc, B_F),
                        rows_dcap_L=[float(LITRE * v_) for v_ in (cx - cy)], rows_dunc_L=[float(LITRE * v_) for v_ in (ux - uy)])
    b_["capture_split"] = dict(dCap_L=LITRE * T["dCap"], mdPend_L=-LITRE * T["dPend"])
    return b_


def dense_reading(nm, AX, AY, cfg):
    """§4.5, §4.7, §13-5, §13-9: X - Y at every common canonical sample (p, j), j = 0..40: the network's books from M46 (exact), the
    fates, the carry states, the in-chunk storage labels and the regime split; the chunk states over the 39 parent-interior samples;
    the recomposition. Returns the JSON part and the arrays."""
    MX, MY = AX["M46"], AY["M46"]
    keys, rows_out = [], []
    arr = {q: [] for q in ("t_x", "t_y", "dV", "D", "e", "o", "dcap", "dunc", "dCap", "mdPend", "rec")}
    rarr = {q: [] for q in ("dV", "ddel", "l", "e")}
    st = {q: [] for q in ("fate_V", "fate_Ex", "fate_Out", "carry_V", "carry_Ex", "carry_Out", "label_tot", "regime")}
    rst = {q: [] for q in ("fate_V", "label")}
    rec_max, off_max, miss = 0.0, 0.0, []
    for p_ in range(N_PARENT):
        for j_ in range(0 if p_ == 0 else 1, N_CANON + 1):
            bx, by = at_sample(AX, MX, p_, j_, cfg), at_sample(AY, MY, p_, j_, cfg)
            if bx is None or by is None:
                miss.append([p_, j_])
                continue
            off = abs(bx["t"] - by["t"])
            off_max = max(off_max, off)
            if off > TIME_TOL_D:
                miss.append([p_, j_])
                continue
            dV = bx["V"] - by["V"]
            ddel = bx["Del"] - by["Del"]
            dEx = bx["Ex"] - by["Ex"]
            dL = bx["L"] - by["L"]
            dOut = bx["Out"] - by["Out"]
            o_r = np.zeros(N_ROWS)
            o_r[-1] = -dOut
            D, e_, o_ = float(ddel.sum()), -float(dEx.sum()), -dOut
            dVt = float(bx["V"].sum() - by["V"].sum())
            rec = max(abs(dVt - (D + e_ + o_)), float(np.abs(dV - (ddel + dL - dEx + o_r)).max()))
            rec_max = max(rec_max, rec)
            dcap, dunc = float((bx["Ex_cap"] - by["Ex_cap"]).sum()), float((bx["Ex_unc"] - by["Ex_unc"]).sum())
            keys.append([p_, j_])
            for q, v_ in (("t_x", bx["t"]), ("t_y", by["t"]), ("dV", dVt), ("D", D), ("e", e_), ("o", o_), ("dcap", dcap), ("dunc", dunc),
                          ("dCap", float((bx["Cap"] - by["Cap"]).sum())), ("mdPend", -float((bx["Pend"] - by["Pend"]).sum())), ("rec", rec)):
                arr[q].append(v_)
            for q, v_ in (("dV", dV), ("ddel", ddel), ("l", dL), ("e", -dEx)):
                rarr[q].append(v_)
            fates, carry = _fc(dVt, -e_, -o_, D, B_F)
            st["fate_V"].append(fates["V"]); st["fate_Ex"].append(fates["Ex"]); st["fate_Out"].append(fates["Out"])
            st["carry_V"].append(carry["V"]["state"]); st["carry_Ex"].append(carry["Ex"]["state"]); st["carry_Out"].append(carry["Out"]["state"])
            st["label_tot"].append(inchunk_label(dict(supply=D, exchange=e_, outlet=o_), dVt, B_F))
            st["regime"].append(regime_label(dcap, dunc, B_F))
            Dr = ddel + dL
            rst["fate_V"].append([fate_state(dV[r_], Dr[r_], B_R) for r_ in range(N_ROWS)])
            rl = []
            for r_ in range(N_ROWS):
                parts = dict(delivery=ddel[r_], routing=dL[r_], exchange=-dEx[r_])
                if r_ == N_ROWS - 1:
                    parts["outlet"] = o_r[r_]
                rl.append(inchunk_label(parts, dV[r_], B_R, row=True))
            rst["label"].append(rl)
    kidx = {tuple(k_): i_ for i_, k_ in enumerate(keys)}
    chunks = {}
    for p_ in range(N_PARENT):
        idx = [kidx.get((p_, j_)) for j_ in range(1, N_CANON)]
        if any(i_ is None for i_ in idx):
            chunks[str(p_)] = dict(state="unread (samples)")
            continue
        chunks[str(p_)] = dict(V=chunk_state([st["carry_V"][i_] for i_ in idx]), Ex=chunk_state([st["carry_Ex"][i_] for i_ in idx]),
                               Out=chunk_state([st["carry_Out"][i_] for i_ in idx]),
                               regime_capped_n=sum(1 for i_ in idx if st["regime"][i_] == "capped-carried"),
                               counts={q: _counts(Counter(st[f"carry_{q}"][i_] for i_ in idx)) for q in ("V", "Ex", "Out")})
    part = dict(state=("read" if not miss else f"incomplete ({len(miss)} samples missing or off by more than {TIME_TOL_D:g} d)"),
                n_samples=len(keys), n_missing=len(miss), offset_max_d=off_max, recomposition_m3=rec_max, chunks=chunks,
                labels_tot=_counts(Counter(st["label_tot"])), fates_tot={q: _counts(Counter(st[f"fate_{q}"])) for q in ("V", "Ex", "Out")})
    arrays = {f"{nm}_keys": np.array(keys, np.int64), **{f"{nm}_{q}": np.array(v_, float) for q, v_ in arr.items()},
              **{f"{nm}_rows_{q}": np.array(v_, float) for q, v_ in rarr.items()},
              **{f"{nm}_{q}": np.array(v_, dtype="U40") for q, v_ in st.items()}, **{f"{nm}_rows_{q}": np.array(v_, dtype="U40") for q, v_ in rst.items()}}
    return part, arrays, kidx


def windows_reading(nm, cmp_, arrays, kidx, half_rows=None, fine=None):
    """§4.8 with §13-9: each window's trajectory at every common sample (cumulative and since the entry), the extrema, the
    recomposition, with the rows; u and c where the split is read (the boundaries; L_HR's halves; L_QH at H's fine boundaries)."""
    P = populations()
    bnd = {b_["p"]: b_ for b_ in cmp_["boundaries"]}
    half = {r_["parent"]: r_ for r_ in (half_rows or []) if r_.get("state") == "read"}
    fine_ = {f_["j"]: f_ for f_ in (fine or [])}
    out = {}
    for wn, chunks in P["windows"].items():
        samples = [[chunks[0], 0]] + [[c_, j_] for c_ in chunks for j_ in range(1, N_CANON + 1)]
        traj = {q: [] for q in ("dV_L", "D_L", "e_L", "o_L", "dcap_L", "dunc_L", "u_L", "c_L", "rows_dV_L", "rows_l_L", "rows_e_L", "rows_ddel_L")}
        rec = 0.0
        for c_, j_ in samples:
            key = (c_ - 1, N_CANON) if j_ == 0 else (c_, j_)
            i_ = kidx.get(key)
            if i_ is None:
                return dict(state=f"incomplete (window {wn}: sample {key} missing)")
            g = lambda q: float(arrays[f"{nm}_{q}"][i_])                                        # noqa: E731
            for q, src_ in (("dV_L", "dV"), ("D_L", "D"), ("e_L", "e"), ("o_L", "o"), ("dcap_L", "dcap"), ("dunc_L", "dunc")):
                traj[q].append(LITRE * g(src_))
            for q, src_ in (("rows_dV_L", "dV"), ("rows_l_L", "l"), ("rows_e_L", "e"), ("rows_ddel_L", "ddel")):
                traj[q].append([float(LITRE * x) for x in arrays[f"{nm}_rows_{src_}"][i_]])
            rec = max(rec, g("rec"))
            u_ = c__ = None
            if j_ in (0, N_CANON):
                b_ = bnd.get(c_ if j_ == 0 else c_ + 1)
                if b_ is not None:
                    u_, c__ = b_["tot"]["u"], b_["tot"]["c"]
            elif j_ == N_CANON // 2 and c_ in half:
                u_, c__ = half[c_]["tot"]["u"], half[c_]["tot"]["c"]
            elif fine_ and j_ % (N_CANON // 2) == 0:
                f_ = fine_.get(2 * c_ + j_ // (N_CANON // 2))
                if f_ is not None:
                    u_, c__ = f_["tot"]["u"], f_["tot"]["c"]
            traj["u_L"].append(u_)
            traj["c_L"].append(c__)
        inc = {q: [None if v_ is None else (v_ - traj[q][0] if traj[q][0] is not None else None) for v_ in traj[q]]
               for q in ("dV_L", "D_L", "e_L", "o_L", "dcap_L", "dunc_L", "u_L", "c_L")}
        ext = {}
        for q in ("dV_L", "D_L", "e_L", "o_L", "dcap_L", "dunc_L"):
            i_ = int(np.argmax(np.abs(traj[q])))
            ext[q] = dict(max_abs_L=float(abs(traj[q][i_])), at=samples[i_])
        out[wn] = dict(state="read", chunks=chunks, samples=samples, trajectory=traj, increments=inc, extrema=ext, recomposition_m3=rec,
                       entry=dict(**{q: traj[q][0] for q in ("dV_L", "D_L", "e_L", "o_L")}), exit=dict(**{q: traj[q][-1] for q in ("dV_L", "D_L", "e_L", "o_L")}))
    return out


def half_reading(r_):
    """L_HR at a half: the terms (L), the labels, the fates and carry shares, the exchange timing discrepancy."""
    if r_.get("state") != "read":
        return {kk: v_ for kk, v_ in r_.items() if kk not in ("T", "dX")}
    T = r_["T"]
    lab, rl = l2.labels_at(T, True)
    fates, carry = _fc(T["dV"], T["dEx"], T["dOut"], T["D"], B_F)
    return dict(parent=r_["parent"], state="read", why=[], t_h_d=r_["t_h"], units_us=r_["units_us"], tot=l2._litres(T), labels=lab,
                rows=dict(values={kk: [float(LITRE * v_) for v_ in T["rows"][kk]] for kk in ("dV", "u", "c", "l", "e", "o", "D")}, labels=rl),
                fates=fates, carry=carry, dX_L=r_["dX"])


# ==== the OBS lists and the mappings (§4.6, §4.7, §13-4, §13-6) ==============================================================================
def obs_lists(src):
    """W4b-2u's own comparison reader (`_part_u`, `_compare`): S_HC's and S_QH's complete exceedance lists, E's V_F and depth values."""
    return (OBS_FN or l2.obs_lists_real)(src)


def lists_check(ob, sup):
    return {nm: bool((sup.get("exceed_summary") or {}).get(nm) is not None and
                     l2._norm(u._exceed_summary(dict(exceed=(ob["C"].get(nm) or {}).get("exceed") or []))) == l2._norm(sup["exceed_summary"][nm]))
            for nm in ("S_HC", "S_QH")}


def _family(oid):
    if oid in ("V_F", "depth_mm", "P", "X_c"):
        return oid
    for fam in ("iii", "ii", "iv"):
        if oid.startswith(fam + "_"):
            return fam
    return None


def obs_map(ob, sup, comps, arms, cfg, depth_ok):
    """Every OBS exceedance of S_HC (on L_HC) and S_QH (on L_QH), mapped through its family's identity (§13-4): V_F and depth on W4b-2l's
    labels and the fate; P on the fill-water label; the classes on their own components and fate. Units: d and b in the item's unit,
    the floor in L."""
    pt = _parent_times(cfg)
    match = lists_check(ob, sup)
    res = dict(lists_match=match)
    for nm, lc in (("S_HC", "L_HC"), ("S_QH", "L_QH")):
        x_, y_ = COMPARISONS[lc]
        ex = [x for x in (ob["C"].get(nm) or {}).get("exceed") or [] if x["part"] == "obs"]
        if not match[nm]:
            res[nm] = dict(state="unread (lists)", why=["the recomputed list does not match the supplement's summary"], n_items=len(ex))
            continue
        cmp_ = comps.get(lc) or {}
        if cmp_.get("state") != "read":
            res[nm] = dict(state=f"unread ({lc}: {cmp_.get('state')})", n_items=len(ex))
            continue
        bnd = {b_["p"]: b_ for b_ in cmp_["boundaries"]}
        Zx, Zy = arms[x_]["Z9"], arms[y_]["Z9"]
        items, unm = [], []
        for x in ex:
            kk = list(x["key"])
            oid, lev, row, e_ = kk[0], kk[1], kk[2], kk[3]
            fam = _family(oid)
            p_ = _endpoint_index(e_, pt)
            rec = dict(key=kk, family=fam, level=lev, row=row, d=float(x["d"]), d_unit=("mm" if oid == "depth_mm" else "m3"), b=float(x["b"]),
                       b_unit=("mm" if oid == "depth_mm" else "m3"), floor_L=LITRE * (B_R if lev == "row" else B_F), floor_unit="L")
            if fam is None:
                unm.append(dict(key=kk, reason="no mapping rule for this observable"))
                continue
            if p_ is None:
                unm.append(dict(key=kk, reason="the endpoint is not a parent boundary"))
                continue
            b_ = bnd[p_]
            rec["p"] = p_
            floor = B_R if lev == "row" else B_F
            D = (b_["rows"]["values"]["D"][int(row)] if lev == "row" else b_["tot"]["D"]) / LITRE
            if fam in ("V_F", "depth_mm"):
                if fam == "depth_mm" and not depth_ok:
                    unm.append(dict(key=kk, reason="the depth relation does not hold"))
                    continue
                if lev == "row":
                    rec["labels"] = b_["rows"]["labels"][int(row)] if b_["rows"]["labels"] else None
                    rec["fate"] = b_["row_fates"]["V"][int(row)]
                else:
                    rec["labels"], rec["fate"] = b_["labels"], b_["fates"]["V"]
                items.append(rec)
                continue
            fk = "P" if fam == "P" else fam
            if not (Zx["families"][fk]["pass_"] and Zy["families"][fk]["pass_"]):
                unm.append(dict(key=kk, reason=f"family {fk} unread (identity) on {x_ if not Zx['families'][fk]['pass_'] else y_}"))
                continue
            ck = (oid, lev, row, e_)
            cx, cy = Zx["components"].get(ck), Zy["components"].get(ck)
            if cx is None or cy is None:
                unm.append(dict(key=kk, reason="the item is not among E's rebuilt values"))
                continue
            comp = {kq: cx[kq] - cy[kq] for kq in cx}
            d = float(x["d"])
            if fam == "P":
                if lev == "row":
                    r_ = int(row)
                    V_ = b_["rows"]["values"]
                    parts = dict(arrival=V_["c"][r_] / LITRE, routing=V_["l"][r_] / LITRE, exchange=V_["e"][r_] / LITRE, outlet=V_["o"][r_] / LITRE,
                                 cell=comp["tau"])
                else:
                    parts = dict(arrival=b_["tot"]["c"] / LITRE, routing=0.0, exchange=b_["tot"]["e"] / LITRE, outlet=b_["tot"]["o"] / LITRE,
                                 cell=comp["tau"])
                if abs(d - sum(parts.values())) > TOL_REC:
                    unm.append(dict(key=kk, reason=f"P's recomposition: {abs(d - sum(parts.values())):.3g} m³"))
                    continue
                rec.update(parts={kq: LITRE * v_ for kq, v_ in parts.items()}, parts_unit="L", label=fill_label(parts, d, floor))
            else:
                if abs(d - sum(comp.values())) > TOL_CHUNK:
                    unm.append(dict(key=kk, reason=f"the components do not sum to the item: {abs(d - sum(comp.values())):.3g} m³"))
                    continue
                rec.update(components={kq: LITRE * v_ for kq, v_ in comp.items()}, components_unit="L", label=item_label(comp, d, floor),
                           fate=fate_state(d, D, floor))
            items.append(rec)
        keys = [json.dumps(x["key"]) for x in ex]
        res[nm] = dict(state="read", items=items, unmapped=unm, n_items=len(ex), n_mapped=len(items), unique=bool(len(set(keys)) == len(keys)),
                       by_family=_counts(Counter(x["family"] for x in items)), unmapped_by_family=_counts(Counter(_family(x["key"][0]) for x in unm)),
                       by_label=_counts(Counter(str(x.get("label") or (x.get("labels") or {}).get("storage")) for x in items)),
                       by_fate=_counts(Counter(str(x.get("fate")) for x in items)))
    return res


def dense_values_check(ob, arms, Z, cfg):
    """TI (§13-6): the reader's dense differences against M46's at the same canonical samples, values only (no fate, label or decision)."""
    k_mm = 1000.0 / (float(cfg["n_f"]) * float(cfg["seg_w"]) * float(cfg["seg_l"]))
    res = {}
    for nm, lc in (("S_HC", "L_HC"), ("S_QH", "L_QH")):
        x_, y_ = COMPARISONS[lc]
        AX, AY = arms[x_], arms[y_]
        wv, wd, n = 0.0, 0.0, 0
        for x in (ob["C"].get(nm) or {}).get("exceed") or []:
            if x["part"] != "dense":
                continue
            p_, j_ = int(x["id"][0]), int(x["id"][1])
            if (p_, j_) == (0, 0):
                dV = np.zeros(N_ROWS)
            else:
                bx, by = at_sample(AX, AX["M46"], p_, j_, cfg), at_sample(AY, AY["M46"], p_, j_, cfg)
                if bx is None or by is None:
                    wv = np.inf
                    continue
                dV = bx["V"] - by["V"]
            rk = x["row"]
            n += 1
            if x["obs"] == "V_F":
                ref = float(dV[int(rk)]) if isinstance(rk, int) else (float(bx["V"].sum() - by["V"].sum()) if (p_, j_) != (0, 0) else 0.0)
                wv = max(wv, abs(float(x["d"]) - ref))
            else:
                ref = float(dV[int(rk)]) * k_mm if isinstance(rk, int) else float(np.mean(dV)) * k_mm
                wd = max(wd, abs(float(x["d"]) - ref))
        res[nm] = dict(match=bool(n > 0 and wv <= TOL_DENSE_V and wd <= TOL_DEPTH_MM), max_diff_m3=float(wv), max_diff_mm=float(wd), n=n)
    return res


def dense_map(ob, sup, dense_arrays, kidx, cfg):
    """Every dense exceedance of S_HC (L_HC) and S_QH (L_QH): rows, totals and means, with their canonical keys (the parent endpoints
    included). The reader's difference d against M46's at the sample (m³; depth through the registered relation, mm); the in-chunk
    storage label and V's fate."""
    k_mm = 1000.0 / (float(cfg["n_f"]) * float(cfg["seg_w"]) * float(cfg["seg_l"]))
    match = lists_check(ob, sup)
    res = {}
    for nm, lc in (("S_HC", "L_HC"), ("S_QH", "L_QH")):
        ex = [x for x in (ob["C"].get(nm) or {}).get("exceed") or [] if x["part"] == "dense"]
        if not match[nm]:
            res[nm] = dict(state="unread (lists)", n_items=len(ex), n_mapped=0, n_unmapped=len(ex))
            continue
        A_ = dense_arrays.get(lc)
        if A_ is None:
            res[nm] = dict(state=f"unread ({lc} has no dense reading)", n_items=len(ex), n_mapped=0, n_unmapped=len(ex))
            continue
        ki = kidx[lc]
        worst_v, worst_d, unm, recs = 0.0, 0.0, [], []
        kinds, labs, fates = Counter(), Counter(), Counter()
        n_end = 0
        for x in ex:
            p_, j_ = int(x["id"][0]), int(x["id"][1])
            rk = x["row"]
            kind = f"{x['obs']} {'row' if isinstance(rk, int) else rk}"
            if (p_, j_) == (0, 0):
                dv_r, dv_t, lab_r, lab_t, fr, ft = np.zeros(N_ROWS), 0.0, ["below the floor"] * N_ROWS, "below the floor", ["below the floor"] * N_ROWS, "below the floor"
            else:
                i_ = ki.get((p_, j_))
                if i_ is None:
                    unm.append(dict(id=[p_, j_], obs=x["obs"], row=rk, reason="no common sample"))
                    continue
                dv_r, dv_t = A_[f"{lc}_rows_dV"][i_], float(A_[f"{lc}_dV"][i_])
                lab_r, lab_t = A_[f"{lc}_rows_label"][i_], str(A_[f"{lc}_label_tot"][i_])
                fr, ft = A_[f"{lc}_rows_fate_V"][i_], str(A_[f"{lc}_fate_V"][i_])
            if j_ in (0, N_CANON):
                n_end += 1
            if x["obs"] == "V_F":
                ref = float(dv_r[int(rk)]) if isinstance(rk, int) else dv_t
                worst_v = max(worst_v, abs(float(x["d"]) - ref))
            elif x["obs"] == "depth_mm":
                ref = float(dv_r[int(rk)]) * k_mm if isinstance(rk, int) else float(np.mean(dv_r)) * k_mm
                worst_d = max(worst_d, abs(float(x["d"]) - ref))
            else:
                unm.append(dict(id=[p_, j_], obs=x["obs"], row=rk, reason="no dense rule"))
                continue
            lab, fate = (str(lab_r[int(rk)]), str(fr[int(rk)])) if isinstance(rk, int) else (lab_t, ft)
            kinds[kind] += 1
            labs[lab] += 1
            fates[fate] += 1
            recs.append([p_, j_, kind, (int(rk) if isinstance(rk, int) else -1), lab, fate])
        ok = bool(worst_v <= TOL_DENSE_V and worst_d <= TOL_DEPTH_MM)
        res[nm] = dict(state=("read" if ok else "unread (dense values)"), values_match=ok, max_diff_m3=float(worst_v), max_diff_mm=float(worst_d),
                       n_items=len(ex), n_mapped=(len(recs) if ok else 0), n_unmapped=(len(unm) if ok else len(ex)), unmapped=unm[:50],
                       by_kind=_counts(kinds), by_label=_counts(labs), by_fate=_counts(fates), endpoint_items=n_end,
                       fed_share=(fates["fed"] / len(ex) if ex else None))
        res[nm]["_items"] = recs
    return res


# ==== the host inside the chunks, per arm (§2.4, §4.9, §13-10) ================================================================================
def host_paths(arms):
    """Per arm, in the first wetting, the windows and the chunks that end at a named peak: per host step and row the sump pond W, the
    rain, the run-on, the infiltration, the drain and R's soil storage, on the arm's own times (arrays); between C_id and H, W at their
    common host step ends inside a parent chunk."""
    P = populations()
    chunks = sorted(set(P["phases"]["FW"]["chunks"]) | {c_ for v_ in P["windows"].values() for c_ in v_} | {43, 47, 59})
    js, arrs = {}, {}
    for arm, A in arms.items():
        Mt = (A.get("extras") or {}).get("meter")
        if Mt is None:
            js[arm] = dict(state="unread (no meter)")
            continue
        n_steps = []
        for p_ in chunks:
            t_, W_, f_ = [], [], {q: [] for q in ("rain", "runon", "infil", "drain", "soil")}
            for i_ in range(A["m"]):
                k_ = p_ * A["m"] + i_
                pre = f"c{k_:04d}_"
                g = lambda q: np.asarray(Mt[pre + "cls_" + q], float)[:, :N_ROWS]          # noqa: E731
                t_ += list(A["t"][k_] + np.asarray(Mt[pre + "t"], float))
                W_ += list(A["W"][k_][None, :] + np.cumsum(g("dPond_R"), axis=0))
                f_["rain"] += list(g("rain"))
                f_["runon"] += list(g("sx_in") - g("sx_out") + g("sy_in") - g("sy_out") - g("sbnd_out"))
                f_["infil"] += list(g("infil"))
                f_["drain"] += list(-g("src_R"))
                f_["soil"] += list(g("dS_R") + g("dSs_R"))
            arrs[f"host_{arm}_{p_}_t"] = np.array(t_)
            arrs[f"host_{arm}_{p_}_W"] = np.array(W_)
            for q, v_ in f_.items():
                arrs[f"host_{arm}_{p_}_{q}"] = np.array(v_)
            n_steps.append(dict(p=p_, n=len(t_)))
        js[arm] = dict(state="read", chunks=chunks, n_steps=n_steps)
    common = []
    AC, AH = arms["Cid"], arms["H"]
    MC, MH = (AC.get("extras") or {}).get("meter"), (AH.get("extras") or {}).get("meter")
    if MC is not None and MH is not None:
        for p_ in range(N_PARENT):
            tc = AC["t"][p_] + np.asarray(MC[f"c{p_:04d}_t"], float)
            Wc = AC["W"][p_][None, :] + np.cumsum(np.asarray(MC[f"c{p_:04d}_cls_dPond_R"], float)[:, :N_ROWS], axis=0)
            th, Wh = [], []
            for i_ in range(2):
                k_ = 2 * p_ + i_
                th += list(AH["t"][k_] + np.asarray(MH[f"c{k_:04d}_t"], float))
                Wh += list(AH["W"][k_][None, :] + np.cumsum(np.asarray(MH[f"c{k_:04d}_cls_dPond_R"], float)[:, :N_ROWS], axis=0))
            th = np.array(th)
            for s_, tt in enumerate(tc[:-1]):
                hit = np.flatnonzero(np.abs(th - tt) <= TOL_T)
                if hit.size:
                    dW = np.asarray(Wh[int(hit[0])]) - Wc[s_]
                    common.append(dict(p=p_, t_d=float(tt), dW_L=float(LITRE * dW.sum()), dW_row_max_L=float(LITRE * np.abs(dW).max())))
    js["common_C_H"] = dict(n=len(common), at=common)
    return js, arrs


def regime_arm(A):
    M = A.get("M46") or {}
    ch = [c_ for c_ in M.get("chunks") or [] if c_ is not None]
    if not ch:
        return dict(state="unread")
    cap = sum(int(c_["capped"].any(axis=0).sum()) for c_ in ch)
    return dict(state="read", capped_rowchunks=cap, capped_rowsubsteps=sum(int(c_["capped"].sum()) for c_ in ch),
                Ex_cap_m3=float(ch[-1]["Ex_cap"][-1].sum()), Ex_unc_m3=float(ch[-1]["Ex_unc"][-1].sum()), Ex_m3=float(ch[-1]["Ex"][-1].sum()))


def _canon_capped(A, cfg):
    """Per parent, canonical interval (j - 1 -> j) and row: capped if the cap binds on any of the arm's substeps there."""
    M = A["M46"]
    nsub = int(cfg["nsub"][A["arm"]])
    s_, Nf, m = nsub // N_CANON, M["N"], M["m"]
    out = np.zeros((N_PARENT, N_CANON, N_ROWS), bool)
    for p_ in range(N_PARENT):
        for jj in range(N_CANON):
            for ja in range(jj * s_, (jj + 1) * s_):
                i_, l_ = ja // Nf, ja % Nf
                c_ = M["chunks"][p_ * m + i_]
                if c_ is not None:
                    out[p_, jj] |= c_["capped"][l_]
    return out


def regime_summary(AX, AY, cfg):
    try:
        cx, cy = _canon_capped(AX, cfg), _canon_capped(AY, cfg)
    except Exception as err:                                       # noqa: BLE001 -- recorded
        return dict(state=f"unread ({err!r})")
    return dict(state="read", mismatch_n=int((cx != cy).sum()), capped_x_n=int(cx.sum()), capped_y_n=int(cy.sum()),
                n_intervals=int(cx.size))


def reproduction(comps):
    """R: the parent-boundary terms and labels of the five labelled comparisons against W4b2l_L.json's (§3)."""
    p_ = os.path.join(src_l(), "W4b2l_L.json")
    if not os.path.isfile(p_):
        return dict(state="unread (no W4b2l_L.json)", where=[], max_term_diff_L=None)
    with open(p_) as f_:
        WL = json.load(f_)
    where, worst = [], 0.0
    for nm in LABELLED:
        ours, theirs = comps.get(nm) or {}, (WL.get("comparisons") or {}).get(nm) or {}
        if ours.get("state") != theirs.get("state"):
            where.append(dict(comparison=nm, p=None, field="state", ours=ours.get("state"), theirs=theirs.get("state")))
            continue
        tb = {b_["p"]: b_ for b_ in theirs.get("boundaries") or []}
        for b_ in ours.get("boundaries") or []:
            t_ = tb.get(b_["p"])
            if t_ is None:
                where.append(dict(comparison=nm, p=b_["p"], field="boundary", ours=True, theirs=None))
                continue
            for kk in l2._KEYS:
                d = abs(float(b_["tot"][kk]) - float(t_["tot"][kk]))
                worst = max(worst, d)
                if not d <= 1e-12:
                    where.append(dict(comparison=nm, p=b_["p"], field=kk, ours=b_["tot"][kk], theirs=t_["tot"][kk]))
            if l2._norm(b_["labels"]) != l2._norm(t_["labels"]) or l2._norm(b_["rows"]["labels"]) != l2._norm(t_["rows"]["labels"]):
                where.append(dict(comparison=nm, p=b_["p"], field="labels", ours=None, theirs=None))
            for kk, v_ in b_["rows"]["values"].items():
                d = float(np.max(np.abs(np.asarray(v_, float) - np.asarray(t_["rows"]["values"][kk], float))))
                worst = max(worst, d)
                if not d <= 1e-12:
                    where.append(dict(comparison=nm, p=b_["p"], field=f"rows.{kk}", ours=None, theirs=None))
    return dict(state=("reproduces" if not where else "differs"), where=where[:20], n_where=len(where), max_term_diff_L=float(worst))


def carried_fields(sup, L):
    """§11: the events of every arm (the supplement's events_W3), the qualifiers, the residual growth, the restart arm at the half only."""
    ev = sup.get("events_W3") or {}
    return dict(events={a_: ev[a_] for a_ in ARMS if a_ in ev},
                qualifiers=["I_Q: the dry-out limit (parents 74-75)", "T_Q: the tolerance screen at Q only", "the restart arm exists at the half only",
                            "C': M41' unchanged; radial dK/128, host cap rnd(dK/32), network step dK/40, x0.001",
                            "W4b-2v: screened, not qualified", "W4b-2z: the post-failure reader correction",
                            "W4b-2l: registered 'mixed', 'no method-directed step' (not rewritten)"],
                residual=L.get("residual"))


# ==== the output inventory, the clauses and the predictions (§8.3, §13-5, §13-11, §13-13) =====================================================
def inventory_check(L, Z, carried):
    """§8.3, §13-13: every required output present and valid by content. Returns the missing outputs by name."""
    miss = []
    P = populations()
    for a_ in ARMS:
        za = (Z.get("arms") or {}).get(a_)
        if za is None or not all(kk in za for kk in ("z7", "z8", "z9", "z11", "z4", "z5")):
            miss.append(f"Z gates {a_}")
    comps = L.get("comparisons") or {}
    for nm in COMPARISONS:
        c_ = comps.get(nm)
        if c_ is None:
            miss.append(f"comparison {nm}")
            continue
        if c_.get("state") != "read":
            miss.append(f"comparison {nm} ({c_.get('state')})")
            continue
        if len(c_.get("boundaries") or []) != N_PARENT + 1:
            miss.append(f"{nm}: the 81 boundaries")
        if not (c_.get("recomposition") or {}).get("pass_"):
            miss.append(f"{nm}: Z6 recomposition")
        d_ = c_.get("dense") or {}
        if d_.get("state") != "read" or d_.get("n_samples") != N_PARENT * N_CANON + 1 or len(d_.get("chunks") or {}) != N_PARENT:
            miss.append(f"{nm}: the dense reading")
        elif not d_.get("recomposition_m3", np.inf) <= TOL_REC:
            miss.append(f"{nm}: the dense recomposition")
        if nm in LABELLED:
            for wn, chunks in P["windows"].items():
                w_ = (c_.get("windows") or {}).get(wn)
                if w_ is None or w_.get("state") != "read" or len(w_.get("samples") or []) != N_CANON * len(chunks) + 1:
                    miss.append(f"{nm}: window {wn}")
                elif not w_.get("recomposition_m3", np.inf) <= TOL_REC:
                    miss.append(f"{nm}: window {wn} recomposition")
            if "regime_summary" not in c_:
                miss.append(f"{nm}: the regime summary")
            if len(c_.get("increments") or []) != len(P["S"]):
                miss.append(f"{nm}: the increments")
    if len((comps.get("L_QH") or {}).get("fine") or []) != 2 * N_PARENT + 1:
        miss.append("L_QH: H's 161 fine boundaries")
    H = L.get("halves") or {}
    rows = {r_["parent"]: r_ for r_ in H.get("rows") or []}
    if sorted(rows) != list(range(N_PARENT)):
        miss.append("the 80 halves")
    bad = [p_ for p_ in P["CS"] if (rows.get(p_) or {}).get("state") != "read"]
    if bad:
        miss.append(f"the halves of C_S ({len(bad)} unread, first {bad[0]})")
    O = L.get("obs") or {}
    for nm in ("S_HC", "S_QH"):
        o_ = O.get(nm)
        if o_ is None or o_.get("state") != "read":
            miss.append(f"OBS mapping {nm} ({(o_ or {}).get('state')})")
        elif o_["n_mapped"] + len(o_["unmapped"]) != o_["n_items"] or not o_.get("unique"):
            miss.append(f"OBS mapping {nm}: coverage or uniqueness")
    D = L.get("dense_map")
    if D is None:
        miss.append("the dense mapping")
    else:
        for nm in ("S_HC", "S_QH"):
            d_ = D.get(nm)
            if d_ is None or d_.get("state") != "read" or d_["n_mapped"] + d_["n_unmapped"] != d_["n_items"]:
                miss.append(f"the dense mapping {nm} ({(d_ or {}).get('state')})")
    for a_ in ARMS:
        if (L.get("host_paths") or {}).get(a_, {}).get("state") != "read":
            miss.append(f"host paths {a_}")
        if (L.get("regime") or {}).get(a_, {}).get("state") != "read":
            miss.append(f"regime {a_}")
        if a_ not in (carried.get("events") or {}):
            miss.append(f"events {a_}")
    if (L.get("R") or {}).get("state") not in ("reproduces", "differs"):
        miss.append("R")
    if not (L.get("arrays") or {}).get("sha256"):
        miss.append("L's arrays")
    if not L.get("units"):
        miss.append("units")
    return dict(complete=not miss, missing=miss)


def decision_clauses(B, G, Z, L, inv, binding_ok, binding_why):
    P = populations()
    comps = L["comparisons"]
    cl = dict(B=dict(state=("pass" if (B or {}).get("all_pass") else "fail")), G=dict(state=("pass" if (G or {}).get("pass_") else "fail")))
    miss = list(inv["missing"])
    if not binding_ok:
        miss += [f"binding: {w_}" for w_ in binding_why]
    z_ok = bool(Z.get("pass_"))
    if not z_ok:
        miss.append("Z: " + ", ".join(a_ for a_, z_ in Z["arms"].items() if not z_["pass_"]))
    cl["E1"] = dict(state=("pass" if not miss else "fail"), missing=miss)
    cl["E2"] = dict(state=("pass" if Z["arms"]["Cid"]["z4"]["pass_"] and Z["arms"]["H"]["z4"]["pass_"] else "fail"), why=[])

    def bstate(nm, b_):
        return (comps[nm]["boundaries"][b_].get("labels") or {}).get("supply")

    def supply_part(nm, peaks):
        sub, ok = {}, True
        for phn, ph_ in P["phases"].items():
            r_ = share_clause([bstate(nm, b_) for b_ in ph_["boundaries"]], need="timing-led")
            sub[f"supply {phn}"] = r_
        for pk in peaks:
            sub[f"total timing-led at {pk}"] = dict(state=("pass" if bstate(nm, pk) == "timing-led" else "fail"))
        return sub

    def carry_part(nm, fw_capped=True):
        sub = {}
        ch = comps[nm]["dense"]["chunks"]
        for phn, ph_ in P["phases"].items():
            for q in ph_["carriers"]:
                sub[f"{q} carries {phn} (boundaries)"] = share_clause([comps[nm]["boundaries"][b_]["carry"][q]["state"] for b_ in ph_["boundaries"]])
                sub[f"{q} carries {phn} (chunks)"] = share_clause([(ch.get(str(c_)) or {}).get(q) for c_ in ph_["chunks"]])
        if fw_capped:
            sub["FW capped-carried (boundaries)"] = share_clause([comps[nm]["boundaries"][b_]["regime"]["label"] for b_ in P["phases"]["FW"]["boundaries"]],
                                                                 need="capped-carried")
        return sub

    def fold(sub):
        sts = [v_["state"] for v_ in sub.values()]
        st = "fail" if "fail" in sts else ("pass" if all(s_ == "pass" for s_ in sts) else "unread")
        return dict(state=st, why=[kk for kk, v_ in sub.items() if v_["state"] != "pass"], sub=sub)
    rd = lambda nm: comps.get(nm, {}).get("state") == "read" and (comps[nm].get("dense") or {}).get("state") == "read"     # noqa: E731
    cl["E3"] = fold(supply_part("L_HC", (44, 48))) if rd("L_HC") else dict(state="unread", why=["L_HC unread"])
    hr = {r_["parent"]: r_ for r_ in L["halves"]["rows"]}
    sub4 = {f"halves {phn}": share_clause([((hr.get(c_) or {}).get("labels") or {}).get("supply") for c_ in ph_["chunks"]], need="timing-led")
            for phn, ph_ in P["phases"].items()}
    cl["E4"] = fold(sub4)
    cl["E5"] = fold(carry_part("L_HC")) if rd("L_HC") else dict(state="unread", why=["L_HC unread"])
    if rd("L_HC"):
        b44, b48, b60 = (comps["L_HC"]["boundaries"][b_] for b_ in (44, 48, 60))
        sub6 = {f"row 18 fed at {pk}": dict(state=("pass" if bb["row_fates"]["V"][N_ROWS - 1] == "fed" else "fail"),
                                            share=((bb["rows"]["values"]["dV"][N_ROWS - 1] / bb["rows"]["values"]["D"][N_ROWS - 1])
                                                   if bb["rows"]["values"]["D"][N_ROWS - 1] else None)) for pk, bb in ((44, b44), (48, b48))}
        sub6["Out carries at 60"] = dict(state=("pass" if b60["carry"]["Out"]["state"] == "carries" else "fail"), share=b60["carry"]["Out"]["share"])
        cl["E6"] = fold(sub6)
    else:
        cl["E6"] = dict(state="unread", why=["L_HC unread"])
    if rd("L_QH"):
        sub7 = dict(supply_part("L_QH", (60,)), **carry_part("L_QH"))
        sub7["Out carries at 60"] = dict(state=("pass" if comps["L_QH"]["boundaries"][60]["carry"]["Out"]["state"] == "carries" else "fail"))
        cl["E7"] = fold(sub7)
    else:
        cl["E7"] = dict(state="unread", why=["L_QH unread"])
    if rd("L_RC"):
        bad = [b_["p"] for b_ in comps["L_RC"]["boundaries"] if any(abs(b_["tot"][kk]) >= LITRE * B_F for kk in ("dV", "dPend", "dW", "dCap", "dEx", "dOut", "D"))]
        cl["E8"] = dict(state=("pass" if not bad and L["rc_dense_max_L"] < LITRE * B_F else "fail"), why=([f"parents {bad[:5]}"] if bad else []) +
                        ([f"interior samples up to {L['rc_dense_max_L']:.3g} L"] if L["rc_dense_max_L"] >= LITRE * B_F else []),
                        parents_max_L=max(max(abs(b_["tot"][kk]) for kk in ("dV", "dPend", "dW", "dCap", "dEx", "dOut", "D")) for b_ in comps["L_RC"]["boundaries"]),
                        samples_max_L=L["rc_dense_max_L"])
    else:
        cl["E8"] = dict(state="unread", why=["L_RC unread"])
    return cl


NOVELTY = dict(P1="a reproduction", P2="a reproduction", P3="a reproduction", P4="new (u > 0 informed by W4b-2l's P7)",
               P5="boundaries informed; chunk shares new; capped share informed (F4)", P6="informed at 44 and 48; the rest new",
               P7="informed at 60; the rest new", P8="informed", P9="the supply a reproduction; the carry shares new",
               P10="the parents a reproduction; the samples new", P11="follows", P12="new", P13="the signs informed by the review's chunk fates")


def score_predictions(Z, L, cl, dec):
    """§13-11: each prediction by its clauses; a clause whose gate or population is unread is unscored."""
    hm = lambda ok: "hit" if ok else "miss"                        # noqa: E731
    S = {}
    c1 = {}
    for a_, za in Z["arms"].items():
        c1[f"Z0-Z3 {a_}"] = hm(all(g_["pass_"] for g_ in za["gates"].values()))
        c1[f"Z5 {a_}"] = hm(za["z5"]["pass_"])
        c1[f"Z7 {a_}"] = hm(za["z7"]["pass_"])
        c1[f"Z8 {a_}"] = hm(za["z8"]["pass_"])
        c1[f"Z9 {a_}"] = hm(za["z9"]["pass_"])
        c1[f"Z11 {a_}"] = hm(za["z11"]["pass_"])
        why4 = " ".join(za["z4"].get("why") or [])
        c1[f"Z4 scale {a_}"] = hm("scale index" not in why4)
        c1[f"Z4 cap {a_}"] = hm("binding capacity cap" not in why4)
        c1[f"Z4 capture-against-W {a_}"] = hm(za["z4"].get("capture_vs_W") is not None and za["z4"]["capture_vs_W"] <= TOL_CHUNK)
        c1[f"Z4 Sh {a_}"] = hm(za["z4"].get("sh_max") is not None and za["z4"]["sh_max"] <= TOL_CHUNK)
    for nm, pc in Z["pairs"].items():
        c1[f"Z3c {nm}"] = hm(pc["pass_"])
        c1[f"Z6 {nm}"] = hm(bool(((L["comparisons"].get(nm) or {}).get("recomposition") or {}).get("pass_")))
    st = {r_["parent"]: r_["state"] for r_ in L["halves"]["rows"]}
    c1["Z10 the 74 even halves"] = hm(sum(1 for s_ in st.values() if s_ == "read") == 74)
    c1["Z10 the six odd halves unread"] = hm([p_ for p_, s_ in st.items() if s_.startswith("unread (odd")] == [74, 75, 76, 77, 78, 79])
    S["P1"] = c1
    R = L["R"]
    S["P2"] = {f"R {nm}": hm(not any(w_["comparison"] == nm for w_ in R.get("where") or [])) for nm in LABELLED} if R["state"] != "unread" else \
        {f"R {nm}": "unscored" for nm in LABELLED}

    def from_clause(kk, names=None):
        c_ = cl[kk]
        if c_["state"] == "unread" or "sub" not in c_:
            return {kk: "unscored"}
        return {nm: ("unscored" if v_["state"] not in ("pass", "fail") else hm(v_["state"] == "pass")) for nm, v_ in c_["sub"].items()
                if names is None or any(s_ in nm for s_ in names)}
    zok = lambda *arms: all(Z["arms"][a_]["pass_"] for a_ in arms)                # noqa: E731
    S["P3"] = from_clause("E3") if zok("Cid", "H") else {"E3": "unscored"}
    S["P4"] = from_clause("E4") if zok("H", "Rh") else {"E4": "unscored"}
    S["P5"] = from_clause("E5", ["FW"]) if zok("Cid", "H") else {"E5 FW": "unscored"}
    S["P6"] = from_clause("E5", ["filling"]) if zok("Cid", "H") else {"E5 filling": "unscored"}
    S["P7"] = from_clause("E5", ["outlet"]) if zok("Cid", "H") else {"E5 outlet": "unscored"}
    S["P8"] = from_clause("E6") if zok("Cid", "H") else {"E6": "unscored"}
    S["P9"] = from_clause("E7") if zok("H", "Q") else {"E7": "unscored"}
    S["P10"] = {"E8": ("unscored" if cl["E8"]["state"] == "unread" else hm(cl["E8"]["state"] == "pass"))} if zok("Cid", "Rh") else {"E8": "unscored"}
    S["P11"] = {"the decision reads 'supported'": hm(dec["row"] == "supported")}
    o_ = (L.get("obs") or {}).get("S_HC") or {}
    if o_.get("state") == "read" and Z["arms"]["Cid"]["z9"]["families"]["P"]["pass_"] and Z["arms"]["H"]["z9"]["families"]["P"]["pass_"]:
        pi = [x for x in o_["items"] if x["family"] == "P" and x.get("label") != "below the floor"]
        k_ = sum(1 for x in pi if x.get("label") in ("exchange-carried", "outlet-carried", "routing-carried"))
        S["P12"] = {"the P share": ("unscored" if not pi else hm(3 * k_ >= 2 * len(pi)))}
    else:
        S["P12"] = {"the P share": "unscored"}
    dm = (L.get("dense_map") or {}).get("S_HC") or {}
    S["P13"] = {"the dense fed share": ("unscored" if dm.get("state") != "read" or dm.get("fed_share") is None else hm(3 * dm["fed_share"] >= 2))}
    out = {}
    for kk, cls_ in S.items():
        sts = list(cls_.values())
        state = "miss" if "miss" in sts else ("hit" if sts and all(s_ == "hit" for s_ in sts) else "unscored")
        out[kk] = dict(state=state, clauses=cls_, novelty=NOVELTY[kk])
    return out


# ==== the units of every numeric field (§13-13, T22) ========================================================================================
UNITS = {
    'D': 'L (litres)',
    'c': 'L (litres)',
    'dV': 'L (litres)',
    'e': 'L (litres)',
    'o': 'L (litres)',
    'l': 'L (litres)',
    'u': 'L (litres)',
    'D_L': 'L (litres)',
    'dV_L': 'L (litres)',
    'e_L': 'L (litres)',
    'o_L': 'L (litres)',
    'dcap_L': 'L (litres)',
    'dunc_L': 'L (litres)',
    'dCap_L': 'L (litres)',
    'mdPend_L': 'L (litres)',
    'dW_L': 'L (litres)',
    'dW_row_max_L': 'L (litres)',
    'max_abs_L': 'L (litres)',
    'rows_dV_L': 'L (litres)',
    'rows_ddel_L': 'L (litres)',
    'rows_e_L': 'L (litres)',
    'rows_l_L': 'L (litres)',
    'rows_dcap_L': 'L (litres)',
    'rows_dunc_L': 'L (litres)',
    'u_L': 'L (litres)',
    'c_L': 'L (litres)',
    'H_L': 'L (litres)',
    'R_L': 'L (litres)',
    'abs_L': 'L (litres)',
    'signed_L': 'L (litres)',
    'parents_max_L': 'L (litres)',
    'samples_max_L': 'L (litres)',
    'rc_dense_max_L': 'L (litres)',
    'max_term_diff_L': 'L (litres)',
    'floor_L': 'L (litres)',
    'max': 'L (litres)',
    'Pend': 'L (litres)',
    'V': 'L (litres)',
    'W': 'L (litres)',
    'aO': 'L (litres)',
    'aR': 'L (litres)',
    'aRes': 'L (litres)',
    'aS': 'L (litres)',
    'aSh': 'L (litres)',
    'dCap': 'L (litres)',
    'dDel': 'L (litres)',
    'dEx': 'L (litres)',
    'dOut': 'L (litres)',
    'dPend': 'L (litres)',
    'dRain': 'L (litres)',
    'dResabs': 'L (litres)',
    'dSS': 'L (litres)',
    'dW': 'L (litres)',
    'rec_D': 'L (litres)',
    'rec_V': 'L (litres)',
    'rec_c': 'L (litres)',
    'uP': 'L (litres)',
    'uW': 'L (litres)',
    'sump_soil': 'L (litres)',
    'rec': 'L (litres)',
    'ours': 'L (litres)',
    'theirs': 'L (litres)',
    'arrival': 'L (litres)',
    'cell': 'L (litres)',
    'exchange': 'L (litres)',
    'outlet': 'L (litres)',
    'routing': 'L (litres)',
    'contact': 'L (litres)',
    'host': 'L (litres)',
    'Ex_cap_m3': 'm3',
    'Ex_m3': 'm3',
    'Ex_unc_m3': 'm3',
    'max_diff_m3': 'm3',
    'recomposition_m3': 'm3',
    'V_m3': 'm3',
    'D_m3': 'm3',
    'c_m3': 'm3',
    'rows_m3': 'm3',
    'capped_rowchunks': 'count',
    'capped_rowsubsteps': 'count',
    'capped_x_n': 'count',
    'capped_y_n': 'count',
    'endpoint_items': 'count',
    'k': 'count',
    'mismatch_n': 'count',
    'n': 'count',
    'n_intervals': 'count',
    'n_items': 'count',
    'n_mapped': 'count',
    'n_missing': 'count',
    'n_read': 'count',
    'n_samples': 'count',
    'n_unmapped': 'count',
    'n_where': 'count',
    'regime_capped_n': 'count',
    'n_why': 'count',
    'p': 'index (a parent boundary or chunk, a canonical sample [p, j], a row)',
    'parent': 'index (a parent boundary or chunk, a canonical sample [p, j], a row)',
    'j': 'index (a parent boundary or chunk, a canonical sample [p, j], a row)',
    'row': 'index (a parent boundary or chunk, a canonical sample [p, j], a row)',
    'chunks': 'index (a parent boundary or chunk, a canonical sample [p, j], a row)',
    'samples': 'index (a parent boundary or chunk, a canonical sample [p, j], a row)',
    'at': 'index (a parent boundary or chunk, a canonical sample [p, j], a row)',
    'opposed_V': 'index (a parent boundary or chunk, a canonical sample [p, j], a row)',
    'ex_share': 'ratio (dimensionless)',
    'out_share': 'ratio (dimensionless)',
    'retained': 'ratio (dimensionless)',
    'share': 'ratio (dimensionless)',
    'fed_share': 'ratio (dimensionless)',
    'increments_flat_share': 'ratio (dimensionless)',
    'satur_max': 'ratio (dimensionless)',
    'satur_sump_max': 'ratio (dimensionless)',
    'below the floor': 'count (an entry of a count map keyed by its label)',
    'carries': 'count (an entry of a count map keyed by its label)',
    'fed': 'count (an entry of a count map keyed by its label)',
    'fed (share below 1/3)': 'count (an entry of a count map keyed by its label)',
    'opposed': 'count (an entry of a count map keyed by its label)',
    'undefined (supply below the floor)': 'count (an entry of a count map keyed by its label)',
    'undefined': 'count (an entry of a count map keyed by its label)',
    'mixed': 'count (an entry of a count map keyed by its label)',
    'timing-led': 'count (an entry of a count map keyed by its label)',
    'arrival-led': 'count (an entry of a count map keyed by its label)',
    'routing-led': 'count (an entry of a count map keyed by its label)',
    'supply flat': 'count (an entry of a count map keyed by its label)',
    'capped-carried': 'count (an entry of a count map keyed by its label)',
    'uncapped-carried': 'count (an entry of a count map keyed by its label)',
    'supply-carried': 'count (an entry of a count map keyed by its label)',
    'exchange-carried': 'count (an entry of a count map keyed by its label)',
    'outlet-carried': 'count (an entry of a count map keyed by its label)',
    'routing-carried': 'count (an entry of a count map keyed by its label)',
    'arrival-carried': 'count (an entry of a count map keyed by its label)',
    'cell-storage-carried': 'count (an entry of a count map keyed by its label)',
    'contact-carried': 'count (an entry of a count map keyed by its label)',
    'host-carried': 'count (an entry of a count map keyed by its label)',
    'timing-carried': 'count (an entry of a count map keyed by its label)',
    'None': 'count (an entry of a count map keyed by its label)',
    'P': 'count (an entry of a count map keyed by its label)',
    'V_F': 'count (an entry of a count map keyed by its label)',
    'depth_mm': 'count (an entry of a count map keyed by its label)',
    'ii': 'count (an entry of a count map keyed by its label)',
    'iii': 'count (an entry of a count map keyed by its label)',
    'iv': 'count (an entry of a count map keyed by its label)',
    'X_c': 'count (an entry of a count map keyed by its label)',
    'V_F row': 'count (an entry of a count map keyed by its label)',
    'V_F total': 'count (an entry of a count map keyed by its label)',
    'depth_mm row': 'count (an entry of a count map keyed by its label)',
    'depth_mm mean': 'count (an entry of a count map keyed by its label)',
    'unread (samples)': 'count (an entry of a count map keyed by its label)',
    'd': "the item's own unit (d_unit: m3 or mm)",
    'b': "the item's own unit (an OBS item: b_unit, m3 or mm); d (an event's budget, in the carried events)",
    'max_diff_mm': 'mm',
    'max_mm': 'mm',
    't': 'd',
    't_d': 'd',
    't_h': 'd',
    't_h_d': 'd',
    'offset_max_d': 'd',
    'units_us': 'µd (1e-6 d)',
    'wall_s': 's',
    'assertion_pids': 'index (process ids)',
    'cpu_count': 'count',
    'attempt': 'index (the attempt number, §12-3)',
    't_base': 'd (an event time, difference, sampling interval or bracket bound, from the supplement\'s events_W3)',
    't_arm': 'd (an event time, difference, sampling interval or bracket bound, from the supplement\'s events_W3)',
    'diff': 'd (an event time, difference, sampling interval or bracket bound, from the supplement\'s events_W3)',
    'dt_arm': 'd (an event time, difference, sampling interval or bracket bound, from the supplement\'s events_W3)',
    'dt_base': 'd (an event time, difference, sampling interval or bracket bound, from the supplement\'s events_W3)',
    'lo': 'd (an event time, difference, sampling interval or bracket bound, from the supplement\'s events_W3)',
    'hi': 'd (an event time, difference, sampling interval or bracket bound, from the supplement\'s events_W3)',
    'width': 'd (an event time, difference, sampling interval or bracket bound, from the supplement\'s events_W3)',
}


def _units_check(rec, units):
    """Every numeric field (a number or a list of numbers) under a key carries a unit (prereg header; §8.1)."""
    missing = set()

    def num(v_):
        if isinstance(v_, bool) or v_ is None:
            return False
        if isinstance(v_, (int, float, np.integer, np.floating)):
            return True
        return isinstance(v_, (list, tuple)) and bool(v_) and all(num(e_) for e_ in v_)

    def walk(x):
        if isinstance(x, dict):
            for kk, v_ in x.items():
                if num(v_):
                    if kk not in units:
                        missing.add(kk)
                else:
                    walk(v_)
        elif isinstance(x, (list, tuple)):
            for v_ in x:
                walk(v_)
    walk({kk: v_ for kk, v_ in rec.items() if kk != "units"})
    return sorted(missing)


# ==== provenance and the read check ===========================================================================================================
def provenance(argv=None):
    return dict(git_head=_git("rev-parse", "HEAD"), driver_sha256=_sha(os.path.abspath(__file__)), argv=list(argv if argv is not None else sys.argv),
                python=sys.version.split()[0], numpy=np.__version__)


def _check_reads(rec_, B, out, stage):
    """§1: a stage refuses an archive file that is not in B's inventory (its own generated records excepted)."""
    inv = set(((B or {}).get("discovery") or {}).get("archive") or {})
    root_ = os.path.abspath(ROOT) + os.sep
    out_ = os.path.abspath(out) + os.sep
    bad = sorted(p_ for p_ in rec_.seen if p_.startswith(root_) and p_ not in inv
                 and not (p_.startswith(out_) and GENERATED.match(os.path.basename(p_))))
    if bad:
        raise Refuse(f"{stage} refuses: {len(bad)} archive files not in B's inventory (first {bad[0]})")


def _verify_frozen():
    why = []
    for rel, sha in FROZEN_ARCHIVE.items():
        p_ = os.path.join(ROOT, rel)
        now = _sha(p_) if os.path.isfile(p_) else None
        if now != sha:
            why.append(f"frozen hash: {rel} is {now}, not {sha}")
    for rel, sha in FROZEN_REPO.items():
        p_ = os.path.join(REPO, rel)
        now = _sha(p_) if os.path.isfile(p_) else None
        if now != sha:
            why.append(f"frozen hash: {rel} is {now}, not {sha}")
    return why


def _require(out, key, stage, need_pass=None):
    R = _load(out, key)
    if R is None:
        raise Refuse(f"{stage} refuses: {STAGE_JSON[key]} has not been written")
    if need_pass and not R.get(need_pass):
        raise Refuse(f"{stage} refuses: {STAGE_JSON[key]} did not pass")
    return R, _sha(_path(out, key))


def _verify_B(B, stage):
    why = []
    for f_, s_ in ((B.get("closure") or {}).get("sha") or {}).items():
        now = _sha(f_) if os.path.isfile(f_) else None
        if now != s_:
            why.append(f"the closure file {f_} changed since B")
    head = _git("rev-parse", "HEAD")
    if head != (B.get("provenance") or {}).get("git_head"):
        why.append(f"git HEAD {head} differs from B's {(B.get('provenance') or {}).get('git_head')}")
    if why:
        raise Refuse(f"{stage} refuses: {why[:2]}")


def _cross(rec_, key, out, consumed_key):
    """The digest of `consumed_key` that `rec_` recorded against the current file."""
    want = (rec_.get("consumed") or {}).get(STAGE_JSON[consumed_key])
    now = _sha(_path(out, consumed_key)) if os.path.exists(_path(out, consumed_key)) else None
    return want == now, f"{STAGE_JSON[key]} recorded {STAGE_JSON[consumed_key]} {str(want)[:12]}, the file is {str(now)[:12]}"


# ==== the discovery (§1, §13-7) ===============================================================================================================
def _repo_modules():
    root_ = os.path.abspath(REPO) + os.sep
    venv = os.path.join(os.path.abspath(REPO), ".venv") + os.sep
    fs = set()
    for mod in list(sys.modules.values()):
        f_ = getattr(mod, "__file__", None)
        if f_:
            f_ = os.path.abspath(f_)
            if f_.startswith(root_) and not f_.startswith(venv) and f_.endswith(".py"):
                fs.add(f_)
    return sorted(fs)


def discover(src, probe=None, probe_only=False):
    """The dry read of every reader path of G, Z, L and S under the read hook: the configuration, the arms (the coupled files, the
    checkpoints, the retained records, M43, the meters, the pieces meter, the piece-0 outputs, E), W4b-2u's comparison reader, the
    supplement and the W4b-2l records. Returns every opened file under the root with its sha256 and size, the full list of opened
    files, the repository modules loaded, and the errors."""
    errors = []
    with recording() as rec:
        for m_ in probe or []:
            __import__(m_)
        if not probe_only:
            try:
                cfg = config()
                arms = load(src, cfg)
                for a_, A in arms.items():
                    if A.get("extras", {}).get("problems"):
                        errors.append(f"{a_}: {A['extras']['problems'][:2]}")
            except Exception as err:                               # noqa: BLE001 -- recorded: B fails
                errors.append(f"load: {err!r}")
            try:
                obs_lists(src)
            except Exception as err:                               # noqa: BLE001
                errors.append(f"the comparison reader: {err!r}")
            for rel in FROZEN_ARCHIVE:
                p_ = os.path.join(ROOT, rel)
                try:
                    with open(p_, "rb") as f_:
                        f_.read()
                except OSError as err:
                    errors.append(f"{rel}: {err!r}")
    seen = sorted(rec.seen)
    root_ = os.path.abspath(ROOT) + os.sep
    archive = {}
    for p_ in seen:
        if p_.startswith(root_):
            archive[p_] = dict(sha256=(_sha(p_) if os.path.isfile(p_) else None), size=(os.path.getsize(p_) if os.path.isfile(p_) else None))
    return dict(archive=archive, seen=seen, modules=_repo_modules(), errors=errors, at=_now(), root=os.path.abspath(ROOT))


def make_B_record(out, tests, closure_files, discovery, log=print, closure_check=None, start=None, power_rec=None, deviation=None):
    """Stage B's record (the stage-path tests call it with a toy test result; stage B calls it with its closure guard and git check)."""
    clos = sorted(set(os.path.abspath(f_) for f_ in closure_files) | set(discovery.get("modules") or []))
    cls = classify_opened(discovery.get("seen") or [], ROOT, clos)
    shas = {f_: (_sha(f_) if os.path.isfile(f_) else None) for f_ in clos}
    cc = closure_check if closure_check is not None else dict(pass_=None, note="not checked: written outside stage B")
    why = []
    if not (tests or {}).get("all_pass"):
        why.append("the tests did not all pass")
    if cc.get("pass_") is False:
        why.append(f"the closure changed or is not clean: {cc.get('changed') or cc.get('dirty')}")
    if not cls["pass_"]:
        why.append(f"files opened outside the classes: {(cls['other'] + cls['repo_not_in_closure'])[:3]}")
    if discovery.get("errors"):
        why.append(f"the discovery's errors: {discovery['errors'][:2]}")
    rec = dict(prereg=PREREG, stage="B", attempt=ATTEMPT, tests=tests, closure=dict(files=clos, sha=shas, check=cc), discovery=dict(archive=discovery["archive"],
               classes={kk: v_ for kk, v_ in cls.items() if kk != "archive"}, modules=discovery.get("modules"), errors=discovery.get("errors"),
               root=discovery.get("root"), seen_n=len(discovery.get("seen") or [])),
               all_pass=not why, why=why, provenance=provenance(), start=start or _now(), end=_now(), power=power_rec, deviation=deviation,
               outcome="complete")
    _save(out, "B", rec)
    log(f"  B: all pass {rec['all_pass']}; {len(clos)} closure files; {len(discovery['archive'])} archive inputs; {why[:2]}")
    return rec


# ==== the stages =================================================================================================================================
def stage_B(out, src, log=print, rec=None, start=None, power_rec=None, deviation=None):
    import xml.etree.ElementTree as ET
    _refuse_existing(out, "B")
    os.makedirs(out, exist_ok=True)
    dj = os.path.join(out, "W4b2p_B_discovery.json")
    if os.path.exists(dj):
        raise Refuse(f"{dj} exists")
    env = dict(os.environ, W4B2P_DISCOVER="1")
    t0 = time.perf_counter()
    p_ = subprocess.run([sys.executable, os.path.abspath(__file__), "--discover", dj, "--src", src], cwd=REPO, env=env, capture_output=True, text=True)
    if p_.returncode != 0 or not os.path.exists(dj):
        raise Fail(f"B: the cold discovery failed (rc {p_.returncode}): {p_.stderr[-1500:]}")
    with open(dj) as f_:
        D = json.load(f_)
    log(f"  B discovery: {len(D['archive'])} archive files, {len(D['modules'])} modules, {time.perf_counter() - t0:.0f} s")
    closure = sorted(set(D["modules"]) | {os.path.join(REPO, "network", t_) for t_ in TESTS} | {os.path.join(REPO, t_) for t_ in TEST_HELPERS}
                     | {os.path.join(REPO, d_) for d_ in DOCS})
    xml = os.path.join(out, "W4b2p_B_tests_junit.xml")

    def run_tests():
        r_ = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}"] + list(TESTS),
                            cwd=os.path.join(REPO, "network"), capture_output=True, text=True)
        return dict(returncode=r_.returncode, tail=r_.stdout.splitlines()[-3:])
    g = closure_guard(closure, run_tests)
    cases = {}
    for tc in ET.parse(xml).getroot().iter("testcase"):
        s_ = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
        cases[f"{tc.get('classname')}::{tc.get('name')}"] = s_
    counts = {x: sum(1 for w_ in cases.values() if w_ == x) for x in ("passed", "failed", "skipped")}
    ok = bool(g["result"]["returncode"] == 0 and counts["failed"] == 0 and counts["skipped"] == 0 and cases)
    rel = [os.path.relpath(f_, REPO) for f_ in closure]
    dirty = [x for x in _git("status", "--porcelain", "--", *rel).splitlines() if x.strip()]
    cc = dict(pass_=bool(g["pass_"] and not dirty), changed=g["changed"], dirty=dirty)
    log(f"  B tests: {counts}; closure unchanged {g['pass_']}, clean {not dirty}; {time.perf_counter() - t0:.0f} s")
    B = make_B_record(out, dict(all_pass=ok, counts=counts, cases=cases, returncode=g["result"]["returncode"], tail=g["result"]["tail"]), closure, D,
                      log=log, closure_check=cc, start=start, power_rec=power_rec, deviation=deviation)
    if not B["all_pass"]:
        raise Fail(f"B failed: {B['why'][:2]}")


def stage_G(out, src, log=print, rec=None, start=None, power_rec=None, deviation=None):
    _refuse_existing(out, "G")
    B, shB = _require(out, "B", "G", "all_pass")
    _verify_B(B, "G")
    why = list(_verify_frozen())
    sup = None
    try:
        with open(os.path.join(src, "W4b2u_review.json")) as f_:
            sup = json.load(f_)
    except Exception as err:                                       # noqa: BLE001
        why.append(f"the supplement is unreadable: {err!r}")
    hist_inv, dig_ok = {}, {}
    if sup is not None:
        if (sup.get("decision") or {}).get("complete") is not True:
            why.append("the supplement's decision is not complete")
        bad = sorted(kk for kk, v_ in (sup.get("eligibility") or {}).items() if v_ is not True)
        if bad or not sup.get("eligibility"):
            why.append(f"the supplement's eligibility records are not all current: {bad}")
        if sup.get("audits"):
            why.append(f"the supplement has open audits: {sup['audits'][:3]}")
        files = (sup.get("binding") or {}).get("files") or {}
        with paused():
            iv = u.inventory_verify(files)
        if not iv["pass_"]:
            why.append(f"the supplement's producer inventory: {iv['why'][:2]}")
        hist_inv = {os.path.abspath(k_): v_ for k_, v_ in (files.get("files") or {}).items()}
        for dname, dg in ((sup.get("binding") or {}).get("digests") or {}).items():
            d_ = os.path.abspath(os.path.join(src, dname))
            with paused():
                now = u.dir_digest(d_)
            ok = (now.get("sha256"), now.get("n"), now.get("bytes")) == (dg.get("sha256"), dg.get("n"), dg.get("bytes"))
            dig_ok[d_] = ok
            if not ok:
                why.append(f"the directory digest of {dname} changed")
    B5 = None
    try:
        with open(os.path.join(src, "W4b2u_B5.json")) as f_:
            B5 = json.load(f_)
    except Exception as err:                                       # noqa: BLE001
        why.append(f"W4b2u_B5.json is unreadable: {err!r}")
    if B5 is not None and B5.get("all_pass") is not True:
        why.append("W4b2u B5 did not pass")
    comp = {os.path.abspath(k_): v_ for k_, v_ in (((B5 or {}).get("manifest") or {}).get("comparators") or {}).items()}
    frozen = {os.path.abspath(os.path.join(ROOT, r_)): s_ for r_, s_ in FROZEN_ARCHIVE.items()}
    by, at_g, now_all = Counter(), [], {}
    for p_, x in sorted(((B.get("discovery") or {}).get("archive") or {}).items()):
        lk = _symlink_in_path(p_)
        if lk:
            why.append(f"a symbolic link in the path of {p_} ({lk})")
        if x.get("sha256") is None:
            why.append(f"a missing hash at B: {p_}")
            continue
        now = _sha(p_) if os.path.isfile(p_) else None
        now_all[p_] = now
        if now is None:
            why.append(f"a missing file: {p_}")
            continue
        if now != x["sha256"]:
            why.append(f"changed since B: {p_}")
        if p_ in frozen:
            by["frozen"] += 1
        elif p_ in hist_inv:
            by["supplement inventory"] += 1
            if now != hist_inv[p_]:
                why.append(f"differs from its historical hash (the supplement's inventory): {p_}")
        elif any(p_.startswith(d_ + os.sep) for d_ in dig_ok):
            by["directory digest"] += 1
        elif p_ in comp:
            by["B5 manifest"] += 1
            if now != comp[p_]:
                why.append(f"differs from its historical hash (B5's manifest): {p_}")
        else:
            at_g.append(p_)
    G = dict(prereg=PREREG, stage="G", attempt=ATTEMPT, pass_=not why, why=why[:40], n_why=len(why), hashes=now_all, historical=_counts(by), bound_at_G_only=at_g,
             consumed={STAGE_JSON["B"]: shB}, provenance=provenance(), start=start or _now(), end=_now(), power=power_rec, outcome="complete")
    _check_reads(rec, B, out, "G")
    _save(out, "G", G)
    log(f"  G: pass {G['pass_']}; {len(now_all)} inputs {dict(by)}; {len(at_g)} bound at G only; {why[:2]}")
    if not G["pass_"]:
        raise Fail(f"G fails: {why[:3]}")


def _require_chain(out, stage, keys):
    """The predecessor records, their pass flags and their digests, and the digests each recorded of the earlier ones."""
    got, sha = {}, {}
    for kk in keys:
        got[kk], sha[kk] = _require(out, kk, stage, dict(B="all_pass", G="pass_").get(kk))
    for kk in keys:
        for jj in keys:
            if jj != kk and STAGE_JSON[jj] in (got[kk].get("consumed") or {}):
                ok, msg = _cross(got[kk], kk, out, jj)
                if not ok:
                    raise Refuse(f"{stage} refuses: {msg}")
    _verify_B(got["B"], stage)
    fz = _verify_frozen()
    if fz:
        raise Refuse(f"{stage} refuses: {fz[:2]}")
    return got, sha


def _z_record(Z):
    return dict(arms=Z["arms"], pairs=Z["pairs"], halves=Z["halves"], pass_=Z["pass_"])


def stage_Z(out, src, log=print, rec=None, start=None, power_rec=None, deviation=None):
    _refuse_existing(out, "Z")
    got, sha = _require_chain(out, "Z", ("B", "G"))
    cfg = config()
    arms = load(src, cfg)
    Z = gates(arms, cfg, src)
    R_ = dict(prereg=PREREG, stage="Z", attempt=ATTEMPT, **_z_record(Z), consumed={STAGE_JSON[k_]: v_ for k_, v_ in sha.items()}, provenance=provenance(),
              start=start or _now(), end=_now(), power=power_rec, outcome="complete")
    _check_reads(rec, got["B"], out, "Z")
    _save(out, "Z", R_)
    log(f"  Z: pass {Z['pass_']}; " + "; ".join(f"{a_} {'pass' if z_['pass_'] else z_['why'][:1]}" for a_, z_ in Z["arms"].items())
        + f"; halves read {Z['halves']['n_read']}")


def stage_L(out, src, log=print, rec=None, start=None, power_rec=None, deviation=None):
    _refuse_existing(out, "L")
    if os.path.exists(os.path.join(out, ARRAYS)):
        raise Refuse(f"{ARRAYS} exists")
    got, sha = _require_chain(out, "L", ("B", "G", "Z"))
    t0 = time.perf_counter()
    cfg = config()
    arms = load(src, cfg)
    Z = gates(arms, cfg, src)
    if json.dumps(_z_record(Z), default=_jd, sort_keys=True) != json.dumps({kk: got["Z"][kk] for kk in ("arms", "pairs", "halves", "pass_")}, sort_keys=True):
        raise Refuse("L refuses: the gates recomputed in L differ from Z's record")
    halves_rows = [half_reading(r_) for r_ in Z["halves_full"]]
    comps, arrays, kidxs = {}, {}, {}
    for nm, (x_, y_) in COMPARISONS.items():
        AX, AY = arms[x_], arms[y_]
        c_ = l2.read_comparison(nm, AX, AY, AX["Zbase"], AY["Zbase"], Z["pairs"][nm], cfg)
        if c_["state"] == "read":
            c_["windows_parent"] = c_.pop("windows")
            c_["recomposition"] = {(kk if kk == "pass_" else f"{kk}_m3"): v_ for kk, v_ in c_["recomposition"].items()}
            for b_ in c_["boundaries"]:
                iX, iY = b_["p"] * AX["m"], b_["p"] * AY["m"]
                T = l2.terms(l2.book(AX, iX), l2.book(AY, iY))
                boundary_extras(b_, T, AX["M46"], AY["M46"], iX, iY)
            if Z["arms"][x_]["z7"]["pass_"] and Z["arms"][y_]["z7"]["pass_"]:
                part, arr, kidx = dense_reading(nm, AX, AY, cfg)
                c_["dense"] = part
                arrays.update(arr)
                kidxs[nm] = kidx
                if nm in LABELLED:
                    c_["windows"] = windows_reading(nm, c_, arrays, kidx, half_rows=(halves_rows if nm == "L_HR" else None),
                                                    fine=c_.get("fine"))
                    c_["regime_summary"] = regime_summary(AX, AY, cfg)
            else:
                c_["dense"] = dict(state="incomplete (Z7)")
        comps[nm] = c_
        log(f"  L {nm}: {c_['state']}; dense {(c_.get('dense') or {}).get('state')}; {time.perf_counter() - t0:.0f} s")
    ob = obs_lists(src)
    with open(os.path.join(src, "W4b2u_review.json")) as f_:
        sup = json.load(f_)
    dep = l2.depth_check(ob)
    om = obs_map(ob, sup, comps, arms, cfg, dep["pass_"])
    dm = dense_map(ob, sup, {nm: arrays for nm in kidxs}, kidxs, cfg)
    for nm in ("S_HC", "S_QH"):
        recs = (dm.get(nm) or {}).pop("_items", [])
        if recs:
            arrays[f"dense_map_{nm}"] = np.array([[str(x) for x in r_] for r_ in recs], dtype="U40")
    hp, harr = host_paths(arms)
    arrays.update(harr)
    rc = arrays.get("L_RC_keys")
    if rc is not None:
        inner = (rc[:, 1] >= 1) & (rc[:, 1] <= N_CANON - 1)
        rcm = max(float(np.abs(arrays[f"L_RC_{q}"][inner]).max()) for q in ("dV", "D", "e", "o")) if inner.any() else np.inf
    else:
        rcm = np.inf
    residual = {a_: dict(signed_L=[float(LITRE * arms[a_]["host"]["Res"][p_ * arms[a_]["m"]]) for p_ in range(N_PARENT + 1)],
                         abs_L=[float(LITRE * arms[a_]["host"]["Resabs"][p_ * arms[a_]["m"]]) for p_ in range(N_PARENT + 1)]) for a_ in ARMS}
    ap = os.path.join(out, ARRAYS)
    L = dict(prereg=PREREG, stage="L", attempt=ATTEMPT, comparisons=comps, halves=dict(rows=halves_rows, n_read=sum(1 for r_ in halves_rows if r_["state"] == "read")),
             obs=om, depth=dep, dense_map=dm, host_paths=hp, regime={a_: regime_arm(arms[a_]) for a_ in ARMS}, R=reproduction(comps),
             residual=residual, rc_dense_max_L=float(LITRE * rcm), arrays=dict(path=ARRAYS, sha256=None, n=len(arrays)),
             unavailable=["W at common times inside a chunk on L_HC, L_QH, L_RC and L_QC (each arm's host steps differ)",
                          "the supply split u/c inside a chunk, except at L_HR's halves", "the host state between host step ends",
                          "the host's exchange source is uniform in a chunk; where the cap binds the network's is not (they agree at the chunk end)"],
             consumed={STAGE_JSON[k_]: v_ for k_, v_ in sha.items()}, provenance=provenance(), start=start or _now(), end=_now(), power=power_rec,
             outcome="complete", wall_s=time.perf_counter() - t0)
    L["units"] = UNITS
    miss = _units_check(L, UNITS)
    if miss:
        raise Fail(f"L: numeric fields without a unit: {miss[:20]}")
    _check_reads(rec, got["B"], out, "L")
    np.savez(ap, **arrays)                                         # §12-3: the arrays only after every check has passed
    L["arrays"]["sha256"] = _sha(ap)
    _save(out, "L", L)
    log(f"  L: written; R {L['R']['state']}; OBS {om['lists_match']}; dense {[(nm, dm[nm]['state']) for nm in dm]}")


def stage_S(out, src, log=print, rec=None, start=None, power_rec=None, deviation=None):
    _refuse_existing(out, "S")
    got, sha = {}, {}
    for kk in ("B", "G", "Z", "L"):
        got[kk], sha[kk] = _require(out, kk, "S")
    _verify_B(got["B"], "S")
    fz = _verify_frozen()
    if fz:
        raise Refuse(f"S refuses: {fz[:2]}")
    bwhy = []
    for kk in ("G", "Z", "L"):
        for jj in ("B", "G", "Z"):
            if jj != kk and STAGE_JSON[jj] in (got[kk].get("consumed") or {}):
                ok, msg = _cross(got[kk], kk, out, jj)
                if not ok:
                    bwhy.append(msg)
    ap = os.path.join(out, (got["L"].get("arrays") or {}).get("path") or ARRAYS)
    if not os.path.isfile(ap) or _sha(ap) != (got["L"].get("arrays") or {}).get("sha256"):
        bwhy.append(f"L's arrays {os.path.basename(ap)} do not match L's record")
    with open(os.path.join(src, "W4b2u_review.json")) as f_:
        sup = json.load(f_)
    car = carried_fields(sup, got["L"])
    inv = inventory_check(got["L"], got["Z"], car)
    cl = decision_clauses(got["B"], got["G"], got["Z"], got["L"], inv, not bwhy, bwhy)
    dec = decide(cl)
    pr = score_predictions(got["Z"], got["L"], cl, dec)
    pw = {}
    P = populations()
    for nm in LABELLED:
        c_ = got["L"]["comparisons"].get(nm) or {}
        if c_.get("state") != "read" or (c_.get("dense") or {}).get("state") != "read":
            continue
        pw[nm] = {}
        for phn, ph_ in P["phases"].items():
            pw[nm][phn] = dict(boundaries={q: _counts(Counter(c_["boundaries"][b_]["carry"][q]["state"] for b_ in ph_["boundaries"])) for q in ("V", "Ex", "Out")},
                               chunks={q: _counts(Counter((c_["dense"]["chunks"].get(str(p_)) or {}).get(q) for p_ in ph_["chunks"])) for q in ("V", "Ex", "Out")},
                               supply=_counts(Counter((c_["boundaries"][b_].get("labels") or {}).get("supply") for b_ in ph_["boundaries"])),
                               regime=_counts(Counter(c_["boundaries"][b_]["regime"]["label"] for b_ in ph_["boundaries"])))
    quals = dict(windows={nm: {wn: dict(opposed_V=[s_ for s_, f_ in zip(w_["samples"], _win_fates(w_)) if f_ == "opposed"][:20])
                                for wn, w_ in (got["L"]["comparisons"][nm].get("windows") or {}).items() if w_.get("state") == "read"}
                          for nm in ("L_HC", "L_QH") if (got["L"]["comparisons"].get(nm) or {}).get("state") == "read"},
                 L_QH_row8_at_74=((got["L"]["comparisons"].get("L_QH") or {}).get("boundaries") or [{}] * 81)[74].get("row_fates", {}).get("V", [None] * 19)[8],
                 Z4={a_: got["Z"]["arms"][a_]["z4"]["pass_"] for a_ in ARMS}, R=got["L"]["R"]["state"], unavailable=got["L"]["unavailable"])
    S = dict(prereg=PREREG, stage="S", attempt=ATTEMPT, decision=dict(dec, clauses={kk: v_ for kk, v_ in cl.items() if kk.startswith("E")}), predictions=pr,
             inventory=inv, binding=dict(pass_=not bwhy, why=bwhy), carried=car, pathway=pw, qualifiers=quals,
             consumed={STAGE_JSON[k_]: v_ for k_, v_ in sha.items()}, provenance=provenance(), start=start or _now(), end=_now(), power=power_rec,
             outcome="complete")
    S["units"] = UNITS
    miss = _units_check(S, UNITS)
    if miss:
        raise Fail(f"S: numeric fields without a unit: {miss[:20]}")
    _check_reads(rec, got["B"], out, "S")
    _save(out, "S", S)
    log(f"  S: {dec['row']}; failing {dec['failing']}; unread {dec['unread']}; missing {dec['missing'][:3]}")


def _win_fates(w_):
    tr = w_["trajectory"]
    return [fate_state(dv / LITRE, d / LITRE, B_F) for dv, d in zip(tr["dV_L"], tr["D_L"])]


# ==== the stage runner: the power rule, the read hook, the attempt records ======================================================================
def _attempt(out, stage, outcome, why, start, tb=None):
    os.makedirs(out, exist_ok=True)
    p_ = os.path.join(out, f"{STAGE_JSON[stage]}_attempt_{time.strftime('%Y%m%dT%H%M%S')}_{os.getpid()}_{int(time.time() * 1e6) % 1000000}.json")
    with open(p_, "w") as f_:
        json.dump(dict(stage=stage, attempt=ATTEMPT, outcome=outcome, why=list(why), start=start, end=_now(), traceback=tb, provenance=provenance()), f_, default=_jd)
    return p_


def preflight(deviation=None):
    pw = power()
    why = list(pw.get("why") or [])
    if pw.get("source") != "AC Power":
        why.append(f"power: the source is {pw.get('source')!r}, not 'AC Power'")
    if not pw.get("asserted"):
        why.append("power: no caffeinate assertion holds for this process")
    bad = [w_ for w_ in why if w_.startswith("power")] or ([] if pw.get("source") else why)
    if bad and not (deviation and "battery authorized" in deviation):
        raise Refuse("; ".join(bad))
    return pw


def run_stage(stage, out, src, log=print, deviation=None):
    start = _now()
    try:
        pw = preflight(deviation)
        with recording() as rec:
            globals()[f"stage_{stage}"](out, src, log=log, rec=rec, start=start, power_rec=pw, deviation=deviation)
    except Fail as err:
        _attempt(out, stage, "failure", [str(err)], start)
        raise
    except SystemExit as err:
        _attempt(out, stage, "refusal", [str(err)], start)
        raise
    except Exception as err:                                       # noqa: BLE001 -- recorded, then re-raised
        _attempt(out, stage, "exception", [repr(err)], start, traceback.format_exc())
        raise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("B", "G", "Z", "L", "S"))
    ap.add_argument("--discover")
    ap.add_argument("--src")
    ap.add_argument("--out")
    ap.add_argument("--probe-module", action="append", default=[])
    ap.add_argument("--probe-only", action="store_true")
    ap.add_argument("--deviation")
    a = ap.parse_args()
    global ROOT
    if a.discover:
        src = os.path.abspath(a.src or src_u())
        ROOT = os.path.dirname(src)
        D = discover(src, probe=a.probe_module, probe_only=a.probe_only)
        with open(a.discover, "w") as f_:
            json.dump(D, f_, default=_jd)
        return
    src = os.path.abspath(a.src or src_u())
    out = os.path.abspath(a.out or out_dir())
    run_stage(a.stage, out, src, deviation=a.deviation)


if __name__ == "__main__":
    main()
