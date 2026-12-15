"""ParFlow's van Genuchten closures for the host, with derivatives in the pressure head p [m].

Saturation (problem_saturation.c, VanGenuchten): S = SRes + (1 - SRes) / (1 + (alpha |p|)^n)^m for p < 0, else 1, with
SRes = theta_r / theta_s (the deck's `Saturation.SRes`, parflow_host.build_host_run). Relative permeability
(problem_phase_rel_perm.c:786-789, no lookup table: `RelPerm.NumSamplePoints` defaults to 0, line 1896):
kr = (1 - (a h)^(n-1) / (1 + (a h)^n)^m)^2 / (1 + (a h)^n)^(m/2) for p < 0, else 1, h = |p|. The same functions as
`pids_network.exchange.vg.VanGenuchten` with h_s = 0 (tests/test_soil.py). The bracket is evaluated in the equal form
1 - (1 + (a h)^-n)^-m = -expm1(-m log1p((a h)^-n)), which does not cancel in dry soil.
"""
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Soil:
    theta_r: float
    theta_s: float
    alpha: float
    n: float
    Ks: float

    @classmethod
    def of(cls, name):
        from pids_network.sidecar import parflow_host as ph
        s = ph.SOILS[name]
        return cls(theta_r=s["theta_r"], theta_s=s["theta_s"], alpha=s["alpha"], n=s["n"], Ks=s["Ks"])

    @property
    def m(self):
        return 1.0 - 1.0 / self.n

    @property
    def sres(self):
        return self.theta_r / self.theta_s

    def sat(self, p):
        """(S, dS/dp)."""
        p = np.asarray(p, float)
        S, dS = np.ones_like(p), np.zeros_like(p)
        neg = p < 0
        u = self.alpha * (-p[neg])
        un = u ** self.n
        A = 1.0 + un
        S[neg] = self.sres + (1.0 - self.sres) * A ** (-self.m)
        dS[neg] = (1.0 - self.sres) * self.m * self.n * self.alpha * (un / u) * A ** (-self.m - 1.0)
        return S, dS

    def kr(self, p):
        """(kr, dkr/dp)."""
        p = np.asarray(p, float)
        kr, dkr = np.ones_like(p), np.zeros_like(p)
        neg = p < 0
        u = self.alpha * (-p[neg])
        m, n = self.m, self.n
        x = u ** (-n)
        c = -np.expm1(-m * np.log1p(x))                        # 1 - (1 + x)^-m
        A = 1.0 + u ** n
        Am = A ** (-m / 2.0)
        kr[neg] = c * c * Am
        dc_dh = -m * n * self.alpha * (x / u) * (1.0 + x) ** (-m - 1.0)
        dA_dh = n * self.alpha * u ** (n - 1.0)
        dkr_dh = 2.0 * c * dc_dh * Am - 0.5 * m * c * c * Am / A * dA_dh
        dkr[neg] = -dkr_dh                                     # h = -p
        return kr, dkr
