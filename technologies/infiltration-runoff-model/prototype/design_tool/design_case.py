"""The design tool's case file (step 2 plan §1-§3, §5, §7): parse and refuse, the storm's blocks, the level, the runs with
their caps, and the expected run time. It reads no run and starts none."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "unit2d"))
sys.path.insert(0, os.path.join(HERE, "..", "unit2d", "reading_strip"))
import case  # noqa: E402
import read_strip as rs  # noqa: E402
import strip_runs as sr  # noqa: E402

SOILS = ("loam", "clay")
SLOPE_PERCENT = (2, 10)
LENGTH_M = (9, 36)
MIN_BLOCK_H = 1.0 / 60.0
MAX_BLOCKS = 300
BASE_MESH = dict(loam="F2", clay="F1")
OTHER_MESH = dict(loam="F1", clay="F2")
CLAY_F2_CAP_S = sr.cap_of("A2")
QUALIFIED = ((9, 10), (18, 10), (36, 10), (36, 2))               # (length m, slope %) under the long storm (f6dcf7a)
# Walls of the runs with fills, long storm, 10 % (record f6dcf7a, table A7)
LONG_WALLS_S = dict(loam={9: 616.0, 18: 1439.0, 36: 4350.0}, clay={9: 1870.0, 18: 6569.0, 36: 25376.0})


class Refused(ValueError):
    pass


def _keys(d, want, what):
    if not isinstance(d, dict):
        raise Refused(f"{what} must be a JSON object")
    if set(d) != set(want):
        raise Refused(f"{what} must have exactly the keys {', '.join(sorted(want))}, not {', '.join(sorted(d))}")


def _number(v, what):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise Refused(f"{what} must be a finite number, not {v!r}")
    return float(v)


def _storm_phases(storm):
    if storm == "long":
        return "long", [tuple(p) for p in case.STORMS["long"]]
    if not isinstance(storm, dict):
        raise Refused(f'storm must be "long" or an object with name, blocks and after_hours, not {storm!r}')
    _keys(storm, ("name", "blocks", "after_hours"), "storm")
    name, blocks = storm["name"], storm["blocks"]
    if not isinstance(name, str) or not name.strip() or not name.isprintable() or name.strip() == "long":
        raise Refused(f'the storm name must be a line of text other than "long", not {name!r}')
    if not isinstance(blocks, list) or not blocks:
        raise Refused("blocks must be a list of blocks {hours, rain_mm}")
    if len(blocks) > MAX_BLOCKS:
        raise Refused(f"the storm has {len(blocks)} blocks. The limit is {MAX_BLOCKS}")
    phases, total = [], 0.0
    for i, b in enumerate(blocks, 1):
        _keys(b, ("hours", "rain_mm"), f"block {i}")
        hours, mm = _number(b["hours"], f"block {i} hours"), _number(b["rain_mm"], f"block {i} rain_mm")
        if hours < MIN_BLOCK_H - 1e-9:
            raise Refused(f"block {i} is shorter than 1 minute")
        if mm < 0:
            raise Refused(f"block {i} has negative rain")
        total += mm
        phases.append((f"b{i:03d}", mm / 1000.0 / (hours / 24.0), hours / 24.0))
    if total <= 0:
        raise Refused("the storm has no rain")
    after = _number(storm["after_hours"], "after_hours")
    if after < MIN_BLOCK_H - 1e-9:
        raise Refused("after_hours must be at least 1 minute")
    return name.strip(), phases + [("rec", 0.0, after / 24.0)]


def parse(d):
    _keys(d, ("soil", "slope_percent", "length_m", "storm"), "the case")
    if d["soil"] not in SOILS:
        raise Refused(f"soil must be loam or clay, not {d['soil']!r}")
    slope = _number(d["slope_percent"], "slope_percent")
    if not SLOPE_PERCENT[0] <= slope <= SLOPE_PERCENT[1]:
        raise Refused(f"slope_percent must be 2 to 10, not {slope:g}")
    length = _number(d["length_m"], "length_m")
    if length != int(length):
        raise Refused(f"length_m must be a whole number of metres, not {length:g}")
    if not LENGTH_M[0] <= length <= LENGTH_M[1]:
        raise Refused(f"length_m must be 9 to 36, not {length:g}")
    name, phases = _storm_phases(d["storm"])
    return dict(soil=d["soil"], slope_percent=slope, S=slope / 100.0, length_m=int(length), preset=d["storm"] == "long",
                storm_name=name, phases=phases)


def describe_storm(c):
    rain = c["phases"][:-1]
    depth = 1000.0 * sum(r * d for _n, r, d in rain)
    hours = 24.0 * sum(d for _n, _r, d in rain)
    peak = max(r for _n, r, _d in rain) * 1000.0 / 24.0
    blocks = "" if c["preset"] else f"{len(rain)} block{'s' if len(rain) != 1 else ''}, "
    return (f"{c['storm_name']}: {blocks}{depth:g} mm in {hours:g} h, largest rate {peak:.1f} mm/h, then "
            f"{24.0 * c['phases'][-1][2]:g} h dry")


def level(c):
    """("A" | "B" | "C", the reasons for C)."""
    why = []
    if not c["preset"]:
        why.append('The storm is not the preset "long".')
    if (c["length_m"], c["slope_percent"]) not in QUALIFIED:
        why.append(f"{c['length_m']} m at {c['slope_percent']:g} % is not a qualified case (9, 18 or 36 m at 10 %, or 36 m "
                   "at 2 %).")
    if why:
        return "C", why
    return ("A" if (c["length_m"], c["slope_percent"]) == (9, 10) else "B"), []


def cap_s(soil, n_units, mesh):
    if soil == "clay" and mesh == "F2" and n_units <= 9:
        return CLAY_F2_CAP_S
    return sr.CAPS[min(n for n in sr.CAPS if n >= n_units)]


def runs(c, screen):
    """The runs in order: the case's two, then the storm screen's (nine units at 10 %; the case's two serve as its base
    when the case is that)."""
    def pair(prefix, mesh, dt, n, S):
        return [dict(key=prefix + k, mesh=mesh, dt_max=dt, n_units=n, S=S, features=k == "features",
                     cap=int(cap_s(c["soil"], n, mesh))) for k in ("features", "control")]
    base, other = BASE_MESH[c["soil"]], OTHER_MESH[c["soil"]]
    out = pair("", base, rs.REGISTERED_STEP, c["length_m"], c["S"])
    if screen:
        if not base_is_case(c):
            out += pair("screen/base_", base, rs.REGISTERED_STEP, 9, 0.1)
        out += pair("screen/mesh_", other, rs.REGISTERED_STEP, 9, 0.1)
        out += pair("screen/half_", base, rs.HALF_STEP, 9, 0.1)
    return out


def base_is_case(c):
    return (c["length_m"], c["slope_percent"]) == (9, 10)


def _scale(soil, n_from, n_to):
    """The long storm's wall at n_to over that at n_from: a power law between the measured lengths."""
    W = LONG_WALLS_S[soil]

    def at(n):
        a, b = (9, 18) if n <= 18 else (18, 36)
        return W[a] * (n / a) ** (math.log(W[b] / W[a]) / math.log(b / a))
    return at(n_to) / at(n_from)


def wall_figure(c, past):
    """The expected wall [s] of the run with fills: ("measured" | "projection", s), or ("none", None) for a storm never
    run. past: the ledger's records (soil, phases, length_m, wall_s)."""
    soil, n = c["soil"], c["length_m"]
    if c["preset"]:
        if n in LONG_WALLS_S[soil]:
            return "measured", LONG_WALLS_S[soil][n]
        return "projection", LONG_WALLS_S[soil][9] * _scale(soil, 9, n)
    phases = [list(p) for p in c["phases"]]
    same = [r for r in past if r["soil"] == soil and [list(p) for p in r["phases"]] == phases]
    exact = [r for r in same if r["length_m"] == n]
    if exact:
        return "measured", max(r["wall_s"] for r in exact)
    if same:
        return "projection", max(r["wall_s"] * _scale(soil, r["length_m"], n) for r in same)
    return "none", None
