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
    mode = args[1] if len(args) > 1 else None                         # W4b-2f §8-2 item 5: reads only (a write is not an input)
    if isinstance(mode, str) and "r" not in mode and "+" not in mode:
        return
    if mode is None and len(args) > 2 and isinstance(args[2], int) and args[2] & (os.O_WRONLY | os.O_RDWR) == os.O_WRONLY:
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

PACKAGE = "W4b-2f"                                                 # W4b-2f §9-10: this driver, corrected, runs the completion package
PREREG = "docs/plans/2026-11-14-W4b-2f-completion-prereg.md"
PREREG_P = "docs/plans/2026-11-13-W4b-2p-pathway-prereg.md"
DOCS = (PREREG, PREREG_P, l2.PREREG, "validation/sanity/W4b-2p_pathway__2026-11-14.md", "validation/sanity/W4b-2l_localization__2026-11-13.md")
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
STAGE_JSON = dict(B="W4b2f_B", G="W4b2f_G", Z="W4b2f_Z", L="W4b2f_L", S="W4b2f_summary")
ARRAYS = "W4b2f_L_arrays.npz"                                      # L's per-sample arrays (a generated record, bound in L and S)
# W4b-2f §9-5: the generated records, by exact name (and the attempt records); a stage log written by the shell is never read
GENERATED_NAMES = {"W4b2f_B.json", "W4b2f_B_discovery.json", "W4b2f_B_tests_junit.xml", "W4b2f_G.json", "W4b2f_Z.json", "W4b2f_L.json", ARRAYS,
                   "W4b2f_summary.json"}
ATTEMPT_RE = re.compile(r"^W4b2f_(B|G|Z|L|summary)_attempt_[0-9A-Za-z_]+\.json$")
TESTS = ("tests/test_w4b2f.py", "tests/test_w4b2p.py", "tests/test_w4b2l.py", "tests/test_w4b2u.py")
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
    # W4b-2f F2: W4b-2p's attempt-3 records, the reference of R2
    "w4b2p/attempt3/W4b2p_B.json": "2ac779bf116f900b1dbf3b6c1593a0199b17fdcf28ac0154d790bf336e048b03",
    "w4b2p/attempt3/W4b2p_G.json": "ce69b52803dec582add657c256223ef93f354e247efd34981f23f8a7a3d6f1fd",
    "w4b2p/attempt3/W4b2p_Z.json": "d0de864cac5693475bdf71c8a98cc7a2c634905228a4ee8fe7a695ef1e53c3d1",
    "w4b2p/attempt3/W4b2p_L.json": "1f583e04d99b4a143acb7ba8905a7a1c2d7dfe343bd9efbdc50035a6be842cbf",
    "w4b2p/attempt3/W4b2p_L_arrays.npz": "444c84be6f519af9f6d052369f7b9659acbd4e388c7fbdeee0306562f6fa00f3",
    "w4b2p/attempt3/W4b2p_summary.json": "a9b9e3a6916dee6923c573bd2227cdb2f8b2fae5132db9e3bf8b7ac1dc561251",
}
FROZEN_REPO = {
    "validation/sanity/W4b-2l_critical_review__2026-11-13.md": "c2f6a9def41920ee686fb2e0b1e005d3f132680eca6a76de14180627dafbad39",
    "validation/sanity/W4b-2l_prereg_critical_review__2026-11-13.md": "8eb7dab5162186b2129a0a5f60e1f43b1a115d12e0eb2a90faf8c5228d5e9d08",
    "validation/sanity/W4b-2p_prereg_critical_review__2026-11-13.md": "bc84796f6a8431d7b1c63041811ef4c2a81c04c86ffddbc2e219cef2202be481",
    "validation/sanity/W4b-2p_critical_review__2026-11-14_run1.md": "85f91a39b8c2e40cb833e9979d8a3d58d3bf9c5d86f149ab19532c5a35e8a688",
    "validation/sanity/W4b-2p_critical_review__2026-11-14_run2.md": "214abc474d89db20271292363b1e3c544abda667c1644a186b37656e376b8e45",
    "validation/sanity/W4b-2f_prereg_critical_review__2026-11-14.md": "923569835298f2b31e0a9c43834738380ecbbf3fbcd455fc7d049ce2e9e50009",
}
FROZEN_REPO_ROOT = REPO                                             # the frozen review documents' root (the tests set a toy one)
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


ATTEMPT = 4                                                        # W4b-2f §9-10: numbered from 1; attempt 4 after attempt 3's review (§8-4)


def out_dir():
    return os.path.join(ROOT, "w4b2f", f"attempt{ATTEMPT}")


def baseline_dir():
    """W4b-2f F2: W4b-2p's attempt 3, the reference of R2."""
    return os.path.join(ROOT, "w4b2p", "attempt3")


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
                                        supply=bool(re.search(r"\bsupply\s*=", cf_call)),
                                        supply_default_none=(inspect.signature(w.Coupler).parameters["supply"].default is None
                                                             if "supply" in inspect.signature(w.Coupler).parameters else None),
                                        on_limit=None, hold_rate=None,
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
    """W4b-2p §4.2 (restored by W4b-2f §9-3 (b)): below the floor; undefined only where the supply difference is zero; fed; opposed. (The
    carry test keeps its floor on D, §13-5.)"""
    if not (np.isfinite(dQ) and np.isfinite(D)):
        return "unread (nonfinite)"
    if abs(dQ) < floor:
        return "below the floor"
    if D == 0:
        return "undefined (no supply difference)"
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
        ret_l = [r_ for r_ in R.get("records") or [] if r_.get("retained")]
        ks = [r_.get("k") for r_ in ret_l]
        x["ret_bad_k"] = [k_ for k_ in ks if not isinstance(k_, int) or isinstance(k_, bool)]
        x["ret_dup"] = sorted({k_ for k_ in ks if ks.count(k_) > 1 and isinstance(k_, int)})
        x["ret"] = {int(r_["k"]): r_ for r_ in ret_l if isinstance(r_.get("k"), int) and not isinstance(r_.get("k"), bool)}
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


def _mxn(prev, *arrs):
    """The largest |x| over `prev` and the arrays, fail-closed: a nonfinite value makes it inf (W4b-2f §9-4)."""
    out = float(prev) if np.isfinite(prev) else np.inf
    for a_ in arrs:
        a_ = np.asarray(a_, float)
        if a_.size == 0:
            continue
        if not np.all(np.isfinite(a_)):
            return np.inf
        out = max(out, float(np.max(np.abs(a_))))
    return out


RETAINED_VECTORS = ("inflow", "E_proposal", "accepted", "E")
BOOK_VECTORS = ("wet_in", "wet_out", "G", "clip")


def _retained_problems(r_, k_):
    """W4b-2f §9-4: a retained record's fields present, of the right shape and finite."""
    bad = []
    for q in ("t", "dt"):
        v_ = r_.get(q)
        if not isinstance(v_, (int, float)) or isinstance(v_, bool) or not np.isfinite(v_):
            bad.append(f"chunk {k_}: the retained {q} is missing or not finite")
    def vec(v_):
        try:
            return np.asarray(v_, float) if isinstance(v_, list) else None
        except (TypeError, ValueError):
            return None
    for q in RETAINED_VECTORS:                                         # §8-2 item 4: exactly 19 entries, one-dimensional
        a_ = vec(r_.get(q))
        if a_ is None or a_.shape != (N_ROWS,):
            bad.append(f"chunk {k_}: the retained {q} is missing or has shape {None if a_ is None else a_.shape}: {N_ROWS} entries needed")
        elif not np.all(np.isfinite(a_)):
            bad.append(f"chunk {k_}: the retained {q} is not finite")
    bk = ((r_.get("wl") or {}).get("books") or {}) if isinstance(r_.get("wl"), dict) else {}
    for q in BOOK_VECTORS:
        a_ = vec(bk.get(q))
        if a_ is None or a_.shape != (N_ROWS,) or not np.all(np.isfinite(a_)):
            bad.append(f"chunk {k_}: the contact book {q} (clip included) is missing, not {N_ROWS} entries in one dimension, or not finite")
    return bad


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
    if extras.get("ret_dup"):
        why.append(f"a duplicate retained record for chunks {extras['ret_dup'][:5]}")
    if extras.get("ret_bad_k"):
        why.append(f"a retained record with a non-integer chunk identity: {extras['ret_bad_k'][:3]}")
    if sorted(ret) != list(range(n)):
        why.append(f"the retained records cover {len(ret)} of {n} chunks")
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
        else:
            bad += _retained_problems(r_, k_)
        if bad:
            why += bad
            chunks.append(None)
            continue
        exp = _schedule(float(t[k_]), dt, N)
        if exp.size != ts.size:
            why.append(f"chunk {k_}: the schedule has {exp.size} samples, M43 {ts.size}")
            chunks.append(None)
            continue
        w["times"] = _mxn(w["times"], exp - ts)
        if np.abs(exp - ts).max() > TOL_T:
            why.append(f"chunk {k_}: an interior sample is off the substep schedule by {np.abs(exp - ts).max():.3g} d")
        if not (abs(float(r_["t"]) - t[k_]) <= TOL_T and abs(float(r_["dt"]) - dt) <= TOL_T):
            why.append(f"chunk {k_}: the retained record's t or dt differs from the coupled chunk's")
        w["ends"] = _mxn(w["ends"], Vs[0] - A["V"][k_], Vs[-1] - A["V"][k_ + 1])
        I = np.asarray(r_.get("inflow"), float)[:N_ROWS]
        Ep = np.asarray(r_.get("E_proposal"), float)[:N_ROWS]
        acc = np.asarray(r_.get("accepted"), float)[:N_ROWS]
        if I.shape != (N_ROWS,) or Ep.shape != (N_ROWS,) or not (np.all(np.isfinite(I)) and np.all(np.isfinite(Ep))):
            why.append(f"chunk {k_}: the retained inflow or E_proposal is missing or not finite")
            chunks.append(None)
            continue
        w["inflow"] = _mxn(w["inflow"], I * dt - A["Pend"][k_])
        clip = np.asarray(r_["wl"]["books"]["clip"], float)[:N_ROWS]
        ns = ts.size - 1
        capped = np.zeros((ns, N_ROWS), bool)
        rows = dict(Ex=np.zeros((ns + 1, N_ROWS)), Ex_cap=np.zeros((ns + 1, N_ROWS)), Ex_unc=np.zeros((ns + 1, N_ROWS)), L=np.zeros((ns + 1, N_ROWS)),
                    eps=np.zeros((ns + 1, N_ROWS)), eps_step=np.zeros((ns, N_ROWS)), Out=np.zeros(ns + 1), link=np.zeros((ns + 1, N_ROWS - 1)))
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
            rows["eps_step"][s_] = dR - Ra * sd
            rows["eps"][s_ + 1] = rows["eps"][s_] + rows["eps_step"][s_]
            lk_sum += lk * sd
            ot_sum += ot * sd
        ex_chunk = rows["Ex"][-1] - rows["Ex"][0]
        w["exchange"] = _mxn(w["exchange"], ex_chunk - acc * dt, ex_chunk - sw[k_ + 1] * dt)
        w["flowlaw"] = _mxn(w["flowlaw"], lk_sum - np.asarray(Z["link_vol"], float)[k_ + 1], ot_sum - float(np.asarray(Z["outlet_vol"], float)[k_ + 1]))
        w["eps"] = _mxn(w["eps"], rows["eps"] - rows["eps"][0])
        idl = np.cumsum((Vs[1:] - Vs[:-1] - I * np.diff(ts)[:, None] + np.diff(rows["Ex"], axis=0)), axis=0)[-1]   # the identity routing
        w["links"] = _mxn(w["links"], -np.cumsum(idl)[:-1] - np.asarray(Z["link_vol"], float)[k_ + 1])
        w["outlet"] = _mxn(w["outlet"], float(-idl.sum()) - float(np.asarray(Z["outlet_vol"], float)[k_ + 1]))
        never = ~capped.any(axis=0)
        if never.any():
            w["prop"] = _mxn(w["prop"], Ep[never] - acc[never])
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
    unit = {"times": "d", "prop": "m3d"}
    z7 = dict(pass_=not why, why=why[:30], n_why=len(why), n_capped_rowchunks=n_cap_rc, n_capped_rowsubsteps=n_cap_rs,
              tol=dict(exchange_m3=TOL_CHUNK, links_m3=TOL_CHUNK, outlet_m3=TOL_CHUNK, flowlaw_m3=TOL_CHUNK, eps_m3=TOL_CHUNK, ends_m3=1e-15,
                       inflow_m3=TOL_CHUNK, prop_m3d=TOL_CHUNK, times_d=TOL_T),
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
        need = [pre + "cls_" + q for q in CLASS_KEYS] + [pre + "t", pre + "dt"] + [pre + f"dom_{q}" for q in DOM_KEYS]   # §8-2 item 4: all six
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
            bad_fin = [kk for kk, v_ in P_.items() if np.asarray(v_).dtype.kind == "f" and not np.all(np.isfinite(v_))]
            if bad_fin:
                why.append(f"pieces: a value is not finite ({bad_fin[:2]})")
            for k_ in range(A["n"]):
                try:
                    for q in CLASS_KEYS:
                        agg = _msum(Mt, k_, q)
                        w["pieces"] = _mxn(w["pieces"], agg - (_msum(P_, 2 * k_, q) + _msum(P_, 2 * k_ + 1, q)))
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
    return dict(pass_=not why, why=why[:20], **{(f"{k_}_d" if k_ == "steps" else f"{k_}_m3"): float(v_) for k_, v_ in w.items()},
                tol=dict(pond_m3=TOL_CHUNK, capture_m3=TOL_CHUNK, balance_m3=TOL_CHUNK, domain_m3=TOL_CHUNK, steps_d=TOL_T, pieces_m3=TOL_CHUNK))


# ==== Z9: the class identities (§2.6, §13-4) ==================================================================================================
FAMILIES = dict(P=("P",), ii=("ii_in", "ii_out", "ii_net"), iii=("iii_in", "iii_out", "iii_net"), iv=("iv_in", "iv_out", "iv_net"), X_c=("X_c",),
                T_c=("T_c",))                                    # W4b-2f C1-g: T_c, a family of the class identities (not in E1)


def class_values(A, extras, cfg, i_):
    """The class values of one arm at fine boundary i (m³), rebuilt from the books (§2.6 as amended §13-4), with their components:
    contact (the lumped contact's allocation, chunk by chunk), host (R's metered host faces), outlet (the network's outlet and
    overflow), and P's parts (V, Pend, W, tau)."""
    ret, Mt = extras["ret"], extras["meter"]
    frac = np.asarray(A["Z"]["seg_wet_frac"], float)
    z19 = np.zeros(N_ROWS)
    c_ = dict(iii_out=z19.copy(), iii_in=z19.copy(), ii_out=z19.copy(), ii_in=z19.copy())
    h_ = {q: z19.copy() for q in ("ii_in", "ii_out", "iii_in", "iii_out", "iv_in", "iv_out", "rain", "sx_in", "sx_out", "sy_in", "sy_out", "sbnd_out")}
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
    land = float((h_["rain"] + h_["sx_in"] - h_["sx_out"] + h_["sy_in"] - h_["sy_out"] - h_["sbnd_out"]).sum())
    c_in = float((c_["ii_in"] + c_["iii_in"]).sum())
    h_in = float((h_["ii_in"] + h_["iii_in"]).sum()) + ivi_h
    put("T_c", "total", None, land + c_in + h_in, dict(land=land, contact=c_in, host=h_in))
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
                      missing=r_["missing"], tol=TOL_CHUNK) for fam, r_ in res.items()}
    return dict(pass_=all(f_["pass_"] for f_ in fams.values()), families=fams, errors=errs[:5], values=vals, components=comps, tau=taus)


# ==== Z11: the applicability (§13-8) ========================================================================================================
def z11_arm(A, extras, cfg, base):
    """W4b-2f §9-4: the applicability's evidence, each item required; the only allowed default is the producer's own for the feedback's
    `halving` (absent means "registered", coupler.py `fb.get("halving", "registered")`)."""
    why, ev = [], {}
    ap = cfg.get("applicability") or {}
    w_ = ap.get("drain_q_hat_weight")
    ev["drain_q_hat_weight"] = w_
    if w_ is None:
        why.append("evidence missing: the ladder's drain_q_hat_weight")
    elif w_ != 0.0:
        why.append(f"the ladder's drain_q_hat_weight is {w_}, not 0")
    sp = ap.get("supply")
    ev["supply"] = sp
    if sp is None:
        why.append("evidence missing: the supply term")
    elif sp:
        why.append("a supply term")
    sd = ap.get("supply_default_none")                                 # W4b-2f §9-4, §8-2 item 4: Coupler's supply defaults to None
    ev["supply_default_none"] = sd
    if sd is None:
        why.append("evidence missing: the Coupler supply default")
    elif sd is not True:
        why.append("the Coupler supply default is not None")
    fb = extras.get("feedback")
    if not isinstance(fb, dict):
        why.append("evidence missing: the feedback")
    else:
        ev["on_limit"] = fb.get("on_limit")
        if "on_limit" not in fb:
            why.append("evidence missing: the feedback's on_limit")
        elif fb["on_limit"] != "flag":
            why.append(f"the feedback's on_limit is {fb['on_limit']!r}, not 'flag'")
        hv = fb.get("halving", "registered")
        ev["halving"] = dict(value=hv, source=("the producer's default" if "halving" not in fb else "recorded"))
        if hv != "registered":
            why.append(f"the feedback's halving is {hv!r}, not 'registered' (hold_carry)")
    ret = extras.get("ret") or {}
    wi = 0.0
    for k_ in range(A["n"]):
        r_ = ret.get(k_)
        if r_ is None:
            why.append(f"evidence missing: the retained record of chunk {k_}")
            break
        at = r_.get("attempt")
        if not isinstance(at, int) or isinstance(at, bool):
            why.append(f"evidence missing: chunk {k_}'s attempt")
        elif at != 0:
            why.append(f"chunk {k_}: a feedback halving (attempt {at})")
        try:
            wi = _mxn(wi, np.asarray(r_["inflow"], float)[:N_ROWS] * (A["t"][k_ + 1] - A["t"][k_]) - A["Pend"][k_])
        except (KeyError, TypeError, ValueError):
            wi = np.inf
    if not wi <= TOL_INFLOW:
        why.append(f"the retained inflow x dt against removed_prev: {wi:.3g} m3")
    if not (base.get("z5") or {}).get("pass_"):
        why.append("Z5 fails")
    if cfg.get("net_n_f") is not None and not abs(float(cfg["net_n_f"]) - float(cfg["n_f"])) <= 1e-9:
        why.append(f"the flow-law network's n_f {cfg['net_n_f']} differs from the run's {cfg['n_f']}")
    return dict(pass_=not why, why=why[:10], inflow_m3=float(wi), evidence=ev, tol=dict(inflow_m3=TOL_INFLOW))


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
    if not abs(AH["t"][jh] - t_h) <= TOL_T:
        why.append(f"H's boundary {jh} is not at t_h")
    prs = {(int(x["chunk"]), int(x["piece"])): x for x in AR.get("pieces") or []}
    p0, p1 = prs.get((p_, 0)), prs.get((p_, 1))
    if p0 is None or p1 is None:
        return dict(row, state="unread (Z10: pieces)", why=["piece 0 or 1 missing"])
    if not (abs(float(p0["dt"]) - d0 * 1e-6) <= TOL_T and abs(float(p0["t0"]) - AR["t"][p_]) <= TOL_T):
        why.append("pieces: piece 0's start or duration")
    if not (abs(float(p1["dt"]) - (units - d0) * 1e-6) <= TOL_T and abs(float(p1["t0"]) - t_h) <= TOL_T):    # §8-2 item 4
        why.append("pieces: piece 1's start or duration")
    agg = _mxn(0.0, [float(AR["rows"][p_][q]) - (float(p0[q]) + float(p1[q])) for q in PIECE_ADD])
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
    if not (np.isfinite(al) and al <= TOL_CHUNK and alr <= TOL_CHUNK):
        why.append(f"allocation: piece 0's removal against a Pend(p+1): {al:.3g} m³ total, {alr:.3g} m³ per row")
    bR = at_sample(AR, MR, p_, N_CANON // 2, cfg)
    if bR is None or not np.all(np.isfinite(bR["V"])) or not abs(bR["t"] - t_h) <= TOL_T:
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
GATE_TOLS = dict(Z0=TOL_T, Z0p="exact (the inventory)", Z0pp=TOL_CHUNK, Z1=dict(chunk=TOL_CHUNK, cum=TOL_CUM, inflow=TOL_CHUNK), Z1p=TOL_CHUNK,
                 Z2=TOL_CHUNK, Z3=dict(exchange=TOL_CHUNK, row_identity=TOL_CHUNK, pond=TOL_CUM), Z3p=TOL_CUM, pieces=TOL_CHUNK)


def _with_tols(gates_):
    """W4b-2f C1-h: every gate record holds its tolerance."""
    return {kk: (dict(g_, tol=g_.get("tol", GATE_TOLS.get(kk, "exact"))) if isinstance(g_, dict) else g_) for kk, g_ in gates_.items()}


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
        ok = bool(base["pass_"] and base["z4"]["pass_"] and base["z5"]["pass_"] and M["z7"]["pass_"] and z8["pass_"] and z11["pass_"])
        why = list(base.get("why") or []) + [f"Z7: {x}" for x in M["z7"]["why"][:3]] + [f"Z8: {x}" for x in z8.get("why", [])[:3]] + \
            [f"Z11: {x}" for x in z11.get("why", [])[:3]]
        if not base["z4"]["pass_"]:
            why.append(f"Z4: {base['z4'].get('why')}")
        Z["arms"][arm] = dict(pass_=ok, why=why[:20], gates=_with_tols(base["gates"]), z4=dict(base["z4"], tol=dict(capture_vs_W=TOL_CHUNK, sh_max=TOL_CHUNK)),
                              z5=dict(base["z5"], tol="exact (zero)"), z7=M["z7"], z8=z8,
                              z9=dict(pass_=z9["pass_"], families=z9["families"], errors=z9.get("errors")), z11=z11)
    for nm, (x, y_) in COMPARISONS.items():
        Z["pairs"][nm] = dict(l2.pair_check(arms[x], arms[y_]), tol=dict(rain=TOL_CHUNK, t=TOL_T))
    hr = halves(arms, Z, cfg)
    Z["halves_full"] = hr
    Z["halves"] = dict(rows=[{kk: v_ for kk, v_ in r_.items() if kk not in ("T",)} for r_ in hr], n_read=sum(1 for r_ in hr if r_["state"] == "read"),
                       odd=[r_["parent"] for r_ in hr if r_["state"].startswith("unread (odd")],
                       tol=dict(t=TOL_T, pieces=TOL_CHUNK, allocation=TOL_CHUNK, two_sources=TOL_CHUNK, prefix=TOL_CUM, recomposition=TOL_REC))   # O14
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


def _share(dq, D):
    """W4b-2f §9-2, §9-3 (c): s = dQ / D wherever D != 0 (NaN only where D = 0)."""
    return float(dq / D) if D != 0 else float("nan")


def dense_reading(nm, AX, AY, cfg, labelled=True):
    """§4.5, §4.7, §13-5, §13-9: X - Y at every common canonical sample (p, j), j = 0..40: the network's books from M46 (exact), the
    fates, the carry states, the in-chunk storage labels and the regime split; the chunk states over the 39 parent-interior samples;
    the recomposition. Returns the JSON part and the arrays."""
    MX, MY = AX["M46"], AY["M46"]
    keys, rows_out = [], []
    arr = {q: [] for q in ("t_x", "t_y", "dV", "D", "e", "o", "dcap", "dunc", "dCap", "mdPend", "rec")}
    rarr = {q: [] for q in ("dV", "ddel", "l", "e")}
    st = {q: [] for q in ("fate_V", "fate_Ex", "fate_Out", "carry_V", "carry_Ex", "carry_Out", "label_tot", "regime")}
    rst = {q: [] for q in ("fate_V", "fate_Ex", "label")}
    sh = {q: [] for q in ("share_V", "share_Ex", "share_Out")}
    rsh = {q: [] for q in ("share_V", "share_Ex")}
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
            if not labelled:                                       # W4b-2f §9-3 (a): L_KQ and L_TQ, books only
                continue
            Dr = ddel + dL
            sh["share_V"].append(_share(dVt, D)); sh["share_Ex"].append(_share(-e_, D)); sh["share_Out"].append(_share(-o_, D))
            rsh["share_V"].append([_share(dV[r_], Dr[r_]) for r_ in range(N_ROWS)])
            rsh["share_Ex"].append([_share(dEx[r_], Dr[r_]) for r_ in range(N_ROWS)])
            fates, carry = _fc(dVt, -e_, -o_, D, B_F)
            st["fate_V"].append(fates["V"]); st["fate_Ex"].append(fates["Ex"]); st["fate_Out"].append(fates["Out"])
            st["carry_V"].append(carry["V"]["state"]); st["carry_Ex"].append(carry["Ex"]["state"]); st["carry_Out"].append(carry["Out"]["state"])
            st["label_tot"].append(inchunk_label(dict(supply=D, exchange=e_, outlet=o_), dVt, B_F))
            st["regime"].append(regime_label(dcap, dunc, B_F))
            rst["fate_V"].append([fate_state(dV[r_], Dr[r_], B_R) for r_ in range(N_ROWS)])
            rst["fate_Ex"].append([fate_state(dEx[r_], Dr[r_], B_R) for r_ in range(N_ROWS)])
            rl = []
            for r_ in range(N_ROWS):
                parts = dict(delivery=ddel[r_], routing=dL[r_], exchange=-dEx[r_])
                if r_ == N_ROWS - 1:
                    parts["outlet"] = o_r[r_]
                rl.append(inchunk_label(parts, dV[r_], B_R, row=True))
            rst["label"].append(rl)
    kidx = {tuple(k_): i_ for i_, k_ in enumerate(keys)}
    chunks = {}
    if not labelled:
        part = dict(state=("read" if not miss else f"incomplete ({len(miss)} samples missing or off by more than {TIME_TOL_D:g} d)"),
                    n_samples=len(keys), n_missing=len(miss), offset_max_d=off_max, recomposition_m3=rec_max, books_only=True)
        arrays = {f"{nm}_keys": np.array(keys, np.int64), **{f"{nm}_{q}": np.array(v_, float) for q, v_ in arr.items()},
                  **{f"{nm}_rows_{q}": np.array(v_, float) for q, v_ in rarr.items()}}
        return part, arrays, kidx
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
              **{f"{nm}_{q}": np.array(v_, dtype="U40") for q, v_ in st.items()}, **{f"{nm}_rows_{q}": np.array(v_, dtype="U40") for q, v_ in rst.items()},
              **{f"{nm}_{q}": np.array(v_, float) for q, v_ in sh.items()}, **{f"{nm}_rows_{q}": np.array(v_, float) for q, v_ in rsh.items()}}
    return part, arrays, kidx


SPLIT_KEYS = ("u", "c", "aS", "aO", "aR", "aRes", "aSh", "dRain")
WIN_TOT = ("dV_L", "D_L", "e_L", "o_L", "dcap_L", "dunc_L")
WIN_ROWS = (("rows_dV_L", "dV"), ("rows_l_L", "l"), ("rows_e_L", "e"), ("rows_ddel_L", "ddel"))


def _extreme(vals, samples):
    """The signed value at the largest magnitude, the earliest sample on a tie (W4b-2f §9-2)."""
    a_ = np.abs(np.asarray(vals, float))
    i_ = int(np.argmax(a_))
    return dict(value_L=float(vals[i_]), at=samples[i_])


def windows_reading(nm, cmp_, arrays, kidx, half_rows=None, fine=None, only=None):
    """§4.8 with §13-9, completed by W4b-2f C1-c and §9-2: each window's trajectory at every common sample, the totals and the rows, both
    cumulative and since the entry; the supply split and the arrival-source terms where the split is read (the boundaries, L_HR's halves,
    L_QH at H's fine boundaries), with the arrival recomposition; the signed extrema of the cumulative values and of the increments."""
    P = populations()
    bnd = {b_["p"]: b_ for b_ in cmp_["boundaries"]}
    half = {r_["parent"]: r_ for r_ in (half_rows or []) if r_.get("state") == "read"}
    fine_ = {f_["j"]: f_ for f_ in (fine or [])}
    out = {}
    for wn, chunks in P["windows"].items():
        if only is not None and wn not in only:
            continue
        samples = [[chunks[0], 0]] + [[c_, j_] for c_ in chunks for j_ in range(1, N_CANON + 1)]
        traj = {q: [] for q in WIN_TOT + tuple(f"{q}_L" for q in SPLIT_KEYS) + tuple(r_[0] for r_ in WIN_ROWS)}
        rec, rec_a = 0.0, 0.0
        for c_, j_ in samples:
            key = (c_ - 1, N_CANON) if j_ == 0 else (c_, j_)
            i_ = kidx.get(key)
            if i_ is None:
                return {wn: dict(state=f"incomplete (window {wn}: sample {key} missing)")}
            g = lambda q: float(arrays[f"{nm}_{q}"][i_])                                        # noqa: E731
            for q, src_ in zip(WIN_TOT, ("dV", "D", "e", "o", "dcap", "dunc")):
                traj[q].append(LITRE * g(src_))
            for q, src_ in WIN_ROWS:
                traj[q].append([float(LITRE * x) for x in arrays[f"{nm}_rows_{src_}"][i_]])
            rec = _mxn(rec, g("rec"))
            tot = None
            if j_ in (0, N_CANON):
                tot = (bnd.get(c_ if j_ == 0 else c_ + 1) or {}).get("tot")
            elif j_ == N_CANON // 2 and c_ in half:
                tot = half[c_]["tot"]
            elif fine_ and j_ % (N_CANON // 2) == 0:
                tot = (fine_.get(2 * c_ + j_ // (N_CANON // 2)) or {}).get("tot")
            for q in SPLIT_KEYS:
                traj[f"{q}_L"].append(None if tot is None else float(tot[q]))
            if tot is not None:
                rec_a = _mxn(rec_a, (tot["c"] - sum(tot[q] for q in SPLIT_KEYS[2:])) / LITRE)
        inc = {q: [None if v_ is None or traj[q][0] is None else v_ - traj[q][0] for v_ in traj[q]] for q in WIN_TOT + tuple(f"{q}_L" for q in SPLIT_KEYS)}
        for q, _src in WIN_ROWS:
            r0 = np.asarray(traj[q][0], float)
            inc[q] = [list(map(float, np.asarray(v_, float) - r0)) for v_ in traj[q]]
        ext = {}
        for q in WIN_TOT:
            ext[q] = dict(cumulative=_extreme(traj[q], samples), increment=_extreme(inc[q], samples))
        for q, _src in WIN_ROWS:
            M_, I_ = np.asarray(traj[q], float), np.asarray(inc[q], float)
            ext[q] = dict(cumulative=[_extreme(M_[:, r_], samples) for r_ in range(N_ROWS)], increment=[_extreme(I_[:, r_], samples) for r_ in range(N_ROWS)])
        out[wn] = dict(state="read", chunks=chunks, samples=samples, trajectory=traj, increments=inc, extrema=ext, recomposition_m3=rec,
                       arrival_recomposition_m3=rec_a, n_split=sum(1 for v_ in traj["u_L"] if v_ is not None),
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


def fine_readings(AQ, AH):
    """W4b-2f C1-e: L_QH at H's 161 fine boundaries (H's j, Q's 2j), each read as a parent boundary is."""
    out = []
    for j_ in range(AH["n"] + 1):
        T = l2.terms(l2.book(AQ, 2 * j_), l2.book(AH, j_))
        lab, rl = l2.labels_at(T, True)
        b_ = dict(j=j_, t=float(AH["t"][j_]), tot=l2._litres(T), labels=lab,
                  rows=dict(values={kk: [float(LITRE * v_) for v_ in T["rows"][kk]] for kk in ("dV", "u", "c", "l", "e", "o", "D")}, labels=rl,
                            rec=float(LITRE * T["rec_rows"])))
        out.append(boundary_extras(b_, T, AQ["M46"], AH["M46"], 2 * j_, j_))
    return out


def _suppress_z11(c_, arm):
    """W4b-2f §9-4: an arm that fails Z11 keeps its books; its supply labels, fates, carry states and regime labels are unread."""
    c_["state"] = f"incomplete (Z11: {arm})"
    for b_ in c_.get("boundaries") or []:
        b_["labels"] = None
        b_["rows"]["labels"] = None
        b_["fates"] = b_["carry"] = "unread (Z11)"
        b_["row_fates"] = "unread (Z11)"
        if "regime" in b_:
            b_["regime"]["label"] = "unread (Z11)"
    for kk in ("windows", "windows_parent", "fine", "increments"):
        c_.pop(kk, None)
    return c_


def read_all_comparisons(arms, Z, cfg):
    """The seven comparisons: the parent boundaries (W4b-2l's reader, with this package's fates, carry shares, regime and capture split),
    the canonical samples (M46), the windows, L_QH's fine boundaries; L_KQ and L_TQ as books only; an arm failing Z11 suppresses the
    supply readings of its comparisons (W4b-2f §9-3, §9-4)."""
    halves_rows = [half_reading(r_) for r_ in Z["halves_full"]]
    comps, arrays, kidxs = {}, {}, {}
    for nm, (x_, y_) in COMPARISONS.items():
        AX, AY = arms[x_], arms[y_]
        lab = nm in LABELLED
        c_ = l2.read_comparison(nm, AX, AY, AX["Zbase"], AY["Zbase"], Z["pairs"][nm], cfg)
        z11 = [a_ for a_ in (x_, y_) if not Z["arms"][a_]["z11"]["pass_"]]
        if c_["state"] == "read":
            c_["windows_parent"] = c_.pop("windows")
            c_["recomposition"] = {(kk if kk == "pass_" else f"{kk}_m3"): v_ for kk, v_ in c_["recomposition"].items()}
            c_["recomposition"]["tol"] = TOL_REC                                    # O14: Z6's tolerance (W4b-2l's read_comparison)
            for b_ in c_["boundaries"]:
                iX, iY = b_["p"] * AX["m"], b_["p"] * AY["m"]
                boundary_extras(b_, l2.terms(l2.book(AX, iX), l2.book(AY, iY)), AX["M46"], AY["M46"], iX, iY)
                if not lab:                                        # §9-3 (a), §8-3: L_KQ and L_TQ keep their books, lose their classifications
                    for kk in ("fates", "carry", "row_fates"):
                        b_.pop(kk, None)
                    b_["regime"].pop("label", None)
            if lab:
                if nm == "L_QH":
                    c_["fine"] = fine_readings(AX, AY)
            else:
                c_.pop("fine", None)
            if Z["arms"][x_]["z7"]["pass_"] and Z["arms"][y_]["z7"]["pass_"]:
                part, arr, kidx = dense_reading(nm, AX, AY, cfg, labelled=(lab and not z11))
                c_["dense"] = part
                arrays.update(arr)
                kidxs[nm] = kidx
                if lab and not z11:
                    c_["windows"] = windows_reading(nm, c_, arrays, kidx, half_rows=(halves_rows if nm == "L_HR" else None), fine=c_.get("fine"))
                    c_["regime_summary"] = regime_summary(AX, AY, cfg)
            else:
                c_["dense"] = dict(state="incomplete (Z7)")
            if z11 and lab:
                _suppress_z11(c_, z11[0])
        comps[nm] = c_
    return dict(comparisons=comps, arrays=arrays, kidx=kidxs, halves_rows=halves_rows)


def m46_arrays(arms, cfg):
    """W4b-2f O1: per arm, the sample times, the chunk offsets, the residual per substep and its chunk-local prefix per sample, the capped and
    uncapped exchange from t = 0 per sample (m3; times in d)."""
    out = {}
    for arm, A in arms.items():
        ch = [c_ for c_ in (A.get("M46") or {}).get("chunks") or []]
        if not ch or any(c_ is None for c_ in ch):
            continue
        off = np.cumsum([0] + [len(c_["t"]) for c_ in ch]).astype(np.int64)
        out[f"m46_{arm}_t"] = np.concatenate([c_["t"] for c_ in ch])
        out[f"m46_{arm}_off"] = off
        out[f"m46_{arm}_eps_step"] = np.concatenate([c_["eps_step"] for c_ in ch])
        out[f"m46_{arm}_eps_prefix"] = np.concatenate([c_["eps"] for c_ in ch])
        out[f"m46_{arm}_Excap"] = np.concatenate([c_["Ex_cap"] for c_ in ch])
        out[f"m46_{arm}_Exunc"] = np.concatenate([c_["Ex_unc"] for c_ in ch])
        out[f"m46_{arm}_Ex"] = np.concatenate([c_["Ex"] for c_ in ch])
        try:
            out[f"regime_{arm}_canon"] = _canon_capped(A, cfg)
        except Exception:                                          # noqa: BLE001 -- the recount then reports it missing
            pass
    return out


def t_c_output(arms):
    """W4b-2f C1-g, O13: T_c per arm at the 8 endpoints (totals, m3), from the class identities, and per comparison the difference."""
    vals = {a_: {e_: v_ for (id_, lev, row, e_), v_ in ((arms[a_].get("Z9") or {}).get("values") or {}).items() if id_ == "T_c"} for a_ in ARMS}
    comps = {nm: {e_: vals[x_][e_] - vals[y_][e_] for e_ in vals[x_] if e_ in vals[y_]} for nm, (x_, y_) in COMPARISONS.items()}
    return dict(arms=vals, comparisons=comps, family_pass={a_: bool((((arms[a_].get("Z9") or {}).get("families") or {}).get("T_c") or {}).get("pass_"))
                                                         for a_ in ARMS}, unit="m3")


# ==== the OBS lists and the mappings (§4.6, §4.7, §13-4, §13-6) ==============================================================================
def obs_lists(src):
    """W4b-2u's own comparison reader (`_part_u`, `_compare`): S_HC's and S_QH's complete exceedance lists, E's V_F and depth values."""
    return (OBS_FN or l2.obs_lists_real)(src)


def lists_check(ob, sup):
    return {nm: bool((sup.get("exceed_summary") or {}).get(nm) is not None and
                     l2._norm(u._exceed_summary(dict(exceed=(ob["C"].get(nm) or {}).get("exceed") or []))) == l2._norm(sup["exceed_summary"][nm]))
            for nm in ("S_HC", "S_QH")}


def _family(oid):
    if oid in ("V_F", "depth_mm", "P", "X_c", "T_c"):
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


def dense_map(ob, sup, dense_arrays, kidx, cfg, states=None):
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
        if states is not None and states.get(lc) != "read":          # W4b-2f §9-4: a Z11 failure suppresses the labels it maps through
            res[nm] = dict(state=f"unread ({lc}: {states.get(lc)})", n_items=len(ex), n_mapped=0, n_unmapped=len(ex))
            continue
        if A_ is None or f"{lc}_rows_label" not in A_:
            res[nm] = dict(state=f"unread ({lc} has no labelled dense reading)", n_items=len(ex), n_mapped=0, n_unmapped=len(ex))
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
DOM_KEYS = ("dS", "dSs", "dPond", "osum", "src", "rain")
HOST_ROW = ("W", "rain", "runon", "infil", "drain", "soil")


def _host_steps(A, Mt, p_):
    """One parent chunk on one arm, per host step (its fine chunks in order), accumulated from the parent's start: the absolute step ends,
    per row the sump pond W and the cumulative rain, run-on, infiltration, drain and R's soil storage, and the cumulative domain books."""
    t_, rows_, dom_ = [], {q: [] for q in HOST_ROW[1:]}, {q: [] for q in DOM_KEYS}
    W_ = []
    for i_ in range(A["m"]):
        k_ = p_ * A["m"] + i_
        pre = f"c{k_:04d}_"
        g = lambda q: np.asarray(Mt[pre + "cls_" + q], float)[:, :N_ROWS]              # noqa: E731
        t_ += list(A["t"][k_] + np.asarray(Mt[pre + "t"], float))
        W_ += list(A["W"][k_][None, :] + np.cumsum(g("dPond_R"), axis=0))
        rows_["rain"] += list(g("rain"))
        rows_["runon"] += list(g("sx_in") - g("sx_out") + g("sy_in") - g("sy_out") - g("sbnd_out"))
        rows_["infil"] += list(g("infil"))
        rows_["drain"] += list(-g("src_R"))
        rows_["soil"] += list(g("dS_R") + g("dSs_R"))
        for q in DOM_KEYS:
            dom_[q] += list(np.asarray(Mt[pre + "dom_" + q], float))
    out = dict(t=np.array(t_), W=np.array(W_), **{q: np.array(v_) for q, v_ in rows_.items()}, **{f"dom_{q}": np.array(v_) for q, v_ in dom_.items()})
    out["cum"] = {q: np.cumsum(out[q], axis=0) for q in HOST_ROW[1:]}
    out["cum"].update({f"dom_{q}": np.cumsum(out[f"dom_{q}"]) for q in DOM_KEYS})
    return out


def host_paths(arms):
    """W4b-2p §4.9 completed by W4b-2f O6, O7: per arm, in the first wetting, the windows and the chunks before the named peaks, per host step
    and row the sump pond and its books, with the six domain books per step (arrays); between C_id and H, at their common host step ends
    inside every parent chunk, both arms' books from the parent's start and their difference H - C."""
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
            h_ = _host_steps(A, Mt, p_)
            for q in ("t", "W") + HOST_ROW[1:] + tuple(f"dom_{q}" for q in DOM_KEYS):
                arrs[f"host_{arm}_{p_}_{q}"] = h_[q]
            n_steps.append(dict(p=p_, n=int(h_["t"].size)))
        js[arm] = dict(state="read", chunks=chunks, n_steps=n_steps)
    AC, AH = arms["Cid"], arms["H"]
    MC, MH = (AC.get("extras") or {}).get("meter"), (AH.get("extras") or {}).get("meter")
    at, rows = [], {f"{q}_{w_}": [] for q in HOST_ROW for w_ in ("C", "H", "d")}
    dom = {f"dom_{q}_{w_}": [] for q in DOM_KEYS for w_ in ("C", "H", "d")}
    if MC is not None and MH is not None:
        for p_ in range(N_PARENT):
            hc, hh = _host_steps(AC, MC, p_), _host_steps(AH, MH, p_)
            for s_, tt in enumerate(hc["t"][:-1]):
                hit = np.flatnonzero(np.abs(hh["t"] - tt) <= TOL_T)
                if not hit.size:
                    continue
                k_ = int(hit[0])
                vc = dict(W=hc["W"][s_], **{q: hc["cum"][q][s_] for q in HOST_ROW[1:]})
                vh = dict(W=hh["W"][k_], **{q: hh["cum"][q][k_] for q in HOST_ROW[1:]})
                for q in HOST_ROW:
                    rows[f"{q}_C"].append(vc[q]); rows[f"{q}_H"].append(vh[q]); rows[f"{q}_d"].append(vh[q] - vc[q])
                for q in DOM_KEYS:
                    a_, b_ = float(hc["cum"][f"dom_{q}"][s_]), float(hh["cum"][f"dom_{q}"][k_])
                    dom[f"dom_{q}_C"].append(a_); dom[f"dom_{q}_H"].append(b_); dom[f"dom_{q}_d"].append(b_ - a_)
                dW = vh["W"] - vc["W"]
                at.append(dict(p=p_, t_d=float(tt), dW_L=float(LITRE * dW.sum()), dW_row_max_L=float(LITRE * np.abs(dW).max())))
    for q, v_ in rows.items():
        arrs[f"host_common_{q}"] = np.array(v_).reshape(len(v_), N_ROWS) if v_ else np.zeros((0, N_ROWS))
    for q, v_ in dom.items():
        arrs[f"host_common_{q}"] = np.array(v_)
    arrs["host_common_t"] = np.array([x["t_d"] for x in at])
    return js, dict(n=len(at), at=at, origin="the parent chunk's start, on both arms (H's second fine chunk continues its first)"), arrs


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
    by_c = Counter(w_["comparison"] for w_ in where)
    return dict(state=("reproduces" if not where else "differs"), where=where[:20], n_where=len(where), max_term_diff_L=float(worst),
                by_comparison={nm: dict(n=int(by_c.get(nm, 0))) for nm in LABELLED})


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
CONTRACT_SAMPLES = 3201                                            # (0, 0) and (p, j), j = 1..40, p = 0..79


def _norm(x):
    """A record value as JSON gives it back (tuples as lists, numpy as Python)."""
    return json.loads(json.dumps(x, default=_jd))


def _same(a, b, tol=1e-12, path=""):
    """None when the two records agree (numbers within `tol`, NaN with NaN, all else exactly); else the first differing path."""
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            return f"{path}: keys {sorted(set(a) ^ set(b))[:3]}"
        for kk in a:
            d = _same(a[kk], b[kk], tol, f"{path}.{kk}")
            if d:
                return d
        return None
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return f"{path}: {len(a)} entries, not {len(b)}"
        for n_, (x, y) in enumerate(zip(a, b)):
            d = _same(x, y, tol, f"{path}[{n_}]")
            if d:
                return d
        return None
    num = (int, float)
    if isinstance(a, num) and isinstance(b, num) and not isinstance(a, bool) and not isinstance(b, bool):
        if (a != a) and (b != b):
            return None
        return None if abs(float(a) - float(b)) <= tol else f"{path}: {a} against {b}"
    return None if a == b else f"{path}: {str(a)[:40]} against {str(b)[:40]}"


def _states_of(A, nm):
    """O4: every state at the canonical samples recomputed from the stored volumes under the registered rules."""
    dVt, D, e_, o_ = (A[f"{nm}_{q}"] for q in ("dV", "D", "e", "o"))
    dcap, dunc = A[f"{nm}_dcap"], A[f"{nm}_dunc"]
    rdV, rdd, rl, re_ = (A[f"{nm}_rows_{q}"] for q in ("dV", "ddel", "l", "e"))
    n = dVt.shape[0]
    st = {q: [] for q in ("fate_V", "fate_Ex", "fate_Out", "carry_V", "carry_Ex", "carry_Out", "label_tot", "regime")}
    rst = {q: [] for q in ("fate_V", "fate_Ex", "label")}
    for i_ in range(n):
        f_, c_ = _fc(float(dVt[i_]), -float(e_[i_]), -float(o_[i_]), float(D[i_]), B_F)
        for q in ("V", "Ex", "Out"):
            st[f"fate_{q}"].append(f_[q])
            st[f"carry_{q}"].append(c_[q]["state"])
        st["label_tot"].append(inchunk_label(dict(supply=float(D[i_]), exchange=float(e_[i_]), outlet=float(o_[i_])), float(dVt[i_]), B_F))
        st["regime"].append(regime_label(float(dcap[i_]), float(dunc[i_]), B_F))
        Dr = rdd[i_] + rl[i_]
        rst["fate_V"].append([fate_state(float(rdV[i_, r_]), float(Dr[r_]), B_R) for r_ in range(N_ROWS)])
        rst["fate_Ex"].append([fate_state(-float(re_[i_, r_]), float(Dr[r_]), B_R) for r_ in range(N_ROWS)])
        lab = []
        for r_ in range(N_ROWS):
            parts = dict(delivery=float(rdd[i_, r_]), routing=float(rl[i_, r_]), exchange=float(re_[i_, r_]))
            if r_ == N_ROWS - 1:
                parts["outlet"] = float(o_[i_])
            lab.append(inchunk_label(parts, float(rdV[i_, r_]), B_R, row=True))
        rst["label"].append(lab)
    return st, rst


CONDUCT_KEYS = {"provenance", "start", "end", "power", "cost", "reads", "units", "consumed", "arrays", "arrays_schema", "stage", "package",
                "attempt", "outcome", "prereg"}                     # W4b-2f §8-3 item 1: the fields of conduct, not leaves


def _diffs(a, b, path, acc):
    """Every leaf where two records differ: numbers exactly (NaN with NaN), all else exactly; list lengths and keys exactly. Counts all,
    keeps the first 50 paths."""
    if isinstance(a, dict) and isinstance(b, dict):
        for kk in sorted(set(a) | set(b), key=str):
            if kk not in a or kk not in b:
                acc["n"] += 1
                if len(acc["paths"]) < 50:
                    acc["paths"].append(f"{path}.{kk}" if path else str(kk))
                continue
            _diffs(a[kk], b[kk], f"{path}.{kk}" if path else str(kk), acc)
        return
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            acc["n"] += 1
            if len(acc["paths"]) < 50:
                acc["paths"].append(f"{path}: {len(a)} entries, not {len(b)}")
            return
        for n_, (x, y) in enumerate(zip(a, b)):
            _diffs(x, y, f"{path}[{n_}]", acc)
        return
    same = (a == b) or (isinstance(a, float) and isinstance(b, float) and a != a and b != b)
    if isinstance(a, bool) != isinstance(b, bool) or type(a) is not type(b) and not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        same = False
    if not same:
        acc["n"] += 1
        if len(acc["paths"]) < 50:
            acc["paths"].append(path)


def _oid(path):
    """The output id of §9-1 for a path of L's record."""
    seg = path.split(".")
    top = seg[0].split("[")[0].split(":")[0]
    if top == "comparisons":
        sub = seg[2].split("[")[0].split(":")[0] if len(seg) > 2 else ""
        return {"fine": "O8", "windows": "O5", "windows_parent": "O5", "regime_summary": "O15"}.get(sub, "O2")
    return {"halves": "O9", "obs": "O10", "dense_map": "O11", "host_paths": "O6", "host_common": "O7", "T_c": "O13", "regime": "O15",
            "R": "O16"}.get(top, "O2")


def _oid_array(key):
    if key.startswith("m46_"):
        return "O1"
    if key.startswith("host_common_"):
        return "O7"
    if key.startswith("host_"):
        return "O6"
    if key.startswith("dense_map_"):
        return "O11"
    if key.startswith("regime_"):
        return "O15"
    if "share" in key:
        return "O3"
    if any(w_ in key for w_ in ("fate", "carry", "label", "regime")):
        return "O4"
    return "O2"


def _same_array(x, y):
    if x.dtype.kind != y.dtype.kind or x.shape != y.shape:
        return False
    if x.dtype.kind == "f":
        return bool(np.array_equal(x, y, equal_nan=True))
    return bool(np.array_equal(x, y))


def contract_check(L, Z, carried, A, lists, cfg, arms=None, E=None, pathway=None, R2=None, Zr=None, Lr=None, Ar=None):
    """O1-O16 of W4b-2f §9-1, written from its table (§8-2 item 1): every output recomputed or recounted, not read from L's own
    declarations. `A` is L's arrays as S opens them; `lists` the OBS lists recomputed by S; `arms` the arms loaded by S from the inputs
    that G binds (with the gates `Zr` recomputed on them), `E` the supplement's E, `pathway` S's pathway table and `R2` S's R2. Returns
    the missing or malformed outputs, each named by its id. Unread or unmapped evidence with a reason is a reading, not a defect."""
    miss = []
    P = populations()

    def need(cond, msg):
        if not cond:
            miss.append(msg)
    if arms is None or E is None or Zr is None:
        miss.append("O6-O9, O13, O15: the recounts need the loaded arms, their gates and E")
    # §8-3 item 1: L's whole record and every array against S's recomputation from the bound inputs, leaf by leaf
    if Lr is None or Ar is None:
        miss.append("E1: S's recomputation of L is missing")
    else:
        acc = dict(n=0, paths=[])
        _diffs(_norm({kk: v_ for kk, v_ in L.items() if kk not in CONDUCT_KEYS}), _norm(Lr), "", acc)
        miss += [f"{_oid(p_)}: L differs from S's recomputation at {p_}" for p_ in acc["paths"]]
        if acc["n"] > len(acc["paths"]):
            miss.append(f"E1: {acc['n'] - len(acc['paths'])} more leaves of L differ from S's recomputation")
        for k_ in sorted(set(A) | set(Ar)):
            if k_ not in A or k_ not in Ar:
                miss.append(f"{_oid_array(k_)}: the array {k_} is {'missing' if k_ not in A else 'not in the recomputation'}")
            elif not _same_array(np.asarray(A[k_]), np.asarray(Ar[k_])):
                miss.append(f"{_oid_array(k_)}: the array {k_} differs from S's recomputation")
    cps = L.get("comparisons") or {}                                # §8-3 item 1: every identity unique
    for nm, c_ in cps.items():
        for fld, idf in (("boundaries", "p"), ("fine", "j"), ("increments", "p")):
            ids = [x.get(idf) for x in c_.get(fld) or []]
            need(len(ids) == len(set(map(str, ids))), f"O2: {nm}'s {fld} hold a duplicate identity")
    hpar = [r_.get("parent") for r_ in (L.get("halves") or {}).get("rows") or []]
    need(len(hpar) == len(set(hpar)), "O9: a duplicate half")
    for nm in ("S_HC", "S_QH"):
        ks = [json.dumps(x.get("key")) for x in ((L.get("obs") or {}).get(nm) or {}).get("items") or []]
        need(len(ks) == len(set(ks)), f"O10: {nm}'s items hold a duplicate key")
    at_ = [(x.get("p"), x.get("t_d")) for x in (L.get("host_common") or {}).get("at") or []]
    need(len(at_) == len(set(at_)), "O7: a duplicate common host step end")
    nsub = cfg["nsub"]
    for arm in ARMS:                                                # O1
        m_ = M_ARM[arm]
        n_ch = N_PARENT * m_
        per = int(nsub[arm]) // m_ + 1
        n_s = n_ch * per
        ks = {q: f"m46_{arm}_{q}" for q in ("t", "off", "eps_step", "eps_prefix", "Excap", "Exunc", "Ex")}
        if not all(k_ in A for k_ in ks.values()):
            miss.append(f"O1: M46 arrays of {arm} missing ({[q for q, k_ in ks.items() if k_ not in A][:3]})")
            continue
        X = {q: A[k_] for q, k_ in ks.items()}
        need(np.asarray(X["off"]).dtype.kind in "iu", f"O1: {arm}'s chunk offsets are not of an integer type")   # §8-3 item 1
        shp = (X["t"].shape == (n_s,) and X["off"].shape == (n_ch + 1,) and X["eps_step"].shape == (n_s - n_ch, N_ROWS)
               and all(X[q].shape == (n_s, N_ROWS) for q in ("eps_prefix", "Excap", "Exunc", "Ex")))
        if not shp:
            miss.append(f"O1: {arm}'s M46 shapes")
            continue
        fin = all(np.all(np.isfinite(X[q])) for q in ("t", "eps_step", "eps_prefix", "Excap", "Exunc", "Ex"))
        need(fin, f"O1: {arm}'s M46 arrays are not all finite")
        off = X["off"].astype(np.int64)
        need(int(off[0]) == 0 and np.all(np.diff(off) == per), f"O1: {arm}'s chunk offsets are not the registered layout")
        if arms is not None and arm in arms:
            Zz = arms[arm].get("Z") or {}
            need("m43_off" in Zz and np.array_equal(off, np.asarray(Zz["m43_off"], np.int64)) and np.array_equal(X["t"], np.asarray(Zz["m43_t"], float)),
                 f"O1: {arm}'s offsets or sample times differ from M43's")
        if fin and int(off[0]) == 0 and np.all(np.diff(off) == per):
            need(float(np.abs(X["Excap"] + X["Exunc"] - X["Ex"]).max()) <= 1e-15, f"O1: {arm}'s capped and uncapped exchange do not sum to Ex")
            need(float(np.abs(X["eps_prefix"]).max()) <= TOL_CHUNK, f"O1: {arm}'s residual prefix above 1e-12 m3")
            ok = True
            for c_ in range(n_ch):
                s0, s1 = int(off[c_]), int(off[c_ + 1])
                want = np.vstack([np.zeros((1, N_ROWS)), np.cumsum(X["eps_step"][s0 - c_:s1 - c_ - 1], axis=0)])
                if not np.array_equal(X["eps_prefix"][s0:s1], want):
                    ok = False
                    break
            need(ok, f"O1: {arm}'s residual prefix is not the chunk-local sum of the residual (first chunk {c_ if not ok else None})")
    comps = L.get("comparisons") or {}
    want_keys = [(0, 0)] + [(p_, j_) for p_ in range(N_PARENT) for j_ in range(1, N_CANON + 1)]
    for nm in COMPARISONS:                                          # O2-O5, O15
        kk = f"{nm}_keys"
        if comps.get(nm, {}).get("state") != "read":
            miss.append(f"O2: comparison {nm} ({comps.get(nm, {}).get('state')})")
            continue
        if kk not in A:
            miss.append(f"O2: {nm}'s sample keys missing")
            continue
        keys = [tuple(int(x) for x in k_) for k_ in A[kk]]
        need(len(keys) == CONTRACT_SAMPLES and len(set(keys)) == len(keys) and keys == want_keys,
             f"O2: {nm}'s samples not the {CONTRACT_SAMPLES} unique canonical keys")
        n = len(keys)
        vol = ("dV", "D", "e", "o", "rec", "dcap", "dunc", "dCap", "mdPend")
        for q in vol:
            need(f"{nm}_{q}" in A and A[f"{nm}_{q}"].shape == (n,) and np.all(np.isfinite(A[f"{nm}_{q}"])), f"O2: {nm}_{q}")
        for q in ("dV", "ddel", "l", "e"):
            need(f"{nm}_rows_{q}" in A and A[f"{nm}_rows_{q}"].shape == (n, N_ROWS) and np.all(np.isfinite(A[f"{nm}_rows_{q}"])), f"O2: {nm}_rows_{q}")
        if [m_ for m_ in miss if m_.startswith(f"O2: {nm}")]:
            continue
        tot_rec = np.abs(A[f"{nm}_dV"] - (A[f"{nm}_D"] + A[f"{nm}_e"] + A[f"{nm}_o"]))
        o_r = np.zeros((n, N_ROWS))
        o_r[:, -1] = A[f"{nm}_o"]
        row_rec = np.abs(A[f"{nm}_rows_dV"] - (A[f"{nm}_rows_ddel"] + A[f"{nm}_rows_l"] + A[f"{nm}_rows_e"] + o_r)).max(axis=1)
        need(float(tot_rec.max()) <= TOL_REC and float(row_rec.max()) <= TOL_REC,
             f"O2: {nm}'s recomposition recomputed: {float(max(tot_rec.max(), row_rec.max())):.3g} m3")
        need(float(np.abs(A[f"{nm}_rec"] - np.maximum(tot_rec, row_rec)).max()) <= 1e-15, f"O2: {nm}'s stored recomposition differs from its recomputation")
        if nm not in LABELLED:
            need(not [k_ for k_ in A if k_.startswith(nm + "_") and any(w_ in k_ for w_ in ("fate", "carry", "label", "share", "regime"))],
                 f"O2: {nm} carries classifications (books only, §9-3 (a))")
            continue
        D = A[f"{nm}_D"]
        Dr = A[f"{nm}_rows_ddel"] + A[f"{nm}_rows_l"]
        for q, dq, den, key in (("V", A[f"{nm}_dV"], D, f"{nm}_share_V"), ("Ex", -A[f"{nm}_e"], D, f"{nm}_share_Ex"),
                                ("Out", -A[f"{nm}_o"], D, f"{nm}_share_Out"),
                                ("rows V", A[f"{nm}_rows_dV"], Dr, f"{nm}_rows_share_V"), ("rows Ex", -A[f"{nm}_rows_e"], Dr, f"{nm}_rows_share_Ex")):   # O3
            if key not in A or A[key].shape != dq.shape:
                miss.append(f"O3: {key}")
                continue
            ref = np.where(den != 0, dq / np.where(den != 0, den, 1.0), np.nan)
            ok = bool(np.array_equal(np.isnan(A[key]), den == 0) and np.allclose(A[key], ref, rtol=0.0, atol=1e-12, equal_nan=True))
            need(ok, f"O3: {key} differs from dQ / D (absolute 1e-12, NaN exactly where D = 0)")
        st_keys = ("fate_V", "fate_Ex", "fate_Out", "carry_V", "carry_Ex", "carry_Out", "label_tot", "regime")
        rst_keys = ("fate_V", "fate_Ex", "label")
        have = all(f"{nm}_{q}" in A and A[f"{nm}_{q}"].shape == (n,) for q in st_keys) and \
            all(f"{nm}_rows_{q}" in A and A[f"{nm}_rows_{q}"].shape == (n, N_ROWS) for q in rst_keys)
        if not have:
            miss.append(f"O4: {nm}'s state arrays missing or misshapen")
        else:
            st, rst = _states_of(A, nm)                                # O4: recomputed, not only "permitted"
            for q in st_keys:
                bad = int(np.sum(np.asarray(st[q]) != A[f"{nm}_{q}"]))
                need(bad == 0, f"O4: {nm}_{q} differs from its recomputation at {bad} samples")
            for q in rst_keys:
                bad = int(np.sum(np.asarray(rst[q]) != A[f"{nm}_rows_{q}"]))
                need(bad == 0, f"O4: {nm}_rows_{q} differs from its recomputation at {bad} entries")
        kidx = {k_: i_ for i_, k_ in enumerate(keys)}
        try:                                                        # O5: each window recomputed from L's boundaries and the arrays
            hr = (L.get("halves") or {}).get("rows") if nm == "L_HR" else None
            rw = _norm(windows_reading(nm, comps[nm], A, kidx, half_rows=hr, fine=comps[nm].get("fine")))
        except Exception as err:                                   # noqa: BLE001 -- a malformed output
            rw = None
            miss.append(f"O5: {nm}'s windows cannot be recomputed ({err!r})")
        for wn, chunks in P["windows"].items():
            w_ = ((comps[nm].get("windows") or {}).get(wn)) or {}
            n_w = N_CANON * len(chunks) + 1
            if w_.get("state") != "read":
                miss.append(f"O5: {nm} window {wn} ({w_.get('state')})")
                continue
            tr = w_.get("trajectory") or {}
            need(all(len(tr.get(q) or []) == n_w for q in WIN_TOT + tuple(r_[0] for r_ in WIN_ROWS) + tuple(f"{q}_L" for q in SPLIT_KEYS)),
                 f"O5: {nm} window {wn}'s trajectories")
            need(len(w_.get("samples") or []) == n_w and all(q in (w_.get("extrema") or {}) for q in WIN_TOT + tuple(r_[0] for r_ in WIN_ROWS)),
                 f"O5: {nm} window {wn}'s samples or extrema")
            need(w_.get("recomposition_m3", np.inf) <= TOL_REC and w_.get("arrival_recomposition_m3", np.inf) <= TOL_REC,
                 f"O5: {nm} window {wn}'s recompositions")
            if rw is not None:
                d = _same(_norm(w_), (rw or {}).get(wn), 1e-12, f"{nm}.{wn}")
                need(d is None, f"O5: {nm} window {wn} differs from its recomputation ({d})")
        rs = comps[nm].get("regime_summary") or {}                 # O15
        x_, y_ = COMPARISONS[nm]
        if f"regime_{x_}_canon" in A and f"regime_{y_}_canon" in A:
            need(rs.get("mismatch_n") == int((A[f"regime_{x_}_canon"] != A[f"regime_{y_}_canon"]).sum()), f"O15: {nm}'s regime mismatch recount")
        else:
            miss.append(f"O15: the canonical regime arrays of {x_} or {y_}")
    hp = L.get("host_paths") or {}                                  # O6
    want_chunks = sorted(set(P["phases"]["FW"]["chunks"]) | {c_ for v_ in P["windows"].values() for c_ in v_} | {43, 47, 59})
    rj = rc = ra = None
    if arms is not None:
        try:
            rj, rc, ra = host_paths(arms)
            rj, rc = _norm(rj), _norm(rc)
        except Exception as err:                                   # noqa: BLE001
            miss.append(f"O6, O7: the host paths cannot be recounted ({err!r})")
    for arm in ARMS:
        h_ = hp.get(arm) or {}
        if h_.get("state") != "read":
            miss.append(f"O6: host paths of {arm} ({h_.get('state')})")
            continue
        need(list(h_.get("chunks") or []) == want_chunks, f"O6: {arm}'s host-path chunks are not the registered population")
        if rj is not None:
            need(_same(_norm(h_), rj.get(arm)) is None, f"O6: {arm}'s host-path record differs from its recount")
        for p_ in want_chunks:
            qs = ("t", "W") + HOST_ROW[1:] + tuple(f"dom_{q}" for q in DOM_KEYS)
            ks = [f"host_{arm}_{p_}_{q}" for q in qs]
            if not all(k_ in A for k_ in ks):
                miss.append(f"O6: {arm}'s host arrays in chunk {p_} missing")
                continue
            n_ = int(A[ks[0]].size)
            struct = n_ > 0 and all(len(A[k_]) == n_ and np.all(np.isfinite(A[k_])) for k_ in ks)
            need(struct, f"O6: {arm}'s host path in chunk {p_} is empty, ragged or not finite")
            if ra is not None:
                need(all(k_ in ra and np.array_equal(A[k_], ra[k_]) for k_ in ks), f"O6: {arm}'s host arrays in chunk {p_} differ from their recount")
            if struct and arms is not None and arm in arms:          # the sums against the chunk's rows (pond, drain, domain books)
                Ar = arms[arm]
                m_ = Ar["m"]
                ks0 = range(p_ * m_, (p_ + 1) * m_)
                rows_ = [Ar["rows"][k_] for k_ in ks0]
                need(float(np.abs(A[f"host_{arm}_{p_}_W"][-1] - Ar["W"][(p_ + 1) * m_]).max()) <= TOL_CHUNK, f"O6: {arm}'s pond at the end of chunk {p_}")
                need(float(np.abs(A[f"host_{arm}_{p_}_drain"].sum(axis=0) - sum(Ar["Pend"][k_ + 1] for k_ in ks0)).max()) <= TOL_CHUNK,
                     f"O6: {arm}'s drain in chunk {p_} against its capture")
                dom = dict(dS=sum(float(r_["dS"]) for r_ in rows_), dSs=sum(float(r_["dS_ss"]) for r_ in rows_), dPond=sum(float(r_["dPond"]) for r_ in rows_),
                           osum=sum(float(r_["overland_out"]) for r_ in rows_), src=sum(float(r_["source_booked"]) for r_ in rows_),
                           rain=sum(float(r_["net_top_in"]) - float(r_["deviation_in"]) for r_ in rows_))
                need(all(abs(float(A[f"host_{arm}_{p_}_dom_{q}"].sum()) - dom[q]) <= TOL_CHUNK for q in DOM_KEYS),
                     f"O6: {arm}'s domain books in chunk {p_} against the rows")
    hc = L.get("host_common") or {}                                 # O7
    n_c = len(hc.get("at") or [])
    ck = [f"host_common_{q}_{w_}" for q in HOST_ROW for w_ in ("C", "H", "d")] + [f"host_common_dom_{q}_{w_}" for q in DOM_KEYS for w_ in ("C", "H", "d")] + ["host_common_t"]
    need(hc.get("n") == n_c and n_c > 0 and all(k_ in A and len(A[k_]) == n_c for k_ in ck), "O7: the common C/H host step ends or their books")
    if all(k_ in A for k_ in ck):
        need(all(np.array_equal(A[f"host_common_{q}_d"], A[f"host_common_{q}_H"] - A[f"host_common_{q}_C"]) for q in HOST_ROW) and
             all(np.array_equal(A[f"host_common_dom_{q}_d"], A[f"host_common_dom_{q}_H"] - A[f"host_common_dom_{q}_C"]) for q in DOM_KEYS),
             "O7: the common books' differences are not H - C")
    if rc is not None:
        need(_same(_norm(hc), rc) is None and all(k_ in ra and k_ in A and np.array_equal(A[k_], ra[k_]) for k_ in ck),
             "O7: the common C/H host step ends differ from their recount from the meters")
    fine = (comps.get("L_QH") or {}).get("fine") or []             # O8
    need([f_.get("j") for f_ in fine] == list(range(2 * N_PARENT + 1)) and all({"tot", "labels", "rows", "fates", "carry", "regime", "capture_split"} <= set(f_)
                                                                             for f_ in fine), "O8: L_QH's fine readings")
    if arms is not None and "Q" in arms and "H" in arms:
        try:
            d = _same(_norm(fine), _norm(fine_readings(arms["Q"], arms["H"])), 1e-12, "fine")
        except Exception as err:                                   # noqa: BLE001
            d = repr(err)
        need(d is None, f"O8: L_QH's fine readings differ from their recount ({d})")
    hr = (L.get("halves") or {}).get("rows") or []                 # O9
    need(sorted(r_.get("parent") for r_ in hr) == list(range(N_PARENT)) and len({r_.get("parent") for r_ in hr}) == N_PARENT, "O9: the halves")
    need(all(isinstance(r_.get("state"), str) and (r_["state"] == "read" or r_["state"].startswith("unread (")) for r_ in hr),
         "O9: a half's state is not a permitted state")
    if Zr is not None:
        try:
            d = _same(_norm(hr), _norm([half_reading(r_) for r_ in Zr["halves_full"]]), 1e-12, "halves")
        except Exception as err:                                   # noqa: BLE001
            d = repr(err)
        need(d is None, f"O9: the halves differ from their recount ({d})")
        need(_same(_norm(_z_record(Zr)), _norm({kk: Z.get(kk) for kk in ("arms", "pairs", "halves", "pass_")}), 0.0) is None,
             "Z: the gates recomputed by S differ from Z's record")
    for nm in ("S_HC", "S_QH"):                                     # O10, O11
        want = [x for x in ((lists.get("C") or {}).get(nm) or {}).get("exceed") or []]
        wo = sorted(json.dumps(x["key"]) for x in want if x["part"] == "obs")
        o_ = (L.get("obs") or {}).get(nm) or {}
        if o_.get("state") == "read":
            got = sorted([json.dumps(x["key"]) for x in o_.get("items") or []] + [json.dumps(x["key"]) for x in o_.get("unmapped") or []])
            need(got == wo and len(set(got)) == len(got) and o_.get("n_mapped") == len(o_.get("items") or []) and o_.get("n_items") == len(wo),
                 f"O10: the OBS mapping {nm} does not cover the recomputed list exactly")
            need(all(x.get("reason") for x in o_.get("unmapped") or []), f"O10: an unmapped OBS item of {nm} without a reason")
        else:
            miss.append(f"O10: the OBS mapping {nm} ({o_.get('state')})")
        wd = sorted((int(x["id"][0]), int(x["id"][1]), x["obs"], str(x["row"])) for x in want if x["part"] == "dense")
        d_ = (L.get("dense_map") or {}).get(nm) or {}
        k_ = f"dense_map_{nm}"
        if d_.get("state") == "read" and k_ in A:
            it = A[k_]
            try:
                got = sorted((int(r_[0]), int(r_[1]), r_[2].split(" ")[0], (r_[2].split(" ")[1] if int(r_[3]) < 0 else r_[3])) for r_ in it)
            except (ValueError, IndexError):                       # a malformed record is a missing output, not an exception
                got = None
            need(got is not None and len(got) == len(wd) == d_.get("n_items") == d_.get("n_mapped") + d_.get("n_unmapped") and
                 sorted((a_, b_, c_, str(e_)) for a_, b_, c_, e_ in got) == wd and len(set(got)) == len(got), f"O11: the dense mapping {nm}")
        else:
            miss.append(f"O11: the dense mapping {nm} ({d_.get('state')})")
    if pathway is None:                                             # O12
        miss.append("O12: the pathway table is missing")
    else:
        try:
            d = _same(_norm(pathway), _norm(pathway_table(L)), 0.0, "pathway")
        except Exception as err:                                   # noqa: BLE001
            d = repr(err)
        need(d is None, f"O12: the pathway table differs from its recount from L ({d})")
        for nm in LABELLED:                                         # the chunk states recounted from the arrays' carry states
            if f"{nm}_keys" not in A or f"{nm}_carry_V" not in A or nm not in pathway:
                continue
            kx = {tuple(int(x) for x in k_): i_ for i_, k_ in enumerate(A[f"{nm}_keys"])}
            for phn, ph_ in P["phases"].items():
                for q in ("V", "Ex", "Out"):
                    cs = Counter(chunk_state([str(A[f"{nm}_carry_{q}"][kx[(p_, j_)]]) for j_ in range(1, N_CANON)]) if all((p_, j_) in kx for j_ in range(1, N_CANON))
                                 else None for p_ in ph_["chunks"])               # an unread chunk has no state, as in L
                    need(_counts(cs) == ((pathway.get(nm) or {}).get(phn) or {}).get("chunks", {}).get(q), f"O12: {nm} {phn} chunk counts of {q} against the arrays")
                need(sum(((pathway.get(nm) or {}).get(phn) or {}).get("boundaries", {}).get("V", {}).values()) == len(ph_["boundaries"]),
                     f"O12: {nm} {phn}'s boundary counts do not sum to the population")
    tc = L.get("T_c") or {}                                         # O13
    ta = tc.get("arms") or {}
    need(set(ta) == set(ARMS) and all(len(v_) == len(ENDPOINT_PARENTS) for v_ in ta.values()), "O13: T_c per arm")
    tcc = tc.get("comparisons") or {}
    need(set(tcc) == set(COMPARISONS) and all(set(tcc[nm]) == set(ta.get(x_) or {}) and all(tcc[nm][e_] == ta[x_][e_] - ta[y_][e_] for e_ in tcc[nm])
                                               for nm, (x_, y_) in COMPARISONS.items() if nm in tcc and x_ in ta and y_ in ta), "O13: T_c per comparison (x - y)")
    if E is not None:
        bad = []
        for arm in ARMS:
            for it in (E.get(arm) or E.get("runs", {}).get(arm, {}).get("items") or []):
                if it.get("id") != "T_c" or arm not in (it.get("values") or {}):
                    continue
                got_ = (ta.get(arm) or {}).get(next((e_ for e_ in (ta.get(arm) or {}) if abs(float(e_) - float(it["e"])) <= 1e-9), None)) \
                    if "e" in it else None
                if got_ is None or not abs(float(got_) - float(it["values"][arm])) <= 1e-12:
                    bad.append((arm, it.get("e")))
        n_e = sum(1 for arm in ARMS for it in (E.get(arm) or E.get("runs", {}).get(arm, {}).get("items") or []) if it.get("id") == "T_c")
        need(n_e > 0 and not bad, f"O13: T_c against E's {n_e} T_c items: {len(bad)} differ (first {bad[:1]})")
    if arms is not None:
        try:
            d = _same(_norm(ta), _norm(t_c_output(arms)["arms"]), 1e-15, "T_c")
        except Exception as err:                                   # noqa: BLE001
            d = repr(err)
        need(d is None, f"O13: T_c differs from its recount ({d})")
    for arm in ARMS:                                                # O14
        za = (Z.get("arms") or {}).get(arm) or {}
        need(all("tol" in g_ for g_ in (za.get("gates") or {}).values()) and all("tol" in (za.get(q) or {}) for q in ("z4", "z5", "z7", "z8", "z11"))
             and all("tol" in f_ for f_ in ((za.get("z9") or {}).get("families") or {}).values()), f"O14: {arm}'s gate tolerances")
    need(all("tol" in (pc or {}) for pc in (Z.get("pairs") or {}).values()), "O14: the pairs' tolerances (Z3c)")
    need(all("tol" in ((comps.get(nm) or {}).get("recomposition") or {}) for nm in COMPARISONS if (comps.get(nm) or {}).get("state") == "read"),
         "O14: Z6's tolerance")
    need("tol" in (Z.get("halves") or {}), "O14: Z10's tolerance")
    if arms is not None:                                            # O15: the regime per arm recounted
        for arm in ARMS:
            try:
                d = _same(_norm((L.get("regime") or {}).get(arm)), _norm(regime_arm(arms[arm])), 1e-15, f"regime.{arm}")
            except Exception as err:                                   # noqa: BLE001
                d = repr(err)
            need(d is None, f"O15: {arm}'s regime differs from its recount ({d})")
    Rr = L.get("R")                                                 # O16
    need(isinstance(Rr, dict) and "state" in Rr and "by_comparison" in Rr, "O16: R is missing or incomplete")
    if isinstance(Rr, dict) and "state" in Rr:
        try:
            need(reproduction(comps)["state"] == Rr["state"], "O16: R's state differs from its recount")
        except Exception as err:                                   # noqa: BLE001
            miss.append(f"O16: R cannot be recounted ({err!r})")
    typed = dict(state=str, n=int, by_comparison=dict, by_family=dict, findings=list, n_findings=int, expected=dict)
    need(isinstance(R2, dict) and all(isinstance(R2.get(k_), t_) and not isinstance(R2.get(k_), bool) for k_, t_ in typed.items())
         and all(isinstance((v_ or {}).get("n"), int) for v_ in (R2.get("by_comparison") or {}).values())
         and all(isinstance(v_, int) for v_ in (R2.get("expected") or {}).values()), "O16: R2 is missing, incomplete or not of its registered types")
    need(isinstance(Rr, dict) and isinstance(Rr.get("state"), str) and isinstance(Rr.get("by_comparison"), dict) and isinstance(Rr.get("where", []), list),
         "O16: R's parts are not of their registered types")
    for a_ in ARMS:
        if a_ not in (carried.get("events") or {}):
            miss.append(f"carried: events {a_}")
    return dict(complete=not miss, missing=miss)

ENDPOINT_PARENTS = (24, 36, 48, 60, 73, 76, 78, 80)


# ==== R2, the regression against W4b-2p's attempt 3 (W4b-2f §9-6) =========================================================================
R2_EXPECTED = ("(a) L_KQ and L_TQ lose their classifications", "(b) the fate rule restored to W4b-2p §4.2", "(c) shares wherever D != 0",
               "(d) suppression on invalid evidence", "(e) the scoring", "(f) new outputs")


BELOW_OLD = "undefined (supply below the floor)"                     # W4b-2p attempt 3's state for 0 < |D| < the floor
R2_ALIAS = {"prop_m3/d": "prop_m3d"}                                # a field renamed in W4b-2f's attempt 1 (its unit spelling only)
R2_EXCLUDED = {"provenance", "start", "end", "power", "outcome", "attempt", "package", "prereg", "stage", "consumed", "reads", "cost", "units", "wall_s",
               "arrays", "arrays_schema", "tests", "deviation", "why", "n_why"}


R2_TEXT = {"why", "reason", "note", "source", "error", "unavailable"} # explanatory text fields: no value (§8-3 item 2, clarified)
R2_IDS = {"comparisons.*.boundaries": "p", "comparisons.*.fine": "j", "comparisons.*.increments": "p", "comparisons.*.windows_parent.*.trajectory": "p",
          "halves.rows": "parent", "obs.*.items": "key", "obs.*.unmapped": "key", "host_paths.*.n_steps": "p",
          "host_common.at": ("p", "t_d"), "host_paths.*.at": ("p", "t_d")}   # §8-3 item 2, §8-4 item 1: the identities
CLS_SEG = ("fates", "carry", "row_fates", "regime.label", "labels", "label", "fate", "chunks", "labels_tot", "fates_tot")   # (a), §8-3


def _flatten(x, ipath, ppath, out, dups, top=True):
    """Every leaf of a record by its identity path: list entries by their identity field (p, parent, j, key, id), vectors element by
    element. `ppath` is the units pattern (UNIT_PATHS's syntax). Duplicate identities are listed."""
    if isinstance(x, dict):
        for kk, v_ in x.items():
            if kk in R2_TEXT or (top and (kk in CONDUCT_KEYS or kk == "wall_s")):   # §9-6: wall times excluded
                continue
            k_ = str(kk).replace(".", "_")
            _flatten(v_, f"{ipath}.{kk}" if ipath else str(kk), f"{ppath}.{k_}" if ppath else k_, out, dups, False)
        return
    if isinstance(x, list):
        if x and all(isinstance(e_, dict) for e_ in x):
            import fnmatch
            f_ = next((fv for pat, fv in R2_IDS.items() if fnmatch.fnmatchcase(ppath, pat)), None)
            fs = (f_,) if isinstance(f_, str) else f_
            if fs is not None and not all(all(q in e_ for q in fs) for e_ in x):
                fs = None
            seen = set()
            for n_, e_ in enumerate(x):
                if fs:
                    idv = json.dumps(e_[fs[0]] if len(fs) == 1 else [e_[q] for q in fs], default=_jd)
                    lab = f"{ipath}[{','.join(fs)}={idv}]"
                else:
                    lab = f"{ipath}[{n_}]"
                if lab in seen:
                    dups.append(lab)
                    continue
                seen.add(lab)
                _flatten(e_, lab, f"{ppath}[]", out, dups, False)
            return
        for n_, e_ in enumerate(x):                                # vectors (and nested vectors) of scalars: each element one value
            if isinstance(e_, (dict, list)):
                _flatten(e_, f"{ipath}[{n_}]", ppath, out, dups, False)
            else:
                out[f"{ipath}[{n_}]"] = (e_, ppath)
        return
    out[ipath] = (x, ppath)


def _tol_of(unit):
    u_ = str(unit or "")
    if u_.startswith("L") or u_.startswith("ratio"):                  # §8-4 item 2: mm and the items' own units exactly
        return 1e-12
    if u_.startswith("m3") or u_.startswith("d") and not u_.startswith("dimensionless"):
        return 1e-15
    return None


def _num(v_):
    return isinstance(v_, (int, float)) and not isinstance(v_, bool)


def _eq(a, b, tol):
    if _num(a) and _num(b):
        if a != a and b != b:
            return True
        return (a == b) if tol is None else abs(float(a) - float(b)) <= tol
    return l2._norm(a) == l2._norm(b)


def _node(rec, ipath):
    """The record node whose identity path is the prefix `ipath` (the inverse of _flatten, for the fate and share contexts)."""
    x = rec
    for seg in re.findall(r"[^.\[\]]+|\[[^\]]*\]", ipath):
        if seg.startswith("["):
            body = seg[1:-1]
            if "=" in body and isinstance(x, list):
                f_, v_ = body.split("=", 1)
                x = next((e_ for e_ in x if json.dumps(e_.get(f_), default=_jd) == v_), None)
            elif isinstance(x, list):
                x = x[int(body)] if int(body) < len(x) else None
            else:
                return None
        else:
            x = x.get(seg) if isinstance(x, dict) else None
        if x is None:
            return None
    return x


def _context(L, ipath):
    """W4b-2f's own (dQ, D, floor) in m3 for a fate or share leaf of L's record; None where the leaf has no registered context."""
    m = re.match(r"^(.*)\.(fates|carry)\.(V|Ex|Out)(\.share)?$", ipath)
    if m:
        node = _node(L, m.group(1))
        tot = (node or {}).get("tot") if isinstance(node, dict) else None
        if not isinstance(tot, dict):
            return None
        dq = dict(V=tot.get("dV"), Ex=tot.get("dEx"), Out=tot.get("dOut"))[m.group(3)]
        D = tot.get("D")
        return None if dq is None or D is None else (float(dq) / LITRE, float(D) / LITRE, B_F)
    m = re.match(r"^(.*)\.row_fates\.(V|Ex)\[(\d+)\]$", ipath)
    if m:
        node = _node(L, m.group(1))
        vals = (((node or {}).get("rows") or {}).get("values") or {}) if isinstance(node, dict) else {}
        r_ = int(m.group(3))
        try:
            dq = vals["dV"][r_] if m.group(2) == "V" else -vals["e"][r_]
            return float(dq) / LITRE, float(vals["D"][r_]) / LITRE, B_R
        except (KeyError, IndexError, TypeError):
            return None
    m = re.match(r"^obs\.(S_HC|S_QH)\.items\[key=(.*)\]\.fate$", ipath)
    if m:
        it = next((x for x in ((L.get("obs") or {}).get(m.group(1)) or {}).get("items") or [] if json.dumps(x.get("key"), default=_jd) == m.group(2)), None)
        lc = dict(S_HC="L_HC", S_QH="L_QH")[m.group(1)]
        if not isinstance(it, dict) or "p" not in it:
            return None
        b_ = _node(L, f"comparisons.{lc}.boundaries[p={json.dumps(it['p'])}]")
        if not isinstance(b_, dict):
            return None
        row = it.get("row") if it.get("level") == "row" else None
        if it.get("family") in ("V_F", "depth_mm"):                 # V's fate at the boundary (W4b-2p §13-4)
            return _context(L, f"comparisons.{lc}.boundaries[p={json.dumps(it['p'])}]" + (f".row_fates.V[{int(row)}]" if row is not None else ".fates.V"))
        D = (b_["rows"]["values"]["D"][int(row)] if row is not None else b_["tot"]["D"]) / LITRE
        return float(it["d"]), float(D), (B_R if row is not None else B_F)
    return None


def _array_ctx(A, nm, q):
    """(dQ, D, floor) arrays for a comparison's fate or share array (rows or totals)."""
    try:
        if q.startswith("rows_"):
            Dr = A[f"{nm}_rows_ddel"] + A[f"{nm}_rows_l"]
            dq = A[f"{nm}_rows_dV"] if q.endswith("_V") else -A[f"{nm}_rows_e"]
            return dq, Dr, B_R
        dq = dict(V=A[f"{nm}_dV"], Ex=-A[f"{nm}_e"], Out=-A[f"{nm}_o"])[q.split("_")[-1]]
        return dq, A[f"{nm}_D"], B_F
    except KeyError:
        return None


def _b_ok(ours, theirs, dq, D, floor):
    """(b): W4b-2p's below-floor state, and W4b-2f's equal to the registered rule on W4b-2f's own values."""
    if theirs != BELOW_OLD or dq is None or D is None:
        return False
    if not ((0.0 < abs(D) < floor) or D == 0.0):
        return False
    return ours == fate_state(dq, D, floor)


def _c_ok(ours, theirs, dq, D, floor):
    """(c): W4b-2p wrote no share, and W4b-2f's equals dQ / D within 1e-12, with 0 < |D| < the floor."""
    none_t = theirs is None or (isinstance(theirs, float) and theirs != theirs)
    if not none_t or dq is None or D is None or not (0.0 < abs(D) < floor) or not _num(ours) or not np.isfinite(ours):
        return False
    return abs(float(ours) - dq / D) <= 1e-12


R2_MOVED = (("host_paths.common_C_H.", "host_common."),)            # W4b-2p's place -> W4b-2f's (§8-3 clarified)


def _agg_expected(L, A, ip):
    """§8-3 clarified: an aggregate of fate states -- W4b-2f's own count (or share) for the leaf, from its own states; None otherwise."""
    m = re.match(r"^comparisons\.(\w+)\.dense\.fates_tot\.(V|Ex|Out)\.(.+)$", ip)
    if m and f"{m.group(1)}_fate_{m.group(2)}" in A:
        return int(np.sum(A[f"{m.group(1)}_fate_{m.group(2)}"] == m.group(3)))
    m = re.match(r"^obs\.(S_HC|S_QH)\.by_fate\.(.+)$", ip)
    if m:
        return sum(1 for x in ((L.get("obs") or {}).get(m.group(1)) or {}).get("items") or [] if str(x.get("fate")) == m.group(2))
    m = re.match(r"^dense_map\.(S_HC|S_QH)\.by_fate\.(.+)$", ip)
    if m and f"dense_map_{m.group(1)}" in A:
        return int(np.sum(A[f"dense_map_{m.group(1)}"][:, 5] == m.group(2)))
    m = re.match(r"^dense_map\.(S_HC|S_QH)\.fed_share$", ip)
    if m and f"dense_map_{m.group(1)}" in A:
        n_ = ((L.get("dense_map") or {}).get(m.group(1)) or {}).get("n_items") or 0
        return (int(np.sum(A[f"dense_map_{m.group(1)}"][:, 5] == "fed")) / n_) if n_ else None
    return None


def r2(L, Z, A, bdir=None):
    """W4b-2f §9-6 with §8-3 item 2: one generic comparison of every leaf of L's record, Z's record and every array with W4b-2p's attempt
    3, matched by identity over the union of both; tolerances by the leaf's unit; the expected classes per leaf, checked against
    W4b-2f's own values; a duplicate identity and a baseline field not written by W4b-2f are findings."""
    bdir = bdir or baseline_dir()
    try:
        with open(os.path.join(bdir, "W4b2p_L.json")) as f_:
            BL = json.load(f_)
        with open(os.path.join(bdir, "W4b2p_Z.json")) as f_:
            BZ = json.load(f_)
        BA = np.load(os.path.join(bdir, "W4b2p_L_arrays.npz"), allow_pickle=False)
        with open(os.path.join(bdir, "W4b2p_summary.json")) as f_:
            BS = json.load(f_)
    except Exception as err:                                       # noqa: BLE001 -- unread: Q2 unscored
        return dict(state=f"unread ({err!r})", n=0, by_comparison={}, by_family={}, where=[], findings=[], expected={})
    where, findings, by_c, by_f, expected = [], [], Counter(), Counter(), Counter()
    EA, EB, EC, EF = R2_EXPECTED[0], R2_EXPECTED[1], R2_EXPECTED[2], R2_EXPECTED[5]

    def unexp(comp, fam, ident):
        by_c[comp] += 1
        by_f[fam] += 1
        if len(where) < 20:
            where.append(dict(comparison=comp, family=fam, id=str(ident)[:120]))

    def cls_of_KQ(ipath):
        return re.match(r"^comparisons\.(L_KQ|L_TQ)\.", ipath) is not None and any(f".{w_}" in ipath for w_ in CLS_SEG)

    for rec_o, rec_t, nmr in ((L, BL, "L"), (Z, BZ, "Z")):
        fo, ft, do, dt = {}, {}, [], []
        _flatten(rec_o, "", "", fo, do)
        _flatten(rec_t, "", "", ft, dt)
        for d_ in do:
            findings.append(dict(comparison=nmr, id=d_, why="a duplicate identity in W4b-2f's record"))
        for d_ in dt:
            findings.append(dict(comparison=nmr, id=d_, why="a duplicate identity in W4b-2p's record"))
        moved = set()
        for ip, (vt, pp) in ft.items():
            ip_o, tf = ip, None
            if ip not in fo:
                for old, newk in R2_ALIAS.items():
                    if ip.endswith("." + old) and ip[:-len(old)] + newk in fo:
                        ip_o = ip[:-len(old)] + newk
                for old, newk in R2_MOVED:                         # §8-3 clarified: fields W4b-2f moved or redefined
                    if ip.startswith(old) and newk + ip[len(old):] in fo:
                        ip_o = newk + ip[len(old):]
                mx = re.match(r"^(.*\.extrema\.[^.]+)\.(max_abs_L|at)(\[\d+\])?$", ip)
                if mx:
                    cand = f"{mx.group(1)}.cumulative.{'value_L' if mx.group(2) == 'max_abs_L' else 'at'}{mx.group(3) or ''}"
                    if cand in fo:
                        ip_o, tf = cand, (abs if mx.group(2) == "max_abs_L" else None)
            if ip_o != ip:
                moved.add(ip_o)
            agg = _agg_expected(L, A, ip) if nmr == "L" else None
            if ip_o not in fo:
                if nmr == "L" and cls_of_KQ(ip):
                    expected[EA] += 1
                elif agg is not None and agg == 0:
                    expected[EB] += 1                              # a state that the restored rule no longer gives: W4b-2f's count is 0
                else:
                    findings.append(dict(comparison=nmr, id=ip, why="a baseline field not written by W4b-2f"))
                continue
            vo, pp_o = fo[ip_o]
            if tf is not None and _num(vo):
                vo = tf(vo)
            if _eq(vo, vt, _tol_of(unit_of(pp_o))):
                continue
            if agg is not None and _num(vo) and np.isfinite(vo) and abs(float(vo) - float(agg)) <= 1e-12:
                expected[EB] += 1                                  # an aggregate of fate states, equal to W4b-2f's own count
                continue
            comp = ip.split(".")[1].split("[")[0] if ip.startswith("comparisons.") else nmr
            fam = f"{nmr}:{ip.split('.')[0].split('[')[0]}"
            if nmr == "L" and (ip.endswith(".fate") or ".fates." in ip or ".row_fates." in ip):
                ctx = _context(L, ip_o)
                if ctx is not None and _b_ok(vo, vt, *ctx):
                    expected[EB] += 1
                    continue
            if nmr == "L" and ip.endswith(".share") and ".carry." in ip:
                ctx = _context(L, ip_o)
                if ctx is not None and _c_ok(vo, vt, *ctx):
                    expected[EC] += 1
                    continue
            unexp(comp, fam, ip)
        for ip in fo:
            if ip not in ft and ip not in moved and not any(ip.endswith("." + nw) and ip[:-len(nw)] + old in ft for old, nw in R2_ALIAS.items()):
                agg = _agg_expected(L, A, ip) if nmr == "L" else None
                v_ = fo[ip][0]
                if agg is None:
                    expected[EF] += 1
                elif _num(v_) and np.isfinite(v_) and abs(float(v_) - float(agg)) <= 1e-12:
                    expected[EB] += 1                              # a restored state's count, equal to W4b-2f's own (§8-4 item 2)
                else:
                    unexp(nmr, f"{nmr}:aggregates", ip)            # not a finite number equal to W4b-2f's own count
    # the arrays
    keys_o, keys_t = set(A), set(BA.files)
    idx = {}
    for nm in COMPARISONS:                                         # the comparison arrays' rows by their canonical keys
        k_ = f"{nm}_keys"
        if (k_ in A) != (k_ in keys_t):                            # §8-4 item 1: the key arrays themselves, compared
            if k_ in keys_t:
                findings.append(dict(comparison=nm, id=k_, why="a baseline array not written by W4b-2f"))
            else:
                expected[EF] += int(np.asarray(A[k_]).size)
        if k_ in A and k_ in keys_t:
            ka, kb = np.asarray(A[k_]), np.asarray(BA[k_])
            if ka.dtype.kind not in "iu" or ka.shape != kb.shape or not np.array_equal(ka, kb):
                unexp(nm, "A:keys", (k_, "type, shape or values"))
            io = {tuple(int(x) for x in q): i_ for i_, q in enumerate(A[k_])}
            it = {tuple(int(x) for x in q): i_ for i_, q in enumerate(BA[k_])}
            if len(io) != len(A[k_]):
                findings.append(dict(comparison=nm, id=k_, why="a duplicate identity in W4b-2f's arrays"))
            if len(it) != len(BA[k_]):
                findings.append(dict(comparison=nm, id=k_, why="a duplicate identity in W4b-2p's arrays"))
            for q in sorted(set(io) ^ set(it)):
                unexp(nm, "A:keys", (k_, q))
            com = sorted(set(io) & set(it))
            idx[nm] = (np.array([io[q] for q in com], int), np.array([it[q] for q in com], int), com)
    for k_ in sorted(keys_o | keys_t):
        if k_.endswith("_keys") and k_[:-5] in COMPARISONS:
            continue
        nm = next((c_ for c_ in COMPARISONS if k_.startswith(c_ + "_")), None)
        if k_ not in keys_o:
            if nm in ("L_KQ", "L_TQ") and any(w_ in k_ for w_ in ("fate", "carry", "label", "share", "regime")):
                expected[EA] += int(BA[k_].size)
            else:
                findings.append(dict(comparison=nm or "arrays", id=k_, why="a baseline array not written by W4b-2f"))
            continue
        if k_ not in keys_t:
            expected[EF] += int(np.asarray(A[k_]).size)
            continue
        x, y = np.asarray(A[k_]), np.asarray(BA[k_])
        if k_.startswith("dense_map_"):                            # rows by (p, j, observable, row): label and fate
            sm = k_[len("dense_map_"):]
            lc = dict(S_HC="L_HC", S_QH="L_QH").get(sm)
            ro = {tuple(str(v_) for v_ in r_[:4]): r_ for r_ in x}
            rt = {tuple(str(v_) for v_ in r_[:4]): r_ for r_ in y}
            if len(ro) != len(x) or len(rt) != len(y):
                findings.append(dict(comparison=sm, id=k_, why="a duplicate identity in a dense mapping"))
            kx = {tuple(int(v_) for v_ in q): i_ for i_, q in enumerate(A[f"{lc}_keys"])} if lc and f"{lc}_keys" in A else {}
            for kk in sorted(set(ro) | set(rt)):
                a_, b_ = ro.get(kk), rt.get(kk)
                if a_ is None or b_ is None:
                    unexp(sm, "A:dense mapping", kk)
                    continue
                if str(a_[4]) != str(b_[4]):
                    unexp(sm, "A:dense mapping labels", kk)
                if str(a_[5]) != str(b_[5]):
                    i_ = kx.get((int(kk[0]), int(kk[1])))
                    row = int(kk[3])
                    ok = False
                    if i_ is not None:
                        if row >= 0:
                            dq = float(A[f"{lc}_rows_dV"][i_, row])
                            D = float(A[f"{lc}_rows_ddel"][i_, row] + A[f"{lc}_rows_l"][i_, row])
                            ok = _b_ok(str(a_[5]), str(b_[5]), dq, D, B_R)
                        else:
                            ok = _b_ok(str(a_[5]), str(b_[5]), float(A[f"{lc}_dV"][i_]), float(A[f"{lc}_D"][i_]), B_F)
                    if ok:
                        expected[EB] += 1
                    else:
                        unexp(sm, "A:dense mapping fates", kk)
            continue
        if nm is not None and nm in idx:
            ia, ib, com = idx[nm]
            if x.shape[:1] != A[f"{nm}_keys"].shape[:1] or y.shape[:1] != BA[f"{nm}_keys"].shape[:1]:
                unexp(nm, "A:shapes", k_)
                continue
            x, y = x[ia], y[ib]
        if x.shape != y.shape or x.dtype.kind != y.dtype.kind:
            unexp(nm or "arrays", "A:shapes", k_)
            continue
        if x.dtype.kind in "US" or x.dtype.kind == "b":
            bad = x != y
        else:
            tol = _tol_of(array_unit(k_)[0]) or 0.0
            bad = ~((np.abs(x.astype(float) - y.astype(float)) <= tol) | (np.isnan(x.astype(float)) & np.isnan(y.astype(float))))
        if not bad.any():
            continue
        q = k_[len(nm) + 1:] if nm else ""
        ctx = _array_ctx(A, nm, q) if nm and ("fate" in q or "share" in q) else None
        for pos in np.argwhere(bad):
            pos = tuple(int(v_) for v_ in pos)
            if ctx is not None:
                dq, Dd, floor = ctx
                dqv, Dv = float(dq[ia][pos]), float(Dd[ia][pos])
                if "fate" in q and _b_ok(str(x[pos]), str(y[pos]), dqv, Dv, floor):
                    expected[EB] += 1
                    continue
                if "share" in q and _c_ok(float(x[pos]), float(y[pos]), dqv, Dv, floor):
                    expected[EC] += 1
                    continue
            unexp(nm or "arrays", f"A:{q or k_.split('_')[0]}", (k_, (com[pos[0]] if nm in idx else pos[0]), pos[1:]))
    n = sum(by_c.values())
    return dict(state=("no unexpected difference" if not n and not findings else "differs"), n=n, by_comparison={k_: dict(n=v_) for k_, v_ in by_c.items()},
                by_family=dict(by_f), where=where, findings=findings[:50], n_findings=len(findings), expected=dict(expected),
                decision=dict(w4b2p_summary_as_written=(BS.get("decision") or {}).get("row"), w4b2p_record="incomplete (E1), W4b-2p record §13.4"))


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
    # §8-2 item 2 (W4b-2p §13-5's E1): Z3c on every pair, Z6 on every comparison and Z10 on the 59 halves of C_S, each operative
    miss += [f"Z3c: {nm}" for nm, pc in (Z.get("pairs") or {}).items() if not (pc or {}).get("pass_")]
    miss += [f"Z6: {nm}" for nm in COMPARISONS if not (((comps.get(nm) or {}).get("recomposition") or {}).get("pass_"))]
    hst = {r_.get("parent"): r_.get("state") for r_ in (L.get("halves") or {}).get("rows") or []}
    miss += [f"Z10: half {p_} ({hst.get(p_)})" for p_ in P["CS"] if hst.get(p_) != "read"]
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


def outcome(states):
    """W4b-2f §9-8: hit when every clause is evaluated and true; miss when one is evaluated and false; else unscored."""
    sts = list(states)
    if "miss" in sts:
        return "miss"
    return "hit" if sts and all(s_ == "hit" for s_ in sts) else "unscored"


def score_R(R):
    """W4b-2f C6: R scored from its complete per-comparison counts; any state that begins "unread" is unscored."""
    if str((R or {}).get("state", "unread")).startswith("unread"):
        cl = {f"R {nm}": "unscored" for nm in LABELLED}
    else:
        byc = R.get("by_comparison") or {}
        cl = {f"R {nm}": ("miss" if int((byc.get(nm) or {}).get("n", 0)) > 0 else "hit") for nm in sorted(set(LABELLED) | set(byc))}
    return dict(state=outcome(cl.values()), clauses=cl)


def score_halves(rows):
    """W4b-2f C6, §9-8: E4's halves per phase; an unread half of a phase's population makes only that phase's subclause unscored."""
    P = populations()
    hr = {r_["parent"]: r_ for r_ in rows}
    cl = {}
    for phn, ph_ in P["phases"].items():
        st = [hr.get(c_) or {} for c_ in ph_["chunks"]]
        if any(x.get("state") != "read" for x in st):
            cl[f"halves {phn}"] = "unscored"
            continue
        k_ = sum(1 for x in st if (x.get("labels") or {}).get("supply") == "timing-led")
        cl[f"halves {phn}"] = "hit" if 3 * k_ >= 2 * len(st) else "miss"
    return dict(state=outcome(cl.values()), clauses=cl)


CLAUSE_ARMS = dict(E2=("Cid", "H"), E3=COMPARISONS["L_HC"], E4=COMPARISONS["L_HR"], E5=COMPARISONS["L_HC"], E6=COMPARISONS["L_HC"],
                   E7=COMPARISONS["L_QH"], E8=COMPARISONS["L_RC"])    # §9-8: each Q4 clause depends on the Z of its arms


def _z_ok(Z, arm):
    za = (Z.get("arms") or {}).get(arm) or {}
    return bool(za.get("pass_")) and all(bool((za.get(g_) or {}).get("pass_")) for g_ in ("z4", "z5", "z7", "z8", "z11"))


def score_q(Z, L, cl, dec, r2res, contract, baseline_clauses=None, baseline_ok=True):
    """W4b-2f §9-7, §9-8: Q1-Q6, each by its clauses and its evidence dependencies (not by another prediction's outcome)."""
    hm = lambda ok: "hit" if ok else "miss"                        # noqa: E731
    S = {}
    c1 = {}
    for a_, za in Z["arms"].items():
        c1[f"Z0-Z3 {a_}"] = hm(all(g_["pass_"] for g_ in za["gates"].values()))
        for g_ in ("z5", "z7", "z8", "z9", "z11"):
            c1[f"{g_.upper()} {a_}"] = hm(za[g_]["pass_"])
        why4 = " ".join(za["z4"].get("why") or [])
        c1[f"Z4 scale {a_}"] = hm("scale index" not in why4)
        c1[f"Z4 cap {a_}"] = hm("binding capacity cap" not in why4)
        c1[f"Z4 capture-against-W {a_}"] = hm(za["z4"].get("capture_vs_W") is not None and za["z4"]["capture_vs_W"] <= TOL_CHUNK)
        c1[f"Z4 Sh {a_}"] = hm(za["z4"].get("sh_max") is not None and za["z4"]["sh_max"] <= TOL_CHUNK)
    for nm, pc in Z["pairs"].items():
        c1[f"Z3c {nm}"] = hm(pc["pass_"])
        rc = ((L["comparisons"].get(nm) or {}).get("recomposition") or {})
        c1[f"Z6 {nm}"] = "unscored" if not rc else hm(bool(rc.get("pass_")))
    st = {r_["parent"]: r_["state"] for r_ in L["halves"]["rows"]}
    c1["Z10 the 74 even halves read"] = hm(sum(1 for s_ in st.values() if s_ == "read") == 74)
    c1["Z10 the six odd halves unread"] = hm([p_ for p_, s_ in st.items() if s_.startswith("unread (odd")] == [74, 75, 76, 77, 78, 79])
    S["Q1"] = c1
    S["Q2"] = {"R2 finds no unexpected difference": ("unscored" if (not baseline_ok or str(r2res.get("state", "unread")).startswith("unread"))
                                                     else hm(r2res["state"] == "no unexpected difference"))}
    S["Q3"] = {"E1 passes with the fixed contract": ("unscored" if contract is None else hm(cl["E1"]["state"] == "pass"))}
    q4 = {}
    bcl = baseline_clauses or {}
    for kk in (f"E{i}" for i in range(2, 9)):
        c_ = cl[kk]
        if not all(_z_ok(Z, a_) for a_ in CLAUSE_ARMS[kk]):       # §8-2 item 6: the prerequisite failed
            q4[kk] = "unscored"
            continue
        if c_["state"] not in ("pass", "fail"):
            q4[kk] = "unscored"
            continue
        if kk == "E4":                                             # by phase subclause, with the mixed rule (§9-8)
            sh = score_halves(L["halves"]["rows"])["clauses"]
            if any(v_ == "unscored" for v_ in sh.values()):
                q4[kk] = outcome(sh.values())
                continue
        same = None
        if kk in bcl and "sub" in c_ and "sub" in bcl[kk]:
            same = all((v_.get("k"), v_.get("n")) == ((bcl[kk]["sub"].get(n_) or {}).get("k"), (bcl[kk]["sub"].get(n_) or {}).get("n"))
                       for n_, v_ in c_["sub"].items())
        q4[kk] = hm(c_["state"] == "pass") if same is None else hm(c_["state"] == "pass" and same)
        if same is None and kk not in bcl:
            q4[kk] = "unscored" if c_["state"] == "pass" else "miss"
    S["Q4"] = q4
    S["Q5"] = {"the decision row reads 'supported'": ("unscored" if contract is None else hm(dec["row"] == "supported"))}
    q6 = {}
    zok = all(Z["arms"][a_]["z7"]["pass_"] for a_ in Z["arms"])
    P = populations()
    for nm in LABELLED:                                            # every registered window is a clause; an unread one is unscored
        ws = (L["comparisons"].get(nm) or {}).get("windows") or {}
        for wn in P["windows"]:
            w_ = ws.get(wn) or {}
            q6[f"arrival recomposition {nm} {wn}"] = ("unscored" if (not zok or w_.get("state") != "read")
                                                      else hm(w_.get("arrival_recomposition_m3", np.inf) <= TOL_REC))
    for a_, za in Z["arms"].items():
        q6[f"eps prefix {a_}"] = "unscored" if not zok else hm(za["z7"].get("eps_prefix_m3", np.inf) <= TOL_CHUNK)
    S["Q6"] = q6
    nov = dict(Q1="a reproduction", Q2="a reproduction", Q3="an implementation-completeness check", Q4="a reproduction", Q5="follows",
               Q6="the arrival recomposition new; the residual a reproduction (4.49e-14 m3)")
    return {kk: dict(state=outcome(v_.values()), clauses=v_, novelty=nov[kk]) for kk, v_ in S.items()}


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
    S["P2"] = score_R(L["R"])["clauses"]                              # W4b-2f C6: complete counts; "unread (...)" unscored

    def from_clause(kk, names=None):
        c_ = cl[kk]
        if c_["state"] == "unread" or "sub" not in c_:
            return {kk: "unscored"}
        return {nm: ("unscored" if v_["state"] not in ("pass", "fail") else hm(v_["state"] == "pass")) for nm, v_ in c_["sub"].items()
                if names is None or any(s_ in nm for s_ in names)}
    zok = lambda *arms: all(Z["arms"][a_]["pass_"] for a_ in arms)                # noqa: E731
    S["P3"] = from_clause("E3") if zok("Cid", "H") else {"E3": "unscored"}
    S["P4"] = score_halves(L["halves"]["rows"])["clauses"] if zok("H", "Rh") else {"E4": "unscored"}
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
    return {kk: dict(state=outcome(cls_.values()), clauses=cls_, novelty=NOVELTY[kk]) for kk, cls_ in S.items()}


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


# ==== W4b-2f §9-11: the units by field path =====================================================================================
L_U, M3_U, D_U, CNT_U, RAT_U = "L (litres)", "m3", "d", "count", "ratio (dimensionless)"
IDX_P = "index (a parent boundary or a parent chunk)"
IDX_S = "index pair (a canonical sample [p, j])"
IDX_R = "index (a row, 0-18)"
CNT_MAP = "count (an entry of a count map keyed by its label)"
EV_D = "d (an event time, difference, sampling interval, budget or bracket bound, from the supplement's events_W3)"
ITEM_U = "the item's own unit (d_unit and b_unit: m3, or mm for depth_mm)"
# W4b-2f §9-11: [(field path pattern, unit)]. A path is the record's keys joined by "." ("[]" after a list); a key with dots is one segment with
# "_" for its dots. "*" matches one segment (fnmatch inside a segment), "**" any number. The first match gives the unit.
UNIT_PATHS = [
    # every record: the stamp, the costs, the power, the read check
    ("attempt", "index (the attempt number)"), ("n_why", CNT_U),
    ("cost.wall_s", "s"), ("cost.bytes_read", "bytes"), ("cost.peak_rss", "bytes on macOS, KiB on Linux (cost.peak_rss_unit)"),
    ("power.caffeinate.assertion_pids", "index (process ids)"), ("power.caffeinate.cpu_count", CNT_U),
    ("reads.n_archive", CNT_U), ("reads.n_external", CNT_U), ("reads.n_generated", CNT_U), ("reads.n_closure", CNT_U),
    ("reads.n_unmapped", CNT_U), ("cost.hashed_bytes", "bytes"), ("cost.hashed_files", CNT_U),
    # B and its discovery
    ("tests.counts.*", CNT_U), ("tests.returncode", "index (the exit status)"), ("discovery.seen_n", CNT_U),
    ("discovery.archive.*.size", "bytes"), ("archive.*.size", "bytes"), ("environment.env_files_n", CNT_U),
    # G
    ("historical.*", CNT_U),
    # Z: the gates (W4b-2l z_arm; tolerances under tol)
    ("arms.*.gates.Z0.*", D_U), ("arms.*.gates.Z0pp.*", M3_U), ("arms.*.gates.Z1.**", M3_U), ("arms.*.gates.Z1p.*", M3_U),
    ("arms.*.gates.Z2.*", M3_U), ("arms.*.gates.Z3.**", M3_U), ("arms.*.gates.Z3p.*", M3_U), ("arms.*.gates.pieces.*", M3_U),
    ("arms.*.z4.capture_vs_W", M3_U), ("arms.*.z4.tol.capture_vs_W", M3_U), ("arms.*.z4.sh_max", M3_U), ("arms.*.z4.tol.sh_max", M3_U),       # a removal-to-capture booking discrepancy (§8-2 item 8)
    ("arms.*.z7.**.*_m3", M3_U), ("arms.*.z7.*_m3", M3_U), ("arms.*.z7.**.*_d", D_U), ("arms.*.z7.*_d", D_U),
    ("arms.*.z7.**.prop_m3d", "m3/d"), ("arms.*.z7.prop_m3d", "m3/d"), ("arms.*.z7.n_*", CNT_U),
    ("arms.*.z8.**.*_m3", M3_U), ("arms.*.z8.*_m3", M3_U), ("arms.*.z8.**.steps_d", D_U), ("arms.*.z8.steps_d", D_U),
    ("arms.*.z9.families.*.max_m3", M3_U), ("arms.*.z9.families.*.tol", M3_U), ("arms.*.z9.families.*.n", CNT_U),
    ("arms.*.z9.families.*.missing", CNT_U),
    ("arms.*.z11.**.*_m3", M3_U), ("arms.*.z11.*_m3", M3_U), ("arms.*.z11.evidence.drain_q_hat_weight", "dimensionless (the drain law's weight)"),
    ("pairs.*.rain", M3_U), ("pairs.*.tol.rain", M3_U), ("pairs.*.t", D_U), ("pairs.*.tol.t", D_U),
    ("halves.n_read", CNT_U), ("halves.odd", IDX_P), ("halves.tol.t", D_U), ("halves.tol.*", M3_U),
    # L: the comparisons' books (W4b-2l read_comparison: litres; volumes ending _m3 in m3)
    ("comparisons.*.boundaries[].p", IDX_P), ("comparisons.*.boundaries[].t", D_U), ("comparisons.*.fine[].j", "index (a fine boundary of L_QH, 0-160)"),
    ("comparisons.*.fine[].t", D_U), ("comparisons.*.increments[].p", IDX_P),
    ("comparisons.*.*[].tot.*", L_U), ("comparisons.*.*[].rows.values.*", L_U), ("comparisons.*.*[].rows.rec", L_U),
    ("comparisons.*.*[].inv.*.*", L_U), ("comparisons.*.*[].host.satur_max", RAT_U), ("comparisons.*.*[].host.satur_sump_max", RAT_U),
    ("comparisons.*.*[].host.sump_soil", L_U), ("comparisons.*.*[].ratios.*", RAT_U), ("comparisons.*.*[].regime.*_L", L_U),
    ("comparisons.*.*[].capture_split.*_L", L_U), ("comparisons.*.*[].carry.*.share", RAT_U),
    ("comparisons.*.increments_flat_share", RAT_U), ("comparisons.*.recomposition.*_m3", M3_U), ("comparisons.*.recomposition.tol", M3_U), ("comparisons.*.regime_summary.*", CNT_U),
    ("comparisons.*.dense.n_samples", CNT_U), ("comparisons.*.dense.n_missing", CNT_U), ("comparisons.*.dense.offset_max_d", D_U),
    ("comparisons.*.dense.recomposition_m3", M3_U), ("comparisons.*.dense.chunks.*.regime_capped_n", CNT_U),
    ("comparisons.*.dense.chunks.*.counts.*.*", CNT_MAP), ("comparisons.*.dense.labels_tot.*", CNT_MAP), ("comparisons.*.dense.fates_tot.*.*", CNT_MAP),
    ("comparisons.*.windows.*.samples", IDX_S), ("comparisons.*.windows.*.chunks", IDX_P), ("comparisons.*.windows.*.n_split", CNT_U),
    ("comparisons.*.windows.*.*recomposition_m3", M3_U), ("comparisons.*.windows.*.**.*_L", L_U),
    ("comparisons.*.windows.*.extrema.**.at", IDX_S),
    ("comparisons.*.windows_parent.*.entry.**", L_U), ("comparisons.*.windows_parent.*.exit.**", L_U), ("comparisons.*.windows_parent.*.increment.*", L_U),
    ("comparisons.*.windows_parent.*.trajectory[].p", IDX_P), ("comparisons.*.windows_parent.*.trajectory[].tot.*", L_U),
    ("comparisons.*.windows_parent.*.extrema.*.max", L_U), ("comparisons.*.windows_parent.*.extrema.*.at", IDX_P),
    # L: the halves, the OBS and dense mappings, the host paths, the regime, the reproduction, T_c, the residuals, the arrays
    ("halves.rows[].parent", IDX_P), ("halves.rows[].t_h", D_U), ("halves.rows[].t_h_d", D_U), ("halves.rows[].units_us", "µd (1e-6 d)"),
    ("halves.rows[].tot.*", L_U), ("halves.rows[].rows.values.*", L_U), ("halves.rows[].dX.*", L_U), ("halves.rows[].dX_L.*", L_U),
    ("halves.rows[].carry.*.share", RAT_U),
    ("obs.*.items[].d", ITEM_U), ("obs.*.items[].b", ITEM_U), ("obs.*.items[].floor_L", L_U), ("obs.*.items[].p", IDX_P), ("obs.*.items[].row", IDX_R),
    ("obs.*.items[].parts.*", L_U), ("obs.*.items[].components.*", L_U), ("obs.*.n_items", CNT_U), ("obs.*.n_mapped", CNT_U), ("obs.*.by_*.*", CNT_MAP),
    ("obs.*.unmapped_by_family.*", CNT_MAP),
    ("depth.max_mm", "mm"), ("depth.n", CNT_U),
    ("dense_map.*.n_*", CNT_U), ("dense_map.*.endpoint_items", CNT_U), ("dense_map.*.max_diff_m3", M3_U), ("dense_map.*.max_diff_mm", "mm"),
    ("dense_map.*.fed_share", RAT_U), ("dense_map.*.by_*.*", CNT_MAP),
    ("host_paths.*.chunks", IDX_P), ("host_paths.*.n_steps[].p", IDX_P), ("host_paths.*.n_steps[].n", CNT_U),
    ("host_common.n", CNT_U), ("host_common.at[].p", IDX_P), ("host_common.at[].t_d", D_U), ("host_common.at[].*_L", L_U),
    ("regime.*.*_m3", M3_U), ("regime.*.capped_*", CNT_U),
    ("R.by_comparison.*.n", CNT_U), ("R.n_where", CNT_U), ("R.max_term_diff_L", L_U), ("R.where[].p", IDX_P), ("R.where[].ours", L_U),
    ("R.where[].theirs", L_U),
    ("T_c.arms.*.*", M3_U), ("T_c.comparisons.*.*", M3_U),
    ("residual.*.*_L", L_U), ("rc_dense_max_L", L_U), ("arrays.n", CNT_U), ("arrays_schema.*.shape", "count (the length of each dimension)"),
    # S
    ("decision.clauses.*.sub.*.k", CNT_U), ("decision.clauses.*.sub.*.n", CNT_U), ("decision.clauses.*.sub.*.share", RAT_U),
    ("decision.clauses.*.*_L", L_U), ("R2.n", CNT_U), ("R2.n_findings", CNT_U), ("R2.by_*.**", CNT_U), ("R2.expected.**", CNT_U), ("R2.findings[].id", IDX_P),
    ("carried.events.*[].b", EV_D), ("carried.events.*[].t_base", EV_D), ("carried.events.*[].t_arm", EV_D), ("carried.events.*[].diff", EV_D),
    ("carried.events.*[].dt_base", EV_D), ("carried.events.*[].dt_arm", EV_D), ("carried.events.*[].lo", EV_D), ("carried.events.*[].hi", EV_D),
    ("carried.events.*[].width", EV_D), ("carried.events.*[].row", IDX_R), ("carried.residual.*.*_L", L_U),
    ("pathway.**", CNT_MAP), ("qualifiers.windows.*.*.opposed_V", IDX_S),
]
# W4b-2f §9-11: [(array key pattern, unit, columns)] for L's arrays (fnmatch on the key; the first match).
ARRAY_UNITS = [
    ("*_keys", IDX_S, "[p, j]"), ("*_t_x", D_U, "the x arm's time at the sample"), ("*_t_y", D_U, "the y arm's time at the sample"),
    ("L_*_rows_share_*", RAT_U, "rows 0-18"), ("L_*_share_*", RAT_U, "the total"),
    ("L_*_rows_fate_*", "state (text)", "rows 0-18"), ("L_*_rows_label", "state (text)", "rows 0-18"),
    ("L_*_fate_*", "state (text)", "the total"), ("L_*_carry_*", "state (text)", "the total"), ("L_*_label_tot", "state (text)", "the total"),
    ("L_*_regime", "state (text)", "the total"),
    ("L_*_rows_*", M3_U, "rows 0-18 (x - y)"), ("L_*", M3_U, "the total (x - y)"),
    ("m46_*_t", D_U, "the sample times"), ("m46_*_off", "index (each chunk's first sample)", "chunks 0..n"),
    ("m46_*_eps_step", M3_U, "rows 0-18, per substep"), ("m46_*", M3_U, "rows 0-18, per sample"),
    ("regime_*_canon", "flag (the cap binds on a substep)", "[parent, canonical interval, row]"),
    ("host_common_t", D_U, "the common host step ends"), ("host_common_*", M3_U, "from the parent's start; _C, _H and _d = H - C; rows 0-18 or the domain"),
    ("host_*_t", D_U, "the absolute host step ends"), ("host_*_W", M3_U, "the sump pond at each step end, rows 0-18"),
    ("host_*_dom_*", M3_U, "per host step, the domain"), ("host_*", M3_U, "per host step, rows 0-18"),
    ("dense_map_*", "text (the item records)", "the dense item records"),
]


def array_unit(key):
    import fnmatch
    for pat, unit, cols in ARRAY_UNITS:
        if fnmatch.fnmatchcase(key, pat):
            return unit, cols
    return None, None


def _seg_match(pat, path):
    import fnmatch
    ps, xs = pat.split("."), path.split(".")

    def m(i, j):
        if i == len(ps):
            return j == len(xs)
        if ps[i] == "**":
            return any(m(i + 1, k) for k in range(j, len(xs) + 1))
        return j < len(xs) and fnmatch.fnmatchcase(xs[j], ps[i]) and m(i + 1, j + 1)
    return m(0, 0)


def unit_of(path):
    for pat, unit in UNIT_PATHS:
        if _seg_match(pat, path):
            return unit
    return None


def _is_numeric(v_):
    """A number, or a (nested) list of numbers and nulls holding at least one number."""
    if isinstance(v_, bool):
        return False
    if isinstance(v_, (int, float, np.integer, np.floating)):
        return True
    if isinstance(v_, (list, tuple)) and v_:
        leaves = []

        def flat(x):
            if isinstance(x, (list, tuple)):
                return all(flat(e_) for e_ in x)
            leaves.append(x)
            return x is None or (isinstance(x, (int, float, np.integer, np.floating)) and not isinstance(x, bool))
        return flat(v_) and any(x is not None for x in leaves)
    return False


def units_check(rec):
    """Every numeric leaf of a record has a unit in UNIT_PATHS, by its path (the record's own "units" entry excepted)."""
    miss = set()

    def walk(x, path):
        if isinstance(x, dict):
            for kk, v_ in x.items():
                k_ = str(kk).replace(".", "_")                     # a key that is a file path or a name with dots is one segment
                p_ = f"{path}.{k_}" if path else k_
                if _is_numeric(v_):
                    if unit_of(p_) is None:
                        miss.add(p_)
                else:
                    walk(v_, p_)
        elif isinstance(x, (list, tuple)):
            for v_ in x:
                walk(v_, f"{path}[]")
    walk({kk: v_ for kk, v_ in rec.items() if kk != "units"} if isinstance(rec, dict) else rec, "")
    return sorted(miss)


# ==== provenance, the binding and the read check (W4b-2f §9-5) =================================================================
def provenance(argv=None):
    return dict(package=PACKAGE, git_head=_git("rev-parse", "HEAD"), driver_sha256=_sha(os.path.abspath(__file__)),
                argv=list(argv if argv is not None else sys.argv), python=sys.version.split()[0], numpy=np.__version__)


_DIST_INDEX = None


def _dist_index():
    """Each installed distribution's files, by absolute path (importlib.metadata). The metadata is read with the read hook paused: it
    maps files to distributions and is not an input."""
    global _DIST_INDEX
    if _DIST_INDEX is None:
        import importlib.metadata as im
        idx, vers = {}, {}
        with paused():
            for d_ in im.distributions():
                nm = (d_.metadata.get("Name") or "?").lower()
                vers[nm] = d_.version
                for f_ in d_.files or []:
                    try:
                        idx[os.path.abspath(str(d_.locate_file(f_)))] = nm
                    except Exception:                              # noqa: BLE001 -- an unlocatable file is unmapped
                        pass
        _DIST_INDEX = (idx, vers)
    return _DIST_INDEX


def all_env_versions():
    """B: the version of every installed distribution (W4b-2f §9-5)."""
    return dict(sorted(_dist_index()[1].items()))


def env_unmapped(paths):
    """The environment files that no installed distribution claims (W4b-2f §9-5)."""
    idx, _v = _dist_index()
    return sorted(os.path.abspath(p_) for p_ in paths if os.path.abspath(p_) not in idx)


def env_versions(paths):
    """The distributions that the given environment files belong to, with their versions; files no distribution claims are
    counted as unmapped."""
    idx, vers = _dist_index()
    out, unmapped = {}, 0
    for p_ in paths:
        nm = idx.get(os.path.abspath(p_))
        if nm is None:
            unmapped += 1
        else:
            out[nm] = vers[nm]
    out["_unmapped_n"] = unmapped
    return out


GEN_FILES = dict(B=f"{STAGE_JSON['B']}.json", B_discovery=f"{STAGE_JSON['B']}_discovery.json", B_junit=f"{STAGE_JSON['B']}_tests_junit.xml",
                 G=f"{STAGE_JSON['G']}.json", Z=f"{STAGE_JSON['Z']}.json", L=f"{STAGE_JSON['L']}.json", arrays=ARRAYS, S=f"{STAGE_JSON['S']}.json")
STAGE_READS = dict(B=(), G=("B", "B_discovery", "B_junit"), Z=("B", "G"), L=("B", "G", "Z"), S=("B", "B_discovery", "B_junit", "G", "Z", "L", "arrays"))   # §9-5, §8-2


def _check_reads(rec_, B, G, out, stage):
    """W4b-2f §9-5 with §8-2 item 5: (1) every scientific archive input read is in G's hashes (B's inventory for G itself) and unchanged;
    (2) a generated record is admitted only at its exact path in this stage's own list; (3) every external read is in a registered
    class: B's closure (hashed against B), the frozen review documents, the environment (with B's versions; an unmapped environment
    file only under sys.prefix or sys.base_prefix) and the named system files."""
    root_ = os.path.abspath(ROOT) + os.sep
    out_ = os.path.abspath(out) + os.sep
    allowed = {os.path.abspath(os.path.join(out, GEN_FILES[k_])) for k_ in STAGE_READS.get(stage, ())}
    inv = ((B or {}).get("discovery") or {}).get("archive") or {}
    gh = (G or {}).get("hashes") if G is not None else None
    closure = {os.path.abspath(f_) for f_ in (((B or {}).get("closure") or {}).get("files") or [])}
    frozen_repo = {os.path.abspath(os.path.join(FROZEN_REPO_ROOT, r_)) for r_ in FROZEN_REPO}
    bad, ext = [], []
    n_arch = n_gen = n_clos = 0
    for p_ in sorted(rec_.seen):
        if p_.startswith(out_):
            if p_ in allowed:
                n_gen += 1
            else:
                bad.append(f"an undeclared generated record for stage {stage}: {p_}")
            continue
        if p_ in closure:
            n_clos += 1
            continue
        if p_.startswith(root_):
            n_arch += 1
            if gh is None:
                if p_ not in inv:
                    bad.append(f"an archive file not in B's inventory: {p_}")
            elif p_ not in gh:
                bad.append(f"an archive file that G did not hash: {p_}")
            elif os.path.isfile(p_) and _sha(p_) != gh[p_]:
                bad.append(f"an archive file whose hash changed since G: {p_}")
            continue
        if p_ in frozen_repo:
            continue
        ext.append(p_)
    cls = classify_opened(ext, ROOT, sorted(closure))
    bad += [f"an external read outside the registered classes: {p_}" for p_ in cls["other"] + cls["repo_not_in_closure"]]
    bv = ((B or {}).get("environment") or {}).get("versions") or {}
    vers = {nm: v_ for nm, v_ in env_versions(cls["env"]).items() if nm != "_unmapped_n"}
    for nm, v_ in vers.items():
        if bv.get(nm) != v_:
            bad.append(f"the environment's version of {nm} is {v_}, B recorded {bv.get(nm)}")
    um = env_unmapped(cls["env"])
    pre = tuple(os.path.abspath(x) + os.sep for x in (sys.prefix, sys.base_prefix))
    bad += [f"an unmapped environment file outside sys.prefix and sys.base_prefix: {p_}" for p_ in um if not p_.startswith(pre)]
    if bad:
        raise Refuse(f"{stage} refuses: {len(bad)} binding problems (first: {bad[0]})")
    return dict(n_archive=n_arch, n_generated=n_gen, n_closure=n_clos, n_external=len(ext), versions=vers, unmapped=um, n_unmapped=len(um))   # §8-3 item 3


def _costs(rec_, t0):
    """W4b-2f §9-12: the wall time, the bytes of the files read and the peak memory of the stage's process."""
    import resource
    nb = 0                                                         # the scope is stated in the record (§8-2 item 9)
    for p_ in rec_.seen:
        try:
            nb += os.path.getsize(p_) if os.path.isfile(p_) else 0
        except OSError:
            pass
    rss = int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    return dict(wall_s=float(time.perf_counter() - t0), bytes_read=int(nb), peak_rss=rss, peak_rss_unit=("bytes" if sys.platform == "darwin" else "KiB"),
                bytes_read_scope=("the sizes of the distinct files this process opened for reading under the read hook, each counted once: "
                                  "not the actual I/O; the paused hashing (G's directory digests and the producer inventory) and the "
                                  "subprocesses (B's discovery and tests) excluded"))


def _verify_frozen():
    why = []
    for rel, sha in FROZEN_ARCHIVE.items():
        p_ = os.path.join(ROOT, rel)
        now = _sha(p_) if os.path.isfile(p_) else None
        if now != sha:
            why.append(f"frozen hash: {rel} is {now}, not {sha}")
    for rel, sha in FROZEN_REPO.items():
        p_ = os.path.join(FROZEN_REPO_ROOT, rel)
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
        now = _sha(f_) if os.path.isfile(f_) else None             # read under the hook: the closure's registered class (§8-2 item 5)
        if now != s_:
            why.append(f"the closure file {f_} changed since B")
    head = _git("rev-parse", "HEAD")
    if head != (B.get("provenance") or {}).get("git_head"):
        why.append(f"git HEAD {head} differs from B's {(B.get('provenance') or {}).get('git_head')}")
    if why:
        raise Refuse(f"{stage} refuses: {why[:2]}")


def _produced_why(B, out):
    """B's digests of its discovery JSON and JUnit XML against the files (W4b-2f §9-5, §8-2 item 5)."""
    why = []
    pr = (B or {}).get("produced") or {}
    for k_ in ("B_discovery", "B_junit"):
        nm = GEN_FILES[k_]
        p_ = os.path.join(out, nm)
        if nm not in pr:
            why.append(f"a missing digest edge: {STAGE_JSON['B']} holds no digest of {nm}")
        elif not os.path.isfile(p_) or _sha(p_) != pr[nm]:
            why.append(f"the digest of {nm} differs from B's")
    return why


def audit_chain(out):
    """W4b-2f §8-4 item 3: every digest edge of the package's records against the files -- B's two products; G, Z, L and S on their
    predecessors; L and S on L's arrays. Returns the problems (empty when the chain holds)."""
    pr = []
    recs = {k_: _load(out, k_) for k_ in ("B", "G", "Z", "L", "S")}
    for k_, r_ in recs.items():
        if r_ is None:
            pr.append(f"{STAGE_JSON[k_]} is missing")

    def check(rec, holder, key, path_):
        if not isinstance(holder, dict) or key not in holder or holder.get(key) is None:
            pr.append(f"a missing digest edge: {STAGE_JSON[rec]} holds no digest of {os.path.basename(path_)}")
        elif not os.path.isfile(path_) or _sha(path_) != holder[key]:
            pr.append(f"the digest of {os.path.basename(path_)} in {STAGE_JSON[rec]} differs from the file")
    if recs["B"] is not None:
        for kk in ("B_discovery", "B_junit"):
            check("B", recs["B"].get("produced"), GEN_FILES[kk], os.path.join(out, GEN_FILES[kk]))
    for rec in ("G", "Z", "L", "S"):
        r_ = recs[rec]
        if r_ is None:
            continue
        for jj in EDGES[rec]:
            check(rec, r_.get("consumed"), STAGE_JSON[jj], _path(out, jj))
    ap = os.path.join(out, ARRAYS)
    if recs["L"] is not None:
        check("L", recs["L"].get("arrays"), "sha256", ap)
    if recs["S"] is not None:
        check("S", recs["S"].get("consumed"), ARRAYS, ap)
    return pr


def _cross(rec_, key, out, consumed_key):
    """The digest of `consumed_key` that `rec_` recorded against the current file."""
    want = (rec_.get("consumed") or {}).get(STAGE_JSON[consumed_key])
    now = _sha(_path(out, consumed_key)) if os.path.exists(_path(out, consumed_key)) else None
    return want == now, f"{STAGE_JSON[key]} recorded {STAGE_JSON[consumed_key]} {str(want)[:12]}, the file is {str(now)[:12]}"


EDGES = dict(G=("B",), Z=("B", "G"), L=("B", "G", "Z"), S=("B", "G", "Z", "L"))


def _require_chain(out, stage, keys):
    """The predecessor records with their pass flags and digests; every required digest edge among them must exist and agree
    (W4b-2f §9-5)."""
    got, sha = {}, {}
    for kk in keys:
        got[kk], sha[kk] = _require(out, kk, stage, dict(B="all_pass", G="pass_").get(kk))
    for kk in keys:
        for jj in EDGES.get(kk, ()):
            if jj not in keys:
                continue
            if STAGE_JSON[jj] not in (got[kk].get("consumed") or {}):
                raise Refuse(f"{stage} refuses: a missing digest edge: {STAGE_JSON[kk]} holds no digest of {STAGE_JSON[jj]}")
            ok, msg = _cross(got[kk], kk, out, jj)
            if not ok:
                raise Refuse(f"{stage} refuses: {msg}")
    _verify_B(got["B"], stage)
    fz = _verify_frozen()
    if fz:
        raise Refuse(f"{stage} refuses: {fz[:2]}")
    return got, sha


def _stamp(rec, stage, start, power_rec, t0, rec_=None):
    """The package's common record fields: the package, the attempt, the outcome, the power, the times, the costs, the units."""
    rec.update(package=PACKAGE, attempt=ATTEMPT, stage=stage, prereg=PREREG, provenance=provenance(), start=start or _now(), end=_now(),
               power=power_rec, outcome="success", units=[list(x) for x in UNIT_PATHS])
    if rec_ is not None:
        rec["cost"] = _costs(rec_, t0)
    miss = units_check(rec)
    if miss:
        raise Fail(f"{stage}: numeric fields without a unit: {miss[:20]}")
    return rec


# ==== the discovery (§1, §13-7; W4b-2f §9-5) =====================================================================================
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
    """The dry read of every reader path of G, Z, L and S under the read hook: the configuration, the arms, Z's gates, W4b-2u's
    comparison reader, the supplement, the W4b-2l records and the R2 baseline. No reading is computed. Returns every opened file under
    the root with its sha256 and size, the full list of opened files, the repository modules loaded, and the errors."""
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
                gates(arms, cfg, src)
            except Exception as err:                               # noqa: BLE001 -- recorded: B fails
                errors.append(f"load and gates: {err!r}")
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
    return dict(package=PACKAGE, archive=archive, seen=seen, modules=_repo_modules(), errors=errors, at=_now(), root=os.path.abspath(ROOT),
                versions=all_env_versions(), units=[list(x) for x in UNIT_PATHS])


def make_B_record(out, tests, closure_files, discovery, log=print, closure_check=None, start=None, power_rec=None, deviation=None,
                  produced=None, rec_=None, t0=None):
    """Stage B's record. The closure check is required (the stage-path tests pass theirs; stage B passes its guard and git check)."""
    if closure_check is None:
        raise TypeError("make_B_record needs the closure check (W4b-2f: no default may stand for a missing check)")
    clos = sorted(set(os.path.abspath(f_) for f_ in closure_files) | set(discovery.get("modules") or []))
    cls = classify_opened(discovery.get("seen") or [], ROOT, clos)
    shas = {f_: (_sha(f_) if os.path.isfile(f_) else None) for f_ in clos}
    why = []
    if not (tests or {}).get("all_pass"):
        why.append("the tests did not all pass")
    if closure_check.get("pass_") is not True:
        why.append(f"the closure changed or is not clean: {closure_check.get('changed') or closure_check.get('dirty')}")
    if not cls["pass_"]:
        why.append(f"files opened outside the classes: {(cls['other'] + cls['repo_not_in_closure'])[:3]}")
    if discovery.get("errors"):
        why.append(f"the discovery's errors: {discovery['errors'][:2]}")
    rec = dict(tests=tests, closure=dict(files=clos, sha=shas, check=closure_check),
               discovery=dict(archive=discovery["archive"], classes={kk: v_ for kk, v_ in cls.items() if kk != "archive"},
                              modules=discovery.get("modules"), errors=discovery.get("errors"), root=discovery.get("root"),
                              seen_n=len(discovery.get("seen") or [])),
               environment=dict(versions=discovery.get("versions") or all_env_versions(), env_files_n=len(cls["env"])),
               all_pass=not why, why=why, deviation=deviation, produced=dict(produced or {}))
    _stamp(rec, "B", start, power_rec, (t0 if t0 is not None else time.perf_counter()), rec_)   # §8-2 item 9: B's cost
    _save(out, "B", rec)
    log(f"  B: all pass {rec['all_pass']}; {len(clos)} closure files; {len(discovery['archive'])} archive inputs; {why[:2]}")
    return rec


# ==== the stages =================================================================================================================================
def stage_B(out, src, log=print, rec=None, start=None, power_rec=None, deviation=None):
    import xml.etree.ElementTree as ET
    _refuse_existing(out, "B")
    os.makedirs(out, exist_ok=True)
    dj = os.path.join(out, "W4b2f_B_discovery.json")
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
    xml = os.path.join(out, "W4b2f_B_tests_junit.xml")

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
    produced = {os.path.basename(f_): _sha(f_) for f_ in (dj, xml)}  # §9-5, §8-2 item 5: B binds its own generated records
    B = make_B_record(out, dict(all_pass=ok, counts=counts, cases=cases, returncode=g["result"]["returncode"], tail=g["result"]["tail"]), closure, D,
                      log=log, closure_check=cc, start=start, power_rec=power_rec, deviation=deviation, produced=produced, rec_=rec, t0=t0)
    if not B["all_pass"]:
        raise Fail(f"B failed: {B['why'][:2]}")


def stage_G(out, src, log=print, rec=None, start=None, power_rec=None, deviation=None):
    _refuse_existing(out, "G")
    t0 = time.perf_counter()
    B, shB = _require(out, "B", "G", "all_pass")
    _verify_B(B, "G")
    pw_ = _produced_why(B, out)
    if pw_:
        raise Refuse(f"G refuses: {pw_[:2]}")
    hashed = dict(files=0, bytes=0)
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
            hashed["files"] += int(now.get("n") or 0)
            hashed["bytes"] += int(now.get("bytes") or 0)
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
    G = dict(pass_=not why, why=why[:40], n_why=len(why), hashes=now_all, historical=_counts(by), bound_at_G_only=at_g, consumed={STAGE_JSON["B"]: shB})
    G["reads"] = _check_reads(rec, B, None, out, "G")
    _stamp(G, "G", start, power_rec, t0, rec)
    G["cost"].update(hashed_files=hashed["files"], hashed_bytes=hashed["bytes"])
    _save(out, "G", G)
    log(f"  G: pass {G['pass_']}; {len(now_all)} inputs {dict(by)}; {len(at_g)} bound at G only; {why[:2]}")
    if not G["pass_"]:
        raise Fail(f"G fails: {why[:3]}")


def _z_record(Z):
    return dict(arms=Z["arms"], pairs=Z["pairs"], halves=Z["halves"], pass_=Z["pass_"])


def stage_Z(out, src, log=print, rec=None, start=None, power_rec=None, deviation=None):
    _refuse_existing(out, "Z")
    t0 = time.perf_counter()
    got, sha = _require_chain(out, "Z", ("B", "G"))
    cfg = config()
    arms = load(src, cfg)
    Z = gates(arms, cfg, src)
    R_ = dict(**_z_record(Z), consumed={STAGE_JSON[k_]: v_ for k_, v_ in sha.items()})
    R_["reads"] = _check_reads(rec, got["B"], got["G"], out, "Z")
    _stamp(R_, "Z", start, power_rec, t0, rec)
    _save(out, "Z", R_)
    log(f"  Z: pass {Z['pass_']}; " + "; ".join(f"{a_} {'pass' if z_['pass_'] else z_['why'][:1]}" for a_, z_ in Z["arms"].items())
        + f"; halves read {Z['halves']['n_read']}")


UNAVAILABLE = ["the host state at a generic common time inside a chunk (the arms' host steps differ); available exceptions: L_QH's 161 fine "
               "boundaries (with u and c), the common C/H host step ends (host_common), and the readable halves",
               "the supply split u/c inside a chunk, except at those exceptions",
               "the host state between host step ends",
               "the host's exchange source is uniform in a chunk at its accepted rate; where the cap binds the network's is not: the two are "
               "compared under the booked convention (the halves' dX) and agree at the chunk end"]


def compute_L(arms, Z, cfg, src, log=None):
    """L's readings from the loaded arms and their gates (W4b-2f §8-3 item 1: stage L and S's recomputation call this one function).
    Returns L's record without the fields of conduct, and L's arrays."""
    t0 = time.perf_counter()
    rc = read_all_comparisons(arms, Z, cfg)
    comps, arrays, kidxs = rc["comparisons"], rc["arrays"], rc["kidx"]
    if log:
        log(f"  L comparisons: {[(nm, c_['state'], (c_.get('dense') or {}).get('state')) for nm, c_ in comps.items()]}; {time.perf_counter() - t0:.0f} s")
    ob = obs_lists(src)
    with open(os.path.join(src, "W4b2u_review.json")) as f_:
        sup = json.load(f_)
    dep = l2.depth_check(ob)
    om = obs_map(ob, sup, comps, arms, cfg, dep["pass_"])
    dm = dense_map(ob, sup, {nm: arrays for nm in kidxs}, kidxs, cfg, states={nm: c_["state"] for nm, c_ in comps.items()})
    for nm in ("S_HC", "S_QH"):
        recs = (dm.get(nm) or {}).pop("_items", [])
        if recs:
            arrays[f"dense_map_{nm}"] = np.array([[str(x) for x in r_] for r_ in recs], dtype="U40")
    hp, hcom, harr = host_paths(arms)
    arrays.update(harr)
    arrays.update(m46_arrays(arms, cfg))
    rcmax = np.inf
    if "L_RC_keys" in arrays:
        inner = (arrays["L_RC_keys"][:, 1] >= 1) & (arrays["L_RC_keys"][:, 1] <= N_CANON - 1)
        rcmax = max(float(np.abs(arrays[f"L_RC_{q}"][inner]).max()) for q in ("dV", "D", "e", "o")) if inner.any() else np.inf
    residual = {a_: dict(signed_L=[float(LITRE * arms[a_]["host"]["Res"][p_ * arms[a_]["m"]]) for p_ in range(N_PARENT + 1)],
                         abs_L=[float(LITRE * arms[a_]["host"]["Resabs"][p_ * arms[a_]["m"]]) for p_ in range(N_PARENT + 1)]) for a_ in ARMS}
    core = dict(comparisons=comps, halves=dict(rows=rc["halves_rows"], n_read=sum(1 for r_ in rc["halves_rows"] if r_["state"] == "read")),
                obs=om, depth=dep, dense_map=dm, host_paths=hp, host_common=hcom, regime={a_: regime_arm(arms[a_]) for a_ in ARMS},
                R=reproduction(comps), T_c=t_c_output(arms), residual=residual, rc_dense_max_L=float(LITRE * rcmax), unavailable=UNAVAILABLE)
    return core, arrays


def stage_L(out, src, log=print, rec=None, start=None, power_rec=None, deviation=None):
    _refuse_existing(out, "L")
    if os.path.exists(os.path.join(out, ARRAYS)):
        raise Refuse(f"{ARRAYS} exists")
    t0 = time.perf_counter()
    got, sha = _require_chain(out, "L", ("B", "G", "Z"))
    cfg = config()
    arms = load(src, cfg)
    Z = gates(arms, cfg, src)
    if json.dumps(_z_record(Z), default=_jd, sort_keys=True) != json.dumps({kk: got["Z"][kk] for kk in ("arms", "pairs", "halves", "pass_")}, sort_keys=True):
        raise Refuse("L refuses: the gates recomputed in L differ from Z's record")
    core, arrays = compute_L(arms, Z, cfg, src, log=log)
    schema = {k_: dict(shape=list(v_.shape), dtype=str(v_.dtype), unit=array_unit(k_)[0], columns=array_unit(k_)[1]) for k_, v_ in arrays.items()}
    nou = sorted(k_ for k_, v_ in schema.items() if v_["unit"] is None)
    if nou:
        raise Fail(f"L: arrays without a unit: {nou[:20]}")
    ap = os.path.join(out, ARRAYS)
    L = dict(core, arrays=dict(path=ARRAYS, sha256=None, n=len(arrays)), arrays_schema=schema, consumed={STAGE_JSON[k_]: v_ for k_, v_ in sha.items()})
    L["reads"] = _check_reads(rec, got["B"], got["G"], out, "L")
    _stamp(L, "L", start, power_rec, t0, rec)                      # every check, the units included, before the arrays (§12-3)
    np.savez(ap, **arrays)
    L["arrays"]["sha256"] = _sha(ap)
    L["end"] = _now()                                              # §8-2 item 9: L's end and cost after its arrays are written
    L["cost"] = _costs(rec, t0)
    _save(out, "L", L)
    log(f"  L: written; R {L['R']['state']}; OBS {L['obs']['lists_match']}; dense {[(nm, L['dense_map'][nm]['state']) for nm in L['dense_map']]}")


def _p_labels(L):
    """W4b-2f §9-2: the P items' fill-water labels per comparison, grouped by the phase of their endpoint's parent boundary."""
    ph_of = {24: "FW", 36: "filling", 48: "filling", 60: "outlet", 73: "after the storm", 76: "after the storm", 78: "after the storm",
             80: "after the storm"}
    out = {}
    for nm in ("S_HC", "S_QH"):
        o_ = (L.get("obs") or {}).get(nm) or {}
        c_ = Counter()
        for x in o_.get("items") or []:
            if x.get("family") == "P":
                c_[(ph_of.get(x.get("p"), "other"), x.get("label"))] += 1
        out[nm] = {phn: _counts(Counter({lab: n for (ph, lab), n in c_.items() if ph == phn})) for phn in ("FW", "filling", "outlet", "after the storm")}
    return out


def pathway_table(L):
    """S's pathway table (W4b-2f §9-1 O12): per labelled comparison and phase, the counts of the carry states (boundaries, chunks), the
    fates, the supply and regime labels, the halves' supply labels and carry states, and the P items' labels by endpoint phase."""
    P = populations()
    pw = {}
    hr = {r_["parent"]: r_ for r_ in L["halves"]["rows"]}
    for nm in LABELLED:
        c_ = L["comparisons"].get(nm) or {}
        if c_.get("state") != "read" or (c_.get("dense") or {}).get("state") != "read":
            continue
        pw[nm] = {}
        for phn, ph_ in P["phases"].items():
            pw[nm][phn] = dict(boundaries={q: _counts(Counter(c_["boundaries"][b_]["carry"][q]["state"] for b_ in ph_["boundaries"])) for q in ("V", "Ex", "Out")},
                               chunks={q: _counts(Counter((c_["dense"]["chunks"].get(str(p_)) or {}).get(q) for p_ in ph_["chunks"])) for q in ("V", "Ex", "Out")},
                               fates={q: _counts(Counter(c_["boundaries"][b_]["fates"][q] for b_ in ph_["boundaries"])) for q in ("V", "Ex", "Out")},
                               supply=_counts(Counter((c_["boundaries"][b_].get("labels") or {}).get("supply") for b_ in ph_["boundaries"])),
                               regime=_counts(Counter(c_["boundaries"][b_]["regime"]["label"] for b_ in ph_["boundaries"])),
                               halves=dict(supply=_counts(Counter(((hr.get(p_) or {}).get("labels") or {}).get("supply") for p_ in ph_["chunks"])),
                                           carry={q: _counts(Counter((((hr.get(p_) or {}).get("carry") or {}).get(q) or {}).get("state") for p_ in ph_["chunks"]))
                                                  for q in ("V", "Ex", "Out")}),
                               P_labels=_p_labels(L))
    return pw


def qualifiers_table(L, Z, r2res):
    return dict(windows={nm: {wn: dict(opposed_V=[s_ for s_, f_ in zip(w_["samples"], _win_fates(w_)) if f_ == "opposed"][:20])
                              for wn, w_ in (L["comparisons"][nm].get("windows") or {}).items() if w_.get("state") == "read" and w_.get("trajectory")}
                        for nm in ("L_HC", "L_QH") if (L["comparisons"].get(nm) or {}).get("state") == "read"},
                Z4={a_: Z["arms"][a_]["z4"]["pass_"] for a_ in ARMS}, R=L["R"]["state"], unavailable=L["unavailable"],
                w4b2p=dict(summary_as_written=(r2res.get("decision") or {}).get("w4b2p_summary_as_written"), record="incomplete (E1), W4b-2p record §13.4"))


def stage_S(out, src, log=print, rec=None, start=None, power_rec=None, deviation=None):
    _refuse_existing(out, "S")
    t0 = time.perf_counter()
    got, sha = {}, {}
    for kk in ("B", "G", "Z", "L"):
        got[kk], sha[kk] = _require(out, kk, "S")
    _verify_B(got["B"], "S")
    fz = _verify_frozen()
    if fz:
        raise Refuse(f"S refuses: {fz[:2]}")
    bwhy = list(_produced_why(got["B"], out))                       # B's own records (§8-2 item 5)
    for kk in ("G", "Z", "L"):
        for jj in EDGES[kk]:
            if STAGE_JSON[jj] not in (got[kk].get("consumed") or {}):
                bwhy.append(f"a missing digest edge: {STAGE_JSON[kk]} holds no digest of {STAGE_JSON[jj]}")
                continue
            ok, msg = _cross(got[kk], kk, out, jj)
            if not ok:
                bwhy.append(msg)
    ap = os.path.join(out, (got["L"].get("arrays") or {}).get("path") or ARRAYS)
    A = {}
    if not os.path.isfile(ap) or _sha(ap) != (got["L"].get("arrays") or {}).get("sha256"):
        bwhy.append(f"L's arrays {os.path.basename(ap)} do not match L's record")
    else:
        A = dict(np.load(ap, allow_pickle=False))
    with open(os.path.join(src, "W4b2u_review.json")) as f_:
        sup = json.load(f_)
    car = carried_fields(sup, got["L"])
    lists = obs_lists(src)
    cfg = config()
    arms = load(src, cfg)                                          # §8-2 item 1: the recounts of O6-O9, O13, O15 from the bound inputs
    Zr = gates(arms, cfg, src)
    try:                                                           # §8-3 item 1: S's recomputation of L's record and arrays
        Lr, Ar = compute_L(arms, Zr, cfg, src)
    except Exception as err:                                       # noqa: BLE001 -- recorded; E1 then fails
        Lr, Ar = None, None
        log(f"  S: the recomputation of L failed: {err!r}")
    with open(os.path.join(src, "W4b2u_E.json")) as f_:
        E = json.load(f_)
    r2res = dict(state="unread (no arrays)", n=0, by_comparison={}, by_family={}, where=[], findings=[], expected={})
    if A:
        try:
            r2res = r2(got["L"], got["Z"], A)
        except Exception as err:                                   # noqa: BLE001 -- R2 does not stop the decision (§3); Q2 then unscored
            r2res = dict(state=f"unread ({err!r})", n=0, by_comparison={}, by_family={}, where=[], findings=[], expected={})
    desc_miss = []
    try:
        pw = pathway_table(got["L"])
    except Exception as err:                                       # noqa: BLE001 -- recorded; E1 then fails (§8-2 item 1)
        pw = dict(state=f"unread ({err!r})")
        desc_miss.append(f"O12: S's pathway table is unread ({err!r})")
    try:
        quals = qualifiers_table(got["L"], got["Z"], r2res)
    except Exception as err:                                       # noqa: BLE001
        quals = dict(state=f"unread ({err!r})")
        desc_miss.append(f"S: the qualifiers are unread ({err!r})")
    if A:
        con = contract_check(got["L"], got["Z"], car, A, lists, cfg, arms=arms, E=E, pathway=(pw if not desc_miss else None), R2=r2res, Zr=Zr,
                             Lr=Lr, Ar=Ar)
    else:
        con = dict(complete=False, missing=["O0: the arrays could not be opened"])
    con["missing"] = desc_miss + con["missing"]
    con["complete"] = not con["missing"]
    inv = dict(complete=con["complete"], missing=con["missing"])
    cl = decision_clauses(got["B"], got["G"], got["Z"], got["L"], inv, not bwhy, bwhy)
    dec = decide(cl)
    try:
        with open(os.path.join(baseline_dir(), "W4b2p_summary.json")) as f_:
            bclauses = ((json.load(f_).get("decision") or {}).get("clauses")) or {}
    except Exception:                                              # noqa: BLE001 -- Q4's counts then unscored
        bclauses = {}
    bkeys = [k_ for k_ in FROZEN_ARCHIVE if k_.startswith("w4b2p/attempt3/")]
    baseline_ok = bool(bkeys) and all(os.path.isfile(os.path.join(ROOT, k_)) for k_ in bkeys)   # their hashes: _verify_frozen above
    pr = score_q(got["Z"], got["L"], cl, dec, r2res, con, bclauses, baseline_ok=baseline_ok)
    S = dict(decision=dict(dec, clauses={kk: v_ for kk, v_ in cl.items() if kk.startswith("E")}), predictions=pr, contract=con, inventory=inv,
             binding=dict(pass_=not bwhy, why=bwhy), carried=car, pathway=pw, qualifiers=quals, R2=r2res,
             consumed=dict({STAGE_JSON[k_]: v_ for k_, v_ in sha.items()}, **({ARRAYS: _sha(ap)} if os.path.isfile(ap) else {})))   # S -> arrays (§8-3)
    S["reads"] = _check_reads(rec, got["B"], got["G"], out, "S")
    _stamp(S, "S", start, power_rec, t0, rec)
    _save(out, "S", S)
    log(f"  S: {dec['row']}; failing {dec['failing']}; unread {dec['unread']}; missing {dec['missing'][:3]}; R2 {r2res['state']}")


def _win_fates(w_):
    tr = w_["trajectory"]
    return [fate_state(dv / LITRE, d / LITRE, B_F) for dv, d in zip(tr["dV_L"], tr["D_L"])]


# ==== the stage runner: the power rule, the read hook, the attempt records (W4b-2f §9-11) ========================================
def _attempt(out, stage, outcome, why, start, power_rec, tb=None):
    os.makedirs(out, exist_ok=True)
    p_ = os.path.join(out, f"{STAGE_JSON[stage]}_attempt_{time.strftime('%Y%m%dT%H%M%S')}_{os.getpid()}_{int(time.time() * 1e6) % 1000000}.json")
    rec = dict(package=PACKAGE, attempt=ATTEMPT, stage=stage, outcome=outcome, why=[str(w_)[:2000] for w_ in why], start=start, end=_now(),
               traceback=tb, power=power_rec, provenance=provenance(), units=[list(x) for x in UNIT_PATHS])
    with open(p_, "w") as f_:
        json.dump(rec, f_, default=_jd)
    return p_


def _power_record():
    try:
        return power()
    except Exception as err:                                       # noqa: BLE001 -- recorded: the power is unknown, the launch refuses
        return dict(source=None, asserted=False, why=[f"the power could not be read: {err!r}"], error=repr(err))


def preflight(pw, deviation=None):
    why = list(pw.get("why") or [])
    if pw.get("source") != "AC Power":
        why.append(f"power: the source is {pw.get('source')!r}, not 'AC Power'")
    if not pw.get("asserted"):
        why.append("power: no caffeinate assertion holds for this process")
    bad = [w_ for w_ in why if w_.startswith("power")]
    if bad and not (deviation and "battery authorized" in deviation):
        raise Refuse("; ".join(bad))
    return pw


def run_stage(stage, out, src, log=print, deviation=None):
    start = _now()
    pw = _power_record()
    try:
        preflight(pw, deviation)
        with recording() as rec:
            globals()[f"stage_{stage}"](out, src, log=log, rec=rec, start=start, power_rec=pw, deviation=deviation)
    except Fail as err:
        _attempt(out, stage, "failure", [str(err)], start, pw)
        raise
    except SystemExit as err:
        _attempt(out, stage, "refusal", [str(err)], start, pw)
        raise
    except Exception as err:                                       # noqa: BLE001 -- recorded, then re-raised
        _attempt(out, stage, "exception", [repr(err)], start, pw, traceback.format_exc())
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
