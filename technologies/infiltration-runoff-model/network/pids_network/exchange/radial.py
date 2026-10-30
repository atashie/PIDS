"""1-D Richards sub-model normal to a feature wall (plan §3.3, primary exchange engine).

Geometry 'cylindrical': radial coordinate r from the wall r_w to R_out, volumes per unit axial length
(a tunnel, or a channel wall treated at its equivalent radius). 'planar': distance from a wide trench
wall, volumes per unit wall area. Cell-centred finite volume on a log-graded grid, mixed-form Richards
(theta(psi) storage), mass-lumped, backward Euler, Newton with the exact tridiagonal Jacobian.
Inter-cell flux uses the KIRCHHOFF MEAN conductivity: Q = -A [Phi(psi_j) - Phi(psi_i)] / dr, exact for
1-D steady flow between the two states, so dQ/dpsi_i = A K(psi_i)/dr -- the Jacobian needs no dK/dpsi.
Gravity (optional, 'gravity_sign') is added as an upwind K term with a lagged Jacobian (Picard); the W2
legs are gravity-free. Wall BC: ('head', psi_w) | ('seepage', h_ae) [soil->wall only] | ('noflow', None) |
('flux', q) [W4b M3: a prescribed face volume rate in +r per unit axial length (cylindrical) / per unit wall
area (planar) -- the coupler re-advances a chunk with the exchange the network ACCEPTED so the sub-model's
state and the network agree]. Far BC: ('dirichlet', psi_far) [host-slaved] | ('noflow', None) [closed box].
`state()` / `restore(state)` snapshot the march for that re-advance.

Ledger per step: dS = dt (Q_wall - Q_far) to Newton tolerance; I_wall / I_far are cumulative volumes per
unit wall area (positive = into the soil / out through the far boundary)."""
import numpy as np
from scipy.linalg import solve_banded


# ---- W4b-2i M40 (prereg 2026-10-29 §9-3): the sub-models' step record (a diagnostic; the march is unchanged) -------------------
M40_ROLES = ("contact", "flux", "replay", "prepass", "diagnostic")
M40_FIELDS = ("role", "n_acc", "n_fail", "n_trunc", "n_cap", "n_cap_att", "h_min", "h_max", "h_sum", "dt_in", "dt_out", "cap", "n_sub")


class StepLog:
    """M40: every attempted step of a model's marches, in order, with its restores between them. `advance_to` and `replay` open
    one march each (`begin`) and append (h, ok, newton iterations, truncated, cap bound) per attempted step; `restore` marks
    ["restore", reason]. `role` names the next march (the coupler sets it; else the march's kind). `copies` holds the marches
    of diagnostic copies of the model, which are never booked. Nothing here is read by the march or kept in `state()`."""

    def __init__(self):
        self.events, self.role, self.copies = [], None, []

    def begin(self, kind, dt_in, cap):
        mar = dict(role=self.role or kind, dt_in=float(dt_in), cap=float(cap), steps=[], dt_out=None)
        self.role = None
        self.events.append(["march", mar])
        return mar

    def mark(self, reason="restore"):
        self.events.append(["restore", reason])

    def relabel_last(self, role):
        """The last march's role (WL's prepass is known as one only when its restore follows)."""
        for ev in reversed(self.events):
            if ev[0] == "march":
                ev[1]["role"] = role
                return

    def set_last_restore(self, reason):
        for ev in reversed(self.events):
            if ev[0] == "restore":
                ev[1] = reason
                return


def march_fields(marches, cap_src=None):
    """M40_FIELDS for consecutive marches of one model (one, normally): the counts summed, h over the accepted steps, dt_in and
    cap from the first, dt_out and the role from the last. A replay's cap is `cap_src` (its source march's), and its n_cap and
    n_cap_att are NaN (its steps are prescribed); its n_sub is its failures (each halves a prescribed step)."""
    x = np.full(len(M40_FIELDS), np.nan)
    if not marches:
        return x
    F = {f: i for i, f in enumerate(M40_FIELDS)}
    st = [s for m in marches for s in m["steps"]]
    acc = [s for s in st if s[1]]
    last = marches[-1]
    replay = last["role"] == "replay"
    x[F["role"]] = M40_ROLES.index(last["role"])
    x[F["n_acc"]] = len(acc)
    x[F["n_fail"]] = len(st) - len(acc)
    x[F["n_trunc"]] = sum(1 for s in acc if s[3])
    if not replay:
        x[F["n_cap"]] = sum(1 for s in acc if s[4] and not s[3])
        x[F["n_cap_att"]] = sum(1 for s in st if s[4])          # §9-3: attempted, failures and truncated steps included
    if acc:
        h = [s[0] for s in acc]
        x[F["h_min"]], x[F["h_max"]], x[F["h_sum"]] = min(h), max(h), float(np.sum(h))
    x[F["dt_in"]] = marches[0]["dt_in"]
    x[F["dt_out"]] = np.nan if last["dt_out"] is None else last["dt_out"]
    x[F["cap"]] = (np.nan if cap_src is None else float(cap_src)) if replay else marches[0]["cap"]
    x[F["n_sub"]] = x[F["n_fail"]] if replay else 0.0
    return x


def _sign(x):
    return "negative" if x < 0.0 else ("zero" if x == 0.0 else "positive")


class WallMonitor:
    """W4b-2w M33 (prereg 2026-10-13 §8-2, §8-3): a diagnostic on the accepted steps of a march -- it changes nothing in it.

    Per column (one for `RadialRichards`, one per slice for `PlanarStack`) and per accepted step of length h: the wall face's
    gross directional volumes h max(Q0, 0) (into the soil) and h max(-Q0, 0) (out of it), in the model's face-volume units; and,
    where a head p0 is given (not NaN), the supply-limited condition's signed margin m = q - Q_cap, with q = Q0 the step's actual
    face flux and Q_cap = -A_wall (phi(psi_wall) - phi(p0)) / d_w the head-p0 face flux at the step's end state (the face law of
    `_fluxes`). A step violates when m > REL max(|q|, |Q_cap|). No ratio q / Q_cap is formed."""
    REL = 1e-9

    def __init__(self, soil, A_wall, d_w, p0=None, m=1):
        self.soil, self.A_wall, self.d_w = soil, float(A_wall), float(d_w)
        self.p0 = np.broadcast_to(np.asarray(np.nan if p0 is None else p0, float), (m,)).copy()
        self.phi0 = np.where(np.isfinite(self.p0), soil.phi(np.where(np.isfinite(self.p0), self.p0, 0.0)), np.nan)
        self.t = np.zeros(m)
        self.gross_in, self.gross_out = np.zeros(m), np.zeros(m)
        self.n, self.n_viol = np.zeros(m, int), np.zeros(m, int)
        self.m_max = np.full(m, -np.inf)
        self.t_max, self.q_max, self.Qcap_max = np.full(m, np.nan), np.full(m, np.nan), np.full(m, np.nan)
        self.q_end, self.Qcap_end = np.full(m, np.nan), np.full(m, np.nan)

    def see(self, h, phi_wall, Q0, cols=None):
        """One accepted step of the columns `cols` (all: None): h, the wall cells' phi(psi) and the wall face fluxes Q0."""
        cols = np.arange(self.p0.size) if cols is None else np.asarray(cols, int)
        phi_wall, Q0 = np.atleast_1d(np.asarray(phi_wall, float)), np.atleast_1d(np.asarray(Q0, float))
        self.t[cols] += h
        self.gross_in[cols] += h * np.maximum(Q0, 0.0)
        self.gross_out[cols] += h * np.maximum(-Q0, 0.0)
        self.n[cols] += 1
        chk = np.isfinite(self.p0[cols])
        if chk.any():
            c = cols[chk]
            Qcap = -self.A_wall * (phi_wall[chk] - self.phi0[c]) / self.d_w
            q = Q0[chk]
            m = q - Qcap
            self.n_viol[c] += (m > self.REL * np.maximum(np.abs(q), np.abs(Qcap))).astype(int)
            new = m > self.m_max[c]
            cn = c[new]
            self.m_max[cn], self.t_max[cn], self.q_max[cn], self.Qcap_max[cn] = m[new], self.t[cn], q[new], Qcap[new]
            self.q_end[c], self.Qcap_end[c] = q, Qcap

    def summary(self, j=0):
        """Column j: the record's pressure and direction fields (JSON-ready; m_max None when no head was given)."""
        chk = bool(np.isfinite(self.p0[j]))
        f = lambda x: (None if not np.isfinite(x) else float(x))
        return dict(p0=f(self.p0[j]), n_steps=int(self.n[j]), n_viol=int(self.n_viol[j]), ok=(bool(self.n_viol[j] == 0) if chk else None),
                    m_max=(f(self.m_max[j]) if chk and self.n[j] else None), t_max=f(self.t_max[j]), q_at=f(self.q_max[j]),
                    Qcap_at=f(self.Qcap_max[j]), q_end=f(self.q_end[j]), Qcap_end=f(self.Qcap_end[j]),
                    sign_q=(_sign(self.q_max[j]) if chk and np.isfinite(self.q_max[j]) else None),
                    sign_Qcap=(_sign(self.Qcap_max[j]) if chk and np.isfinite(self.Qcap_max[j]) else None),
                    gross_in=float(self.gross_in[j]), gross_out=float(self.gross_out[j]))


class RadialRichards:
    def __init__(self, soil, r_w, r_out, n=48, geometry="cylindrical", gravity_sign=0,
                 dt0=1e-8, rtol=1e-10, max_newton=30):
        if geometry not in ("cylindrical", "planar"):
            raise ValueError("geometry must be cylindrical|planar")
        self.soil, self.r_w, self.r_out, self.n, self.geometry = soil, float(r_w), float(r_out), int(n), geometry
        self.g = float(gravity_sign)
        self.dt0, self.rtol, self.max_newton = dt0, rtol, max_newton
        rf = r_w * (r_out / r_w) ** np.linspace(0.0, 1.0, n + 1)        # log-graded faces
        self.r_f = rf
        self.r_c = 0.5 * (rf[:-1] + rf[1:])
        if geometry == "cylindrical":
            self.V = np.pi * (rf[1:] ** 2 - rf[:-1] ** 2)
            self.A_f = 2.0 * np.pi * rf                                   # all faces incl. wall/far
        else:
            self.V = np.diff(rf)
            self.A_f = np.ones(n + 1)
        self.A_wall = self.A_f[0]
        self.d_c = np.diff(self.r_c)                                      # inter-centre distances
        self.d_w = self.r_c[0] - r_w
        self.d_far = r_out - self.r_c[-1]
        self.t = 0.0
        self.psi = None
        self.I_wall = 0.0
        self.I_far = 0.0
        self.max_ledger_error = 0.0
        self.dt = dt0
        self.n_steps = 0
        self.n_fail = 0
        self.history = []                                                # the last 400 (t, h, ok, it) of the march (post-mortems)
        self.monitor = None                                              # W4b-2w M33: a WallMonitor on the accepted steps, or None
        self.recorder = None                                             # W4b-2c M34: a list of the accepted steps' (h, Q[0]), or None
        self.steplog = None                                              # W4b-2i M40: a StepLog of every attempted step, or None

    # ---- state ----
    def set_initial(self, psi_i):
        self.psi = np.full(self.n, float(psi_i))
        self.t, self.I_wall, self.I_far, self.dt = 0.0, 0.0, 0.0, self.dt0
        self.max_ledger_error = 0.0
        self.S0 = self.storage

    def state(self):
        """The march's state (for a re-advance of the same chunk under another wall condition)."""
        return dict(psi=self.psi.copy(), t=self.t, I_wall=self.I_wall, I_far=self.I_far, dt=self.dt,
                    n_steps=self.n_steps, n_fail=self.n_fail, max_ledger_error=self.max_ledger_error)

    def restore(self, st):
        if self.steplog is not None:                                     # W4b-2i M40: a diagnostic; the state is unchanged
            self.steplog.mark()
        self.psi = st["psi"].copy()
        self.t, self.I_wall, self.I_far, self.dt = st["t"], st["I_wall"], st["I_far"], st["dt"]
        self.n_steps, self.n_fail, self.max_ledger_error = st["n_steps"], st["n_fail"], st["max_ledger_error"]

    @property
    def ledger_closure(self):
        """Cumulative |dS - (I_wall - I_far)| / max(|dS|, |I_wall|): the plan's sub-model diagnostic."""
        dS = self.dS_per_wall
        return abs(dS - (self.I_wall - self.I_far)) / max(abs(dS), abs(self.I_wall), 1e-30)

    @property
    def dS_per_wall(self):
        """Domain storage change per unit wall area [m] -- the resolved references' I(t) (a domain
        integral); equals I_wall - I_far up to the ledger error."""
        return (self.storage - self.S0) / self.A_wall

    @property
    def theta(self):
        return self.soil.theta(self.psi)

    @property
    def storage(self):
        return float(np.sum(self.theta * self.V))

    # ---- fluxes at the new state ----
    def _fluxes(self, psi, wall, far):
        """(Q_faces[n+1]) volume rates in +r; index 0 = wall face, n = far face."""
        s = self.soil
        phi = s.phi(psi)
        Q = np.zeros(self.n + 1)
        Q[1:-1] = -self.A_f[1:-1] * (phi[1:] - phi[:-1]) / self.d_c
        if self.g != 0.0:
            Kup = np.where(psi[:-1] >= psi[1:], s.K(psi[:-1]), s.K(psi[1:]))
            Q[1:-1] += -self.A_f[1:-1] * Kup * self.g
        kind, val = wall
        if kind in ("head", "seepage"):
            Q[0] = -self.A_wall * (phi[0] - s.phi(val)) / self.d_w
        elif kind == "flux":
            Q[0] = float(val)                                   # prescribed; no Jacobian entry
        fk, fv = far
        if fk == "dirichlet":
            Q[-1] = -self.A_f[-1] * (s.phi(fv) - phi[-1]) / self.d_far
        return Q

    def _residual_jac(self, psi, theta_n, dt, wall, far):
        s = self.soil
        Q = self._fluxes(psi, wall, far)
        F = (s.theta(psi) - theta_n) * self.V - dt * (Q[:-1] - Q[1:])
        K = s.K(psi)
        C = s.capacity(psi)
        diag = C * self.V
        upper = np.zeros(self.n)        # J[i, i+1] stored at upper[i+1] for solve_banded
        lower = np.zeros(self.n)        # J[i, i-1] stored at lower[i-1]
        a_over_d = self.A_f[1:-1] / self.d_c
        diag[:-1] += dt * K[:-1] * a_over_d            # dQ_{i+1/2}/dpsi_i = +A K_i/d
        diag[1:] += dt * K[1:] * a_over_d              # dQ_{i+1/2}/dpsi_{i+1} = -A K_{i+1}/d -> F_{i+1}
        upper[1:] = -dt * K[1:] * a_over_d             # dF_i/dpsi_{i+1}
        lower[:-1] = -dt * K[:-1] * a_over_d           # dF_{i+1}/dpsi_i
        kind, _ = wall
        if kind in ("head", "seepage"):
            diag[0] += dt * K[0] * self.A_wall / self.d_w
        if far[0] == "dirichlet":
            diag[-1] += dt * K[-1] * self.A_f[-1] / self.d_far
        ab = np.vstack([upper, diag, lower])
        return F, ab, Q

    def _tol(self, psi, theta_n, dt, Q):
        # mass-relative: the summed residual is the ledger error, so bound it by rtol x the step's own
        # mass turnover (wall flux volume or storage change), divided by the cell count; floored.
        dS = abs(float(np.sum((self.soil.theta(psi) - theta_n) * self.V)))
        turnover = max(dS, abs(dt * Q[0]), abs(dt * Q[-1]))
        # floor: residual entries carry rounding noise ~1e-16 x (theta V) of the largest cell
        floor = 1e-13 * float(np.max(self.V) * self.soil.theta_s)
        return max(self.rtol * turnover / self.n, floor)

    def _newton(self, psi0, theta_n, dt, wall, far):
        """Returns (psi, Q, number of Newton UPDATES taken, converged)."""
        psi = psi0.copy()
        F, ab, Q = self._residual_jac(psi, theta_n, dt, wall, far)
        r0 = np.abs(F).max()
        for it in range(0, self.max_newton + 1):
            if r0 <= self._tol(psi, theta_n, dt, Q):
                return psi, Q, it, True
            if it == self.max_newton:
                break
            try:
                dpsi = solve_banded((1, 1), ab, -F)
            except Exception:
                return psi, Q, it, False
            lam = 1.0
            for _ in range(12):
                psi_t = psi + lam * dpsi
                F_t, ab_t, Q_t = self._residual_jac(psi_t, theta_n, dt, wall, far)
                r_t = np.abs(F_t).max()
                if np.isfinite(r_t) and r_t < r0:
                    psi, F, ab, Q, r0 = psi_t, F_t, ab_t, Q_t, r_t
                    break
                lam *= 0.5
            else:
                return psi, Q, it, False
        return psi, Q, self.max_newton, False

    def step(self, dt, wall, far):
        """One backward-Euler step of length dt; returns (ok, newton_iters)."""
        theta_n = self.soil.theta(self.psi)
        S_n = float(np.sum(theta_n * self.V))
        psi, Q, it, ok = self._newton(self.psi, theta_n, dt, wall, far)
        if ok and wall[0] == "seepage" and Q[0] > 0.0:
            # the seepage face would push water INTO the soil: the fill is dry there -> no flow. The step control
            # sees the ACCEPTED solve's iteration count only (W4b 2026-09-28: summing both solves made `advance_to`
            # shrink the step on every closed-face step -- 1,600 steps per 5-minute chunk instead of ~70)
            psi, Q, it, ok = self._newton(self.psi, theta_n, dt, ("noflow", None), far)
        if not ok:
            return False, it
        self.psi = psi
        self.t += dt
        S_new = float(np.sum(self.soil.theta(psi) * self.V))
        dS = S_new - S_n
        flux = dt * (Q[0] - Q[-1])
        mass_floor = 1e-12 * float(np.max(self.V) * self.soil.theta_s) * self.n   # rounding-level mass
        err = abs(dS - flux) / max(abs(dS), abs(dt * Q[0]), mass_floor)
        self.max_ledger_error = max(self.max_ledger_error, err)
        self.I_wall += dt * Q[0] / self.A_wall
        self.I_far += dt * Q[-1] / self.A_wall
        self.n_steps += 1
        if self.monitor is not None:                                     # W4b-2w M33: a diagnostic; the march is unchanged
            self.monitor.see(dt, self.soil.phi(psi)[0], Q[0])
        if self.recorder is not None:                                    # W4b-2c M34: a diagnostic; the march is unchanged
            self.recorder.append((dt, float(Q[0])))
        return True, it

    def advance_to(self, t_target, wall, far, dt_max_frac=1.0 / 64):
        """Adaptive march to t_target: grow x2 on <= 3 Newton updates, x1.5 on <= 5, keep otherwise, halve on a
        FAILED step; every step capped at dt_max_frac x the interval (temporal resolution). (W4b 2026-09-28, prereg
        §7-5: the former x0.7 on >= 8 updates of an ACCEPTED step ran away -- at a tiny step the saturated cells'
        Jacobian entries vanish, the banded solve degrades, the count climbs, the step shrinks further -- and
        collapsed a dry-wall model whose far boundary had dropped 0.3 m between two recession chunks.)"""
        dt_cap = (t_target - self.t) * dt_max_frac
        eps = 1e-12 * max(1.0, abs(t_target))
        lg = None if self.steplog is None else self.steplog.begin("contact", self.dt, dt_cap)   # W4b-2i M40
        while self.t < t_target - eps:
            h_nat = min(self.dt, dt_cap)
            h = min(h_nat, t_target - self.t)
            truncated = h < h_nat
            capb = bool(self.dt > dt_cap)
            ok, it = self.step(h, wall, far)
            if lg is not None:
                lg["steps"].append((float(h), bool(ok), int(it), bool(truncated), capb))
            self.history.append((self.t, h, ok, it))
            if len(self.history) > 400:
                del self.history[:-400]
            if ok:
                if truncated:
                    pass                                                 # a step cut to land on t_target says nothing about the march
                elif it <= 3:
                    self.dt = h * 2.0
                elif it <= 5:
                    self.dt = h * 1.5
                else:
                    self.dt = h
            else:
                self.n_fail += 1
                self.dt = h * 0.5
                if self.dt < 1e-14:
                    err = RuntimeError(f"dt collapse at t={self.t:.3e} (wall {wall}, far {far}, target {t_target})")
                    err.state = dict(psi=self.psi.copy(), t=self.t, dt_last=h, wall=wall, far=far, t_target=t_target,
                                     I_wall=self.I_wall, I_far=self.I_far, n_steps=self.n_steps, n_fail=self.n_fail,
                                     history=list(self.history))
                    raise err
        self.t = t_target                                                # land exactly (the loop stops within eps)
        if lg is not None:
            lg["dt_out"] = float(self.dt)
        return self

    def replay(self, h, walls, far, t_target, carry):
        """W4b-2c M34 (prereg 2026-10-13 §2.2, §7 deviation 1 (f)): march exactly the steps `h`, step i under walls[i] (the
        contact's own wall up to the first capped step -- the march itself, bit for bit -- then ("flux", q_i)); a step that fails is
        halved, under the same wall, until it succeeds; then land on t_target with the carried step `carry` (the march being
        replayed left it). Returns the number of subdivisions."""
        n_sub = 0
        lg = None if self.steplog is None else self.steplog.begin("replay", self.dt, np.nan)   # W4b-2i M40
        for hh, wall in zip(h, walls):
            todo = [float(hh)]
            while todo:
                x = todo.pop()
                ok, it = self.step(x, wall, far)
                if lg is not None:
                    lg["steps"].append((float(x), bool(ok), int(it), False, None))
                self.history.append((self.t, x, ok, it))
                if len(self.history) > 400:
                    del self.history[:-400]
                if ok:
                    continue
                self.n_fail += 1
                n_sub += 1
                if x < 2e-14:
                    raise RuntimeError(f"replay: step collapse at t={self.t:.3e} (wall {wall}, far {far})")
                todo += [0.5 * x, 0.5 * x]
        self.t = float(t_target)
        self.dt = float(carry)
        if lg is not None:
            lg["dt_out"] = float(self.dt)
        return n_sub
