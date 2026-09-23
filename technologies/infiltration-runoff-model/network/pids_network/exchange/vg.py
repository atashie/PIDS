"""van Genuchten (1980) retention + Mualem (1976) conductivity, numpy, with the Vogel/Ippisch
air-entry cap as an OPTION. Port of forward-model/pids_forward/physics/constitutive.py (the engine the
resolved references were made with; h_s = -0.02 m there). h_s = 0 gives ParFlow's plain vG-Mualem.
Sign: psi < 0 unsaturated. Units m, m/day. Adds a tabulated Kirchhoff potential Phi(psi) = int K dpsi
(the sub-model's inter-cell conductivity is the Kirchhoff mean)."""
from dataclasses import dataclass, field

import numpy as np


@dataclass
class VanGenuchten:
    theta_r: float
    theta_s: float
    alpha: float
    n: float
    Ks: float
    L: float = 0.5
    h_s: float = 0.0
    _phi_psi: np.ndarray = field(default=None, repr=False, compare=False)
    _phi_val: np.ndarray = field(default=None, repr=False, compare=False)

    @property
    def m(self):
        return 1.0 - 1.0 / self.n

    @property
    def Sc(self):
        u_s = self.alpha * (-self.h_s)
        return (1.0 + u_s ** self.n) ** (-self.m)

    def effective_saturation(self, psi):
        u = self.alpha * np.maximum(-np.asarray(psi, float), 0.0)
        se_vg = (1.0 + u ** self.n) ** (-self.m)
        return np.minimum(se_vg / self.Sc, 1.0)

    def theta(self, psi):
        return self.theta_r + self.effective_saturation(psi) * (self.theta_s - self.theta_r)

    def K(self, psi):
        se = self.effective_saturation(psi)
        sc = self.Sc
        num = 1.0 - (1.0 - (se * sc) ** (1.0 / self.m)) ** self.m
        den = 1.0 - (1.0 - sc ** (1.0 / self.m)) ** self.m
        return self.Ks * se ** self.L * (num / den) ** 2

    def capacity(self, psi):
        psi = np.asarray(psi, float)
        u = self.alpha * np.maximum(-psi, 0.0)
        c_vg = ((self.theta_s - self.theta_r) * self.alpha * self.m * self.n * u ** (self.n - 1.0)
                * (1.0 + u ** self.n) ** (-self.m - 1.0))
        return np.where(psi < self.h_s, c_vg / self.Sc, 0.0)

    # ---- Kirchhoff matric flux potential, tabulated once per soil ----
    def _build_phi(self):
        neg = -np.geomspace(1e5, 1e-8, 20000)                 # ascending psi from -1e5 to -1e-8
        psi_tab = np.concatenate([neg, [0.0]])
        psi_tab = psi_tab[psi_tab < self.h_s] if self.h_s < 0 else psi_tab
        psi_tab = np.append(psi_tab, self.h_s)
        K = self.K(psi_tab)
        phi = np.concatenate([[0.0], np.cumsum(0.5 * (K[1:] + K[:-1]) * np.diff(psi_tab))])
        self._phi_psi, self._phi_val = psi_tab, phi

    def phi(self, psi):
        """Phi(psi) = int_{-1e5}^{psi} K dpsi'  [m^2/day]; linear (K = Ks) above the air-entry head."""
        if self._phi_psi is None:
            self._build_phi()
        psi = np.asarray(psi, float)
        base = np.interp(np.minimum(psi, self.h_s), self._phi_psi, self._phi_val)
        return base + self.Ks * np.maximum(psi - self.h_s, 0.0)

    def kirchhoff(self, a, b):
        """int_a^b K dpsi."""
        return float(self.phi(b) - self.phi(a))
