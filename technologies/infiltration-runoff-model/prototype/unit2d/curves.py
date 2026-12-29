"""The unit's constitutive curves (registration 5df0baf §2.1) and the one regularisation (§2.2 items 4-5).

Van Genuchten–Mualem in ParFlow's form, exact for p < -eps. On [-eps, 0] the saturation S and the relative permeability
kr are replaced by the cubic Hermite curve that joins the exact value and slope at -eps to the value 1 with slope 0 at
p = 0; for p >= 0 they are 1. So S and kr are continuous with continuous, bounded first derivatives everywhere (C1). The
exact clay curve (n = 1.25) has dkr/dp unbounded as p -> 0 from below; this removes it. The ratio of the exact slope at
-eps to the secant over [-eps, 0] tends to n (for S) and to n - 1 (for kr) as eps -> 0. Under 3 (clay, loam, FILL) the
cubic is monotone (Fritsch–Carlson). For SAND_1220 (n = 5.38) both ratios are above 3: at eps = 5e-4 m the cubic passes 1
by about 1.3e-12 in S and 1.5e-10 in kr (package 1 step B registration §8). Tests check the materials.
"""
import numpy as np

# (theta_r, theta_s, alpha [1/m], n, Ks [m/d]): parflow/cases/unitcell.py lines 32-34, the registration's §2.1
CLAY = dict(theta_r=0.098, theta_s=0.459, alpha=1.50, n=1.25, Ks=0.148)
LOAM = dict(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25)
FILL = dict(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=864.0)
SAND_1220 = dict(theta_r=0.017, theta_s=0.34, alpha=18.0, n=5.38, Ks=414.72)     # 12/20 sand, PNNL-23586 Table 2.4
SOILS = dict(clay=CLAY, loam=LOAM)
SS = 1.0e-6                                             # specific storage [1/m]
N_MANNING = 0.05 / 86400.0                              # 0.05 s m^-1/3 in day units
SLOPE = 0.02
A_SHEET = np.sqrt(SLOPE) / N_MANNING                    # q = A_SHEET h^(5/3) [m^2/d]


class Curves:
    """S(p), kr(p) and their derivatives for one material, with the regularisation width eps [m] (eps > 0)."""

    def __init__(self, mat, eps):
        self.mat = mat
        self.phi = mat["theta_s"]
        self.sres = mat["theta_r"] / mat["theta_s"]
        self.alpha, self.n = mat["alpha"], mat["n"]
        self.m = 1.0 - 1.0 / self.n
        self.Ks = mat["Ks"]
        self.eps = float(eps)
        pe = np.array([-self.eps])
        self._S0 = [float(v[0]) for v in self._S_exact(pe)]
        self._kr0 = [float(v[0]) for v in self._kr_exact(pe)]

    # exact van Genuchten–Mualem, p < 0
    def _S_exact(self, p):
        x = -self.alpha * p
        A = 1.0 + x ** self.n
        Se = A ** (-self.m)
        dSe = self.m * self.n * self.alpha * x ** (self.n - 1.0) * A ** (-self.m - 1.0)
        return self.sres + (1.0 - self.sres) * Se, (1.0 - self.sres) * dSe

    def _kr_exact(self, p):
        n, m, a = self.n, self.m, self.alpha
        x = -a * p
        A = 1.0 + x ** n
        B = x ** (n - 1.0) * A ** (-m)
        N = (1.0 - B) ** 2
        D = A ** (m / 2.0)
        dB = (n - 1.0) * x ** (n - 2.0) * A ** (-m) - m * n * x ** (2.0 * n - 2.0) * A ** (-m - 1.0)
        dN = -2.0 * (1.0 - B) * dB
        dD = (m / 2.0) * n * x ** (n - 1.0) * A ** (m / 2.0 - 1.0)
        dkr_dx = (dN * D - N * dD) / (D * D)
        return N / D, -a * dkr_dx

    def _hermite(self, p, f0, d0):
        """The cubic from (p = -eps, f0, slope d0) to (p = 0, 1, slope 0)."""
        e = self.eps
        s = (p + e) / e
        h00 = 2 * s ** 3 - 3 * s ** 2 + 1
        h10 = s ** 3 - 2 * s ** 2 + s
        h01 = -2 * s ** 3 + 3 * s ** 2
        v = h00 * f0 + h10 * e * d0 + h01 * 1.0
        dh00 = 6 * s ** 2 - 6 * s
        dh10 = 3 * s ** 2 - 4 * s + 1
        dh01 = -6 * s ** 2 + 6 * s
        d = (dh00 * f0 + dh10 * e * d0 + dh01 * 1.0) / e
        return v, d

    def _eval(self, p, exact, join):
        p = np.asarray(p, float)
        v = np.ones_like(p)
        d = np.zeros_like(p)
        lo = p < -self.eps
        mid = (~lo) & (p < 0.0)
        if lo.any():
            v[lo], d[lo] = exact(p[lo])
        if mid.any():
            v[mid], d[mid] = self._hermite(p[mid], *join)
        return v, d

    def S(self, p):
        return self._eval(p, self._S_exact, self._S0)

    def kr(self, p):
        return self._eval(p, self._kr_exact, self._kr0)

    def kr_scalar(self, p):
        """kr and dkr/dp for one float (the column-by-column surface solve); the same formulas as kr()."""
        if p >= 0.0:
            return 1.0, 0.0
        if p >= -self.eps:
            e = self.eps
            s = (p + e) / e
            f0, d0 = self._kr0
            v = (2 * s ** 3 - 3 * s ** 2 + 1) * f0 + (s ** 3 - 2 * s ** 2 + s) * e * d0 + (-2 * s ** 3 + 3 * s ** 2)
            d = ((6 * s ** 2 - 6 * s) * f0 + (3 * s ** 2 - 4 * s + 1) * e * d0 + (-6 * s ** 2 + 6 * s)) / e
            return v, d
        n, m, a = self.n, self.m, self.alpha
        x = -a * p
        A = 1.0 + x ** n
        B = x ** (n - 1.0) * A ** (-m)
        N = (1.0 - B) ** 2
        D = A ** (m / 2.0)
        dB = (n - 1.0) * x ** (n - 2.0) * A ** (-m) - m * n * x ** (2.0 * n - 2.0) * A ** (-m - 1.0)
        dN = -2.0 * (1.0 - B) * dB
        dD = (m / 2.0) * n * x ** (n - 1.0) * A ** (m / 2.0 - 1.0)
        return N / D, -a * (dN * D - N * dD) / (D * D)


def pond(p, delta=0.0):
    """The pond depth h and dh/dp. delta = 0: h = max(p, 0), a kink at 0 (ParFlow's). delta > 0: the C1 pond, h = p^2 / (2
    delta) on [0, delta] and p - delta/2 above, so a pond's start has a continuous slope (it lowers h by at most delta/2)."""
    p = np.asarray(p, float)
    if delta <= 0.0:
        return np.maximum(p, 0.0), (p > 0.0).astype(float)
    h = np.where(p <= 0.0, 0.0, np.where(p < delta, p * p / (2.0 * delta), p - 0.5 * delta))
    dh = np.where(p <= 0.0, 0.0, np.where(p < delta, p / delta, 1.0))
    return h, dh


def pond_scalar(p, delta=0.0):
    if p <= 0.0:
        return 0.0, 0.0
    if delta > 0.0 and p < delta:
        return p * p / (2.0 * delta), p / delta
    return (p - 0.5 * delta, 1.0) if delta > 0.0 else (p, 1.0)


def sheet(h):
    """The kinematic sheet's discharge per unit width q = sqrt(S0)/n h^(5/3) [m^2/d] and dq/dh (C1 at h = 0)."""
    h = np.maximum(np.asarray(h, float), 0.0)
    return A_SHEET * h ** (5.0 / 3.0), (5.0 / 3.0) * A_SHEET * h ** (2.0 / 3.0)
