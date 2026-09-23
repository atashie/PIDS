"""A-priori sorptive clock -- straight port of forward-model/pids_forward/physics/sorptive_closure.py
(disperse leg only: the validated, parameter-free law). q = dI/dt = (S^2/2I) F(zeta), zeta = I/(dtheta r_w),
F = 2 zeta / ln(1 + 2 zeta), S = Parlange (1975) sorptivity in psi-space. Phase-3 record: tunnel
0.97/0.44/0.14 % rel-L2 on SAND/LOAM/SILT; clay at psi_i = -1 excluded (near-saturated edge)."""
import numpy as np

R_W_DEFAULT = 0.05


def parlange_sorptivity(soil, psi_i, psi_w=0.0, n=20001):
    psi = np.linspace(psi_i, psi_w, n)
    th = soil.theta(psi)
    th_i, th0 = float(soil.theta(psi_i)), float(soil.theta(psi_w))
    integrand = (th0 + th - 2.0 * th_i) * soil.K(psi)
    return float(np.sqrt(max(float(np.trapezoid(integrand, psi)), 0.0)))


def F_cylindrical(zeta):
    z = np.asarray(zeta, dtype=float)
    zc = np.where(z > 1e-12, z, 1.0)
    val = np.where(z > 1e-12, 2.0 * zc / np.log1p(2.0 * zc), 1.0)
    return float(val) if np.ndim(zeta) == 0 else val


def dIdt(I, S, dtheta, r_w, F, C=1.0):
    return C * (S * S) / (2.0 * I) * F(I / (dtheta * r_w))


def sorptive_clock(t, S, dtheta, r_w, F, C=1.0, nsub=400):
    t = np.asarray(t, dtype=float)
    if t.size and t[0] <= 0.0:
        raise ValueError("sorptive_clock needs t[0] > 0")
    I = np.empty_like(t)
    I[0] = S * np.sqrt(t[0])
    for i in range(1, t.size):
        Ii, h = I[i - 1], (t[i] - t[i - 1]) / nsub
        for _ in range(nsub):
            Ii = Ii + h * dIdt(max(Ii, 1e-300), S, dtheta, r_w, F, C)
        I[i] = Ii
    return I


def rel_l2(model, ref):
    model, ref = np.asarray(model, dtype=float), np.asarray(ref, dtype=float)
    return float(np.sqrt(np.sum((model - ref) ** 2) / np.sum(ref ** 2)))
