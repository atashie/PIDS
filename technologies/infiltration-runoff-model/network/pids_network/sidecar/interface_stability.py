"""W4b-1d D2 (prereg 2026-09-29 §2.2): a linear two-node model of the sequential wall coupling.

A fill node h [m] of plan capacity C_f [m^3/m] is joined by the wall conductance g [m^2/d] to a ring node psi [m] of
capacity C_h [m^3/m] that drains to a fixed table psi_T through b [m^2/d]. The sub-model reads the ring THROUGH a
lateral resistance r_c [d/m^2] -- the pressure drop between the source cells and the ring cells, felt within the
chunk -- so its far pressure is psi_read = psi + r_c E, and the exchange is E = g (h - psi_read) [m^3/d, + into
the soil].

Schemes, per chunk dt:
  sequential  -- E from psi_read at the chunk START (the host's end state after the previous chunk, which carries the
                 response r_c E_prev to the PREVIOUS exchange), the ring integrated exactly under the constant E, the
                 fill under the same E. This is the coupler's loop as run through W4b-1c.
  implicit    -- E from the fill's MID level h - E dt/(2 C_f) and the ring read at the chunk END (far="end") or the
                 chunk MEAN (far="mid"), each with the lateral drop r_c E; linear in E, solved exactly
                 (`step_implicit`) or by fixed-point iteration on x = (h_mid, psi_read) (`iterate_implicit`: plain, or
                 Aitken-relaxed with omega_0 and the clamp of the prereg §2.3).
  exact       -- the continuous solution (expm of the 2 x 2 linear system with the algebraic E).

Linearized: on the PURE CONDUCTIVE case (C_h None, the ring pinned) the sequential scheme's chunk-to-chunk exchange
differences obey Delta E_{n+1} = -g r_c Delta E_n -- they alternate and grow when g r_c > 1, and g r_c does not shrink
with the chunk (the registered D2 clause). The prereg §0 statement Delta E_{n+1} = -(g r_c + g dt/C) Delta E_n is NOT
the general recurrence (Codex W4b-1d review 2026-09-30, finding 5): with the fill pinned and b = 0 the ring's capacity
gives E_{n+1} = (1 - g dt/C_h) E_n (ratio +0.75 at g dt/C_h = 0.25, -0.2 at 1.2: a decaying alternation even where
the within-chunk fixed-point map has gain 1.2 > 1), and with both parts the recurrence has memory,
E_n = (1 - a - b_r) E_{n-1} + b_r E_{n-2} with a = g dt/C_h and b_r = g r_c, whose characteristic roots
(`sequential_roots`) govern the temporal growth -- not the sum of the two gains. The temporal amplification and the
within-chunk iteration map are separate questions."""
from dataclasses import dataclass

import numpy as np
from scipy.linalg import expm


def aitken_omega(omega_prev, r_prev, r_now, clamp=(0.05, 1.5)):
    """Aitken's dynamic relaxation (Irons-Tuck) on residual vectors: omega_i = -omega_{i-1} r_{i-1}.(r_i - r_{i-1}) /
    |r_i - r_{i-1}|^2, clamped (prereg §2.3). An unchanged residual keeps the previous omega."""
    d = np.asarray(r_now, float) - np.asarray(r_prev, float)
    den = float(d @ d)
    if den <= 0.0:
        return float(omega_prev)
    om = -float(omega_prev) * float(np.asarray(r_prev, float) @ d) / den
    return float(min(max(om, clamp[0]), clamp[1]))


def sequential_roots(g, C_h, r_c, dt):
    """The characteristic roots of the sequential scheme's exchange recurrence on the pinned-fill, undrained (b = 0)
    two-node model: E_n = (1 - a - b_r) E_{n-1} + b_r E_{n-2}, a = g dt/C_h, b_r = g r_c (Codex W4b-1d review 2026-09-30,
    finding 5). C_h None (the ring pinned) gives the single root -g r_c; r_c = 0 gives 1 - a. The temporal growth is
    governed by the root of largest magnitude, not by -(g r_c + g dt/C)."""
    b_r = float(g) * float(r_c)
    if C_h is None:
        return np.array([-b_r])
    a = float(g) * float(dt) / float(C_h)
    return np.roots([1.0, -(1.0 - a - b_r), -b_r])


@dataclass
class TwoNode:
    C_f: float                 # fill capacity [m^3/m]; np.inf pins the fill level
    g: float                   # wall-ring conductance [m^2/d]
    C_h: float                 # ring capacity [m^3/m]; None pins the ring at psi_T (the pure conductive case)
    b: float                   # ring-table conductance [m^2/d]
    r_c: float                 # lateral resistance between the source and the ring [d/m^2]
    psi_T: float = 0.0         # the fixed table [m]

    # ---- the pieces ----
    def exchange(self, h, psi_read):
        return self.g * (h - psi_read)

    def ring_after(self, psi, E, dt):
        """The ring node after dt under the constant source E (exact)."""
        if self.C_h is None:
            return self.psi_T
        if self.b == 0.0:
            return psi + E * dt / self.C_h
        a = np.exp(-self.b * dt / self.C_h)
        return self.psi_T + (psi - self.psi_T) * a + (E / self.b) * (1.0 - a)

    def fill_after(self, h, E, dt):
        return h if np.isinf(self.C_f) else h - E * dt / self.C_f

    def _ring_affine(self, psi, dt):
        """psi_next(E) = A0 + B E."""
        if self.C_h is None:
            return self.psi_T, 0.0
        if self.b == 0.0:
            return psi, dt / self.C_h
        a = np.exp(-self.b * dt / self.C_h)
        return self.psi_T + (psi - self.psi_T) * a, (1.0 - a) / self.b

    # ---- schemes ----
    def step_sequential(self, h, psi, E_prev, dt):
        psi_read = psi + self.r_c * E_prev
        E = self.exchange(h, psi_read)
        return self.fill_after(h, E, dt), self.ring_after(psi, E, dt), E

    def _read_affine(self, psi, dt, far):
        """psi_read(E) = P0 + P1 E for the implicit schemes (the lateral drop included)."""
        A0, B = self._ring_affine(psi, dt)
        if far == "end":
            return A0 + 0.0, B + self.r_c
        if far == "mid":
            return 0.5 * (psi + A0), 0.5 * B + self.r_c
        raise ValueError("far must be end|mid")

    def step_implicit(self, h, psi, dt, far="end"):
        """The exact linear fixed point: E (1 + g dt/(2 C_f) + g P1) = g (h - P0)."""
        P0, P1 = self._read_affine(psi, dt, far)
        cf = 0.0 if np.isinf(self.C_f) else dt / (2.0 * self.C_f)
        E = self.g * (h - P0) / (1.0 + self.g * cf + self.g * P1)
        return self.fill_after(h, E, dt), self.ring_after(psi, E, dt), E

    def fixed_point_map(self, h, psi, dt, far="end"):
        """x = (h_mid, psi_read) -> F(x): the outputs of one iterate at the inputs x (the coupler's iterate, §2.3)."""
        P0, P1 = self._read_affine(psi, dt, far)
        cf = 0.0 if np.isinf(self.C_f) else dt / (2.0 * self.C_f)

        def F(x):
            E = self.g * (x[0] - x[1])
            return np.array([h - E * cf, P0 + P1 * E]), E
        return F

    def iterate_implicit(self, h, psi, dt, far="end", relax=None, omega0=0.5, max_iter=50, tol=1e-12, scale=None):
        """Fixed-point iteration from the sequential iterate x0 = (h, psi + r_c E_prev=0 ... i.e. the chunk-start read):
        plain (x <- F(x)) or Aitken-relaxed. Returns (x, E, iterations, residual norms, converged). `scale` (2,) divides
        the residual components before the norm (the coupler's scaled residual); default 1."""
        F = self.fixed_point_map(h, psi, dt, far)
        s = np.ones(2) if scale is None else np.asarray(scale, float)
        x = np.array([h, psi], float)                      # iterate 0 = the sequential scheme's inputs
        om, r_prev = float(omega0), None
        norms = []
        for it in range(1, max_iter + 1):
            out, E = F(x)
            r = (out - x) / s
            norms.append(float(np.abs(r).max()))
            if norms[-1] <= tol:
                return x, E, it, norms, True
            if relax is None:
                x = out
            else:
                if r_prev is not None:
                    om = aitken_omega(om, r_prev, r)
                x = x + om * r * s
                r_prev = r
        out, E = F(x)
        return x, E, max_iter, norms, False

    # ---- the reference ----
    def exact(self, h0, psi0, T):
        """The continuous solution at T (E algebraic: E = k (h - psi), k = g / (1 + g r_c))."""
        k = self.g / (1.0 + self.g * self.r_c)
        if self.C_h is None:
            if np.isinf(self.C_f):
                return h0, self.psi_T
            h = self.psi_T + (h0 - self.psi_T) * np.exp(-k * T / self.C_f)
            return h, self.psi_T
        cf = 0.0 if np.isinf(self.C_f) else 1.0 / self.C_f
        A = np.array([[-k * cf, k * cf, 0.0],
                      [k / self.C_h, -(k + self.b) / self.C_h, self.b * self.psi_T / self.C_h],
                      [0.0, 0.0, 0.0]])
        x = expm(A * T) @ np.array([h0, psi0, 1.0])
        return float(x[0]), float(x[1])

    def run(self, scheme, h0, psi0, T, dt, far="end"):
        """March to T with the scheme ('sequential' | 'implicit'); returns (h, psi, E per chunk)."""
        n = int(round(T / dt))
        h, psi, E_prev = float(h0), float(psi0), 0.0
        Es = []
        for _ in range(n):
            if scheme == "sequential":
                h, psi, E = self.step_sequential(h, psi, E_prev, dt)
            elif scheme == "implicit":
                h, psi, E = self.step_implicit(h, psi, dt, far=far)
            else:
                raise ValueError(scheme)
            Es.append(E); E_prev = E
        return h, psi, np.array(Es)


def growth_ratio(w):
    """The D1 metric on a per-chunk series w (rates): the growing phase runs from the first sign flip of w to the chunk of
    max |w|; rho = the geometric mean of |dw_{n+1}| / |dw_n| over it (dw = the chunk-to-chunk difference). Returns
    (rho, n_start, n_peak) or (nan, -1, -1) without a growing phase of at least three chunks."""
    w = np.asarray(w, float)
    if w.size < 4:
        return float("nan"), -1, -1
    s = np.sign(w)
    flips = np.flatnonzero((s[1:] * s[:-1]) < 0)
    if flips.size == 0:
        return float("nan"), -1, -1
    n0 = int(flips[0])
    npk = int(n0 + np.argmax(np.abs(w[n0:])))
    if npk - n0 < 2:
        return float("nan"), n0, npk
    dw = np.diff(w[max(n0 - 1, 0):npk + 1])
    ratios = np.abs(dw[1:]) / np.maximum(np.abs(dw[:-1]), 1e-300)
    ratios = ratios[np.isfinite(ratios) & (ratios > 0)]
    if ratios.size == 0:
        return float("nan"), n0, npk
    return float(np.exp(np.mean(np.log(ratios)))), n0, npk


def alternating_amplitude(w):
    """|w_n - 2 w_{n-1} + w_{n-2}| / 4 per chunk (a second difference: the amplitude of a period-2 component, ~0 for a
    smooth series); returns the per-chunk array (length len(w) - 2)."""
    w = np.asarray(w, float)
    if w.size < 3:
        return np.zeros(0)
    return np.abs(w[2:] - 2.0 * w[1:-1] + w[:-2]) / 4.0


def sign_flips(w):
    w = np.asarray(w, float)
    s = np.sign(w)
    return int(((s[1:] * s[:-1]) < 0).sum())


def oscillation_metrics(w, dts=None):
    """The D1 readings on a recession series of chunk exchange VOLUMES (m^3) with chunk lengths dts (d), or of rates
    when dts is None: flips of w and of its differences, the flip fraction, rho with its phase, the saturation amplitude
    max |w| [rate], the alternating amplitude by thirds [rate]."""
    w = np.asarray(w, float)
    rate = w / np.asarray(dts, float) if dts is not None else w
    n = rate.size
    a = alternating_amplitude(rate)
    thirds = [a[i * len(a) // 3:(i + 1) * len(a) // 3] for i in range(3)] if len(a) >= 3 else [a, a, a]
    rho, n0, npk = growth_ratio(rate)
    return dict(chunks=int(n), flips=sign_flips(rate), flips_of_differences=sign_flips(np.diff(rate)) if n > 1 else 0,
                flip_fraction=(sign_flips(rate) / (n - 1)) if n > 1 else 0.0,
                rho=rho, growing_from=n0, growing_to=npk, amplitude_max=float(np.abs(rate).max()) if n else 0.0,
                alt_amplitude_thirds=[float(t.mean()) if t.size else 0.0 for t in thirds],
                alt_amplitude_last_third=float(thirds[2].mean()) if thirds[2].size else 0.0)
