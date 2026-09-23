"""G0 vertical packages (represented-network plan rev. 3, §5 G0): explicit layer-thickness profiles
for the deck's ``PF_DZ_PROFILE`` knob. Pure Python (no ParFlow import) so the profiles are
testable on any machine and printable for the pre-registration.

Rule: geometric growth from the top cell ``t_top`` by factor ``g`` until a cell would exceed
``dz_max``; the remaining depth is split uniformly over the remaining layers; the LAST (bottom)
cell absorbs the closure so the thicknesses sum to ``H`` exactly. Layers are TOP -> BOTTOM.
"""
import numpy as np

# G0 rungs (plan §5 + §11 R3 note: THREE rungs, monotone-decreasing increments). Top cell 18 mm is
# the reach's finest tested package (still climbing); 6 mm and 2 mm bracket the in-house converged
# 2 mm skin (partition record §26). H = 3 m, NZ = 24 for all three -> same DOF per column.
G0_RUNGS = {
    "A1": dict(t_top=0.018, g=1.5, dz_max=0.30, H=3.0, NZ=24),
    "A2": dict(t_top=0.006, g=1.5, dz_max=0.30, H=3.0, NZ=24),
    "A3": dict(t_top=0.002, g=1.5, dz_max=0.30, H=3.0, NZ=24),
    "A4": dict(t_top=0.001, g=1.5, dz_max=0.30, H=3.0, NZ=24),   # ladder extension (prereg §7.12) for cells whose A3 increment > 1 pp
    # package B: coarse top (50 mm) + registered surface-skin closure (plan §2.5) -- the exit if A fails
    "B":  dict(t_top=0.050, g=1.5, dz_max=0.30, H=3.0, NZ=24),
}


def dz_profile(t_top, g, dz_max, H, NZ):
    """Layer thicknesses [m], top -> bottom (length NZ, sum == H)."""
    if NZ < 2 or t_top <= 0 or g <= 1.0 or dz_max <= t_top or H <= 0:
        raise ValueError("bad profile parameters")
    thick = []
    t = t_top
    while len(thick) < NZ - 1 and t <= dz_max and sum(thick) + t < H:
        thick.append(t)
        t *= g
    remaining_layers = NZ - len(thick)
    remaining_depth = H - sum(thick)
    if remaining_depth <= 0:
        raise ValueError("geometric part already exceeds H; reduce g or t_top")
    u = remaining_depth / remaining_layers
    while u < thick[-1] and len(thick) > 1:
        # uniform part thinner than the last geometric cell -> not monotone; back off a cell
        thick.pop()
        remaining_layers += 1
        remaining_depth = H - sum(thick)
        u = remaining_depth / remaining_layers
    thick += [u] * remaining_layers
    thick[-1] += H - sum(thick)                      # exact closure
    assert len(thick) == NZ and abs(sum(thick) - H) < 1e-12
    return thick


def profile_string(thick):
    """The PF_DZ_PROFILE value: comma list, top -> bottom, 12 significant digits (the deck rescales the
    list to sum exactly H and rejects it only if the sum is off by more than 1e-4 H)."""
    return ",".join(f"{t:.12g}" for t in thick)


def dz_scale_from_profile(thick, H, NZ):
    """The deck's per-Cell dzScale list (Cell 0 = bottom .. NZ-1 = top), Σ == NZ."""
    base = H / NZ
    return [thick[NZ - 1 - k] / base for k in range(NZ)]


if __name__ == "__main__":
    for name, p in G0_RUNGS.items():
        th = dz_profile(**p)
        print(f"{name}: top {1000*th[0]:.1f} mm, {len(th)} layers, max {max(th):.3f} m, sum {sum(th):.3f} m")
        print(f"   PF_DZ_LABEL={name} PF_DZ_PROFILE={profile_string(th)}")
