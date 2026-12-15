"""One radial wall column as a block of the global system (registration §4.2: `exchange.radial.RadialRichards`' residual and
Jacobian kept as they are). The block calls `RadialRichards._residual_jac` unchanged and adds what the coupling needs: d F / d
(wall head), d F / d (far pressure), and the wall face flux Q0 with its derivatives. Units: per unit axial length (cylindrical).

The seepage face is Q0 = -A_wall max(phi(psi_0) - phi(h_ae), 0) / d_w (soil -> fill only): the column takes the seepage wall where
psi_0 > h_ae and the no-flow wall otherwise -- arm A's re-solve of a seepage step that would push water into the soil, applied at
each Newton iterate (radial.py:301-305)."""
import numpy as np
import scipy.sparse as sp

from pids_network.exchange.radial import RadialRichards


class RadialBlock:
    def __init__(self, soil, r_w, r_out, n=96):
        self.rr = RadialRichards(soil, r_w=r_w, r_out=r_out, n=n, geometry="cylindrical")
        self.n = n
        i = np.arange(n)
        self._rows = np.concatenate([i, i[:-1], i[1:]])
        self._cols = np.concatenate([i, i[1:], i[:-1]])

    def wall_used(self, psi, wall):
        if wall[0] == "seepage" and not (psi[0] > wall[1]):
            return ("noflow", None)
        return wall

    def evaluate(self, psi, theta_n, dt, wall, psi_far):
        """(F, J (CSR, n x n), Q faces, dQ0 = {psi0, wall}) at the column state psi; psi_far NaN = a closed far face."""
        w = self.wall_used(psi, wall)
        far = ("noflow", None) if not np.isfinite(psi_far) else ("dirichlet", float(psi_far))
        F, ab, Q = self.rr._residual_jac(psi, theta_n, dt, w, far)
        J = sp.csr_matrix((np.concatenate([ab[1], ab[0, 1:], ab[2, :-1]]), (self._rows, self._cols)), shape=(self.n, self.n))
        K0 = float(self.rr.soil.K(np.array([psi[0]]))[0])
        a = self.rr.A_wall / self.rr.d_w
        if w[0] in ("head", "seepage"):
            dQ0 = dict(psi0=-a * K0, wall=(a * float(self.rr.soil.K(np.array([w[1]]))[0]) if w[0] == "head" else 0.0))
        else:
            dQ0 = dict(psi0=0.0, wall=0.0)
        return F, J, Q, dQ0

    def dF0_dwall(self, wall, dt):
        """d F_0 / d psi_wall for a head wall: F_0 = ... - dt (Q0 - Q1), Q0 = -A (phi(psi_0) - phi(psi_w)) / d_w."""
        return -dt * self.rr.A_wall * float(self.rr.soil.K(np.array([wall[1]]))[0]) / self.rr.d_w

    def dFn_dfar(self, psi_far, dt):
        """d F_{n-1} / d psi_far: F_{n-1} = ... - dt (Q_{n-1} - Q_far), Q_far = -A_f (phi(psi_far) - phi(psi_{n-1})) / d_far."""
        return -dt * self.rr.A_f[-1] * float(self.rr.soil.K(np.array([psi_far]))[0]) / self.rr.d_far
