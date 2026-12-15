"""C1 (registration §3: V4, the RC drywell, dry clay) as one monolithic system: the host, the 21 network stores, the wall columns
(a wet and a dry radial column per channel segment, one per drywell slice), the sump capture, in one backward-Euler Newton system.
The construction is arm A's own (w4b2.v4_kw -> w4b_ladder.chain -> chain_rc; the coupler's placement, ring and band rules), read,
not re-derived. DIFFERENCES.md part B lists what changes and why.

Unknowns, in this order (the `layout` slices): host pressure p (nz ny nx); segment volumes V; wall valves r [m^3/d] (one per segment:
the cut of the head-wall flux an empty store cannot supply, 0 unless the store is empty); wet columns; dry columns; drywell slice columns;
capture c and spill s per sump cell [m^3/d]; overflow O of the segments without a sump [m^3/d]. Every residual row is in m^3 over
the step (the radial rows times a constant length, `row_scale`)."""
import numpy as np

from pids_network.exchange.gate import H_AE_SAND
from pids_network.sidecar import parflow_host as ph
from pmono.box import Box
from pmono.host import Host
from pmono.radial_block import RadialBlock

N_RAD = 96                                                        # w4b_ladder.N_SUB
R_OUT = 0.5                                                       # w4b_ladder.R_OUT


class C1:
    def __init__(self, soil="clay", ic="dry", ramp_width=0.0625, dw_share="headflux"):
        import w4b2
        import w4b_ladder as w
        psi_i, cfg, S_eff, kw = w4b2.v4_kw(soil, ic, "rc", "L1")
        net, seg_sump, seg_kernel, _z_rim, spill_to, far_field, info, return_to = w.chain(cfg, "rc", S_eff, **kw["chain_kw"])
        self.psi_i, self.cfg, self.S_eff, self.net, self.info = float(psi_i), cfg, float(S_eff), net, info
        self.host = Host(Box.from_config(cfg))
        self.vg = ph.vg_of(cfg)                                   # coupler_for: submodel soil = the host's van Genuchten (h_s 0)
        self.h_ae = H_AE_SAND
        self.ramp_width = float(ramp_width)
        if dw_share not in ("headflux", "cap"):
            raise ValueError("dw_share must be headflux|cap")
        self.dw_share = dw_share
        self.band = np.asarray(cfg.band_layers(), int)            # k ascending (parflow_host.band_layers)
        self.c_band = np.asarray(cfg.centre_depth_k(), float)[self.band]
        self.t_band = np.asarray(cfg.thick_k(), float)[self.band]
        segs = net.segments
        self.channels = [k for k, s in enumerate(segs) if s.kind == "channel"]
        self.k_dw = next(k for k, s in enumerate(segs) if s.kind == "drywell")
        self.sumps = [c for k in self.channels for c in seg_sump.get(segs[k].sid, [])]
        self.sump_seg = [k for k in self.channels for _c in seg_sump.get(segs[k].sid, [])]
        self.exit = tuple(w.EXIT)
        if set(spill_to.values()) != {self.exit} or set(return_to.values()) != {self.exit}:
            raise ValueError("C1 expects every spill and return at the exit cell")
        sealed = set(self.sumps) | {tuple(c) for c in cfg.seal_extra}          # coupler.py:358-360 (M23, M26)
        self.place = {k: [c for c in seg_kernel[segs[k].sid] if c not in sealed] for k in range(len(segs))}
        self.ring = {k: [tuple(c) for c in far_field["cells"][segs[k].sid]] for k in self.channels}
        self.r_eq = (2 * segs[0].D + segs[0].w) / (2 * np.pi)                   # coupler.py:552
        dws = info["drywells"][segs[self.k_dw].sid]
        height, thick, depth = (np.asarray(f(), float) for f in (cfg.centre_height_k, cfg.thick_k, cfg.centre_depth_k))
        ks = np.asarray(dws["layers"], int)
        wts = np.asarray(dws["weights"], float)
        self.dw = dict(k=ks, z=height[ks], t=thick[ks], depth=depth[ks], kernel=[tuple(c) for c in dws["kernel"]], weights=wts / wts.sum(),
                       ring=[tuple(c) for c in dws["ring"]], f_wall=float(dws["f_wall"]), sink=net.index[dws["sink"]])
        self.r_dw = float(np.sqrt(segs[self.k_dw].plan_area / np.pi))
        self.blk_ch = RadialBlock(self.vg, r_w=self.r_eq, r_out=R_OUT, n=N_RAD)
        self.blk_dw = RadialBlock(self.vg, r_w=self.r_dw, r_out=float(dws.get("r_out", R_OUT)), n=N_RAD)
        self.overflow_to = dict(net.overflow_to)                               # {drywell: 19}
        self.no_sump = [k for k in range(len(segs)) if k not in set(self.sump_seg)]   # segments 19 and 20: an overflow unknown each
        n_seg, n_ch, n_sl, n_su = len(segs), len(self.channels), ks.size, len(self.sumps)
        sizes = [("p", self.host.N), ("V", n_seg), ("r", n_seg), ("wet", n_ch * N_RAD), ("dry", n_ch * N_RAD), ("dw", n_sl * N_RAD),
                 ("c", n_su), ("s", n_su), ("O", len(self.no_sump))]
        self.layout, o = {}, 0
        for name, m in sizes:
            self.layout[name] = slice(o, o + m)
            o += m
        self.n = o
        self.shape = (o,)
        self.Vmax = net.V_max()
        self.row_scale = np.ones(o)                               # radial rows per unit axial length -> m^3
        self.row_scale[self.layout["wet"]] = segs[0].L
        self.row_scale[self.layout["dry"]] = segs[0].L
        self.row_scale[self.layout["dw"]] = np.repeat(self.dw["t"] * self.dw["f_wall"], N_RAD)

    def initial(self):
        """t = 0: the host at psi_i, empty stores, no valve cut, the columns at the ring layers' thickness-weighted mean (psi_i on
        the uniform initial field), no capture, spill or overflow."""
        x = np.zeros(self.n)
        L = self.layout
        x[L["p"]] = self.psi_i
        for b in ("wet", "dry", "dw"):
            x[L[b]] = self.psi_i
        return x

    # ---- the old state and the meters ------------------------------------------------------------------------------------
    def old_of(self, x):
        from pmono.host import OldState
        L = self.layout
        return dict(host=OldState.of(self.host, x[L["p"]]), V=x[L["V"]].copy(),
                    th_wet=self.vg.theta(x[L["wet"]]).reshape(-1, N_RAD), th_dry=self.vg.theta(x[L["dry"]]).reshape(-1, N_RAD),
                    th_dw=self.vg.theta(x[L["dw"]]).reshape(-1, N_RAD))

    def host_p(self, x):
        return np.asarray(x, float)[self.layout["p"]]

    def edge_out(self, x):
        return self.host.edge_out(self.host_p(x))

    def soil_water(self, x):
        return self.host.soil_water(self.host_p(x))

    def ss_water(self, x):
        return self.host.ss_water(self.host_p(x))

    def pond_volume(self, x):
        return self.host.pond_volume(self.host_p(x))

    def rain_volume(self, rain, h):
        return h * self.host.box.area * self.host.box.nx * self.host.box.ny * float(rain)

    def drywell_head(self, V):
        """(h, {segment: dh/dV}) of the drywell's wall head. Registration §6.3 (Arik, 2026-12-15, after C1's stall at 0.241 d):
        arm A's full drywell takes h = max(h_sink, top) (coupler.py:641-645), a jump at "full"; here the extra head
        max(h_sink - top, 0) is blended in linearly over the last `ramp_width` of the drywell's depth, beta = clip((h(V) - (top -
        w))/w, 0, 1), h = h(V) + beta max(h_sink - top, 0). Arm A's law is the zero-width limit; at V_max it is reached exactly."""
        segs = self.net.segments
        k, sk = self.k_dw, self.dw["sink"]
        seg, sink = segs[k], segs[sk]
        top, w = seg.z_bed + seg.D, self.ramp_width
        h = seg.h_of_V(min(max(V[k], 0.0), self.Vmax[k]))
        dh_k = seg.dh_dV if 0.0 < V[k] < self.Vmax[k] else 0.0
        x = (h - (top - w)) / w
        beta = min(max(x, 0.0), 1.0)
        dbeta = 1.0 / w if 0.0 < x < 1.0 else 0.0
        h_s = sink.h_of_V(min(max(V[sk], 0.0), self.Vmax[sk]))
        ex = max(h_s - top, 0.0)
        dex = sink.dh_dV if (h_s > top and 0.0 < V[sk] < self.Vmax[sk]) else 0.0
        return h + beta * ex, {k: dh_k * (1.0 + dbeta * ex), sk: beta * dex}

    def row_block(self, i):
        """The block a row belongs to (failure logs): p:sump-top | p:top | p:soil | V | r | wet | dry | dw | c | s | O."""
        for name, sl in self.layout.items():
            if sl.start <= i < sl.stop:
                if name != "p":
                    return name
                kk, j, ii = np.unravel_index(i - sl.start, self.host.shape)
                if kk == self.host.shape[0] - 1:
                    return "p:sump-top" if (j, ii) in self.sumps else "p:top"
                return "p:soil"
        return "?"

    # ---- the residual ------------------------------------------------------------------------------------------------------
    def residual(self, x, old, dt, rain, src=None, jacobian=False, info=None):
        """F(x) [m^3, rows scaled by `row_scale`] for one backward-Euler step from `old`; with jacobian=True also dF/dx (CSC).
        `info` (a dict) receives the exchange per segment E [m^3/d, + = fill -> soil] and the network's link rates."""
        from pmono.contacts import channel_contact, dw_cut, slice_wet
        import scipy.sparse as sp
        x = np.asarray(x, float)
        L, host, net, segs = self.layout, self.host, self.net, self.net.segments
        nz, ny, nx = host.shape
        p = x[L["p"]].reshape(host.shape)
        V, r = x[L["V"]], x[L["r"]]
        W = x[L["wet"]].reshape(-1, N_RAD)
        Dr = x[L["dry"]].reshape(-1, N_RAD)
        Dw = x[L["dw"]].reshape(-1, N_RAD)
        c, s, O = x[L["c"]], x[L["s"]], x[L["O"]]
        F = np.zeros(self.n)
        src3 = np.zeros(host.shape)                               # m^3/d into the host cells
        rows, cols, vals = [], [], []                             # the Jacobian's entries outside the host block (unscaled)
        dsrc = []                                                 # (host flat index, unknown index, d src / d unknown)
        E = np.zeros(len(segs))
        dE = []                                                   # (segment, unknown index, d E / d unknown)

        def put(r_, c_, v_):
            rows.append(np.atleast_1d(np.asarray(r_, np.int64)))
            cols.append(np.atleast_1d(np.asarray(c_, np.int64)))
            vals.append(np.atleast_1d(np.asarray(v_, float)))

        hidx = lambda k, j, i: (k * ny + j) * nx + i
        iV = lambda k: L["V"].start + k
        ir = lambda k: L["r"].start + k
        A_w, d_w = self.blk_ch.rr.A_wall, self.blk_ch.rr.d_w

        # ---- channels: the lumped contact, the wet and dry columns, the placement ----
        for m, k in enumerate(self.channels):
            seg = segs[k]
            Vc = min(max(V[k], 0.0), self.Vmax[k])
            cc = channel_contact(seg, Vc, self.c_band, self.t_band, self.h_ae)
            S_, U_ = float(cc.s.sum()), float(cc.u.sum())
            dS_, dU_ = float(cc.d_s.sum()), float(cc.d_u.sum())
            j = k
            ring = self.ring[k]
            psi_r = np.mean([p[self.band, jj, ii] for (jj, ii) in ring], axis=0)
            ring_idx = [[hidx(kb, jj, ii) for (jj, ii) in ring] for kb in self.band]
            # wet column
            a_w = cc.s * (psi_r + cc.off_wet)
            far_w = float(a_w.sum() / S_)
            dfar_w_dV = float(((cc.d_s * (psi_r + cc.off_wet) + cc.s * cc.d_off_wet).sum() * S_ - a_w.sum() * dS_) / S_ ** 2)
            o_w = L["wet"].start + m * N_RAD
            Fw, Jw, Qw, dQw = self.blk_ch.evaluate(W[m], old["th_wet"][m], dt, ("head", cc.head), far_w)
            wet, Lk = cc.wet, seg.L
            Fw = Fw.copy()
            Fw[0] += dt * r[k] / (Lk * wet)                         # the valve's cut leaves the column's wall face
            F[o_w:o_w + N_RAD] = Fw
            Jw = Jw.tocoo()
            put(o_w + Jw.row, o_w + Jw.col, Jw.data)
            dF0_dhead = -dt * dQw["wall"]
            put(o_w, iV(k), dF0_dhead * cc.d_head - dt * r[k] / (Lk * wet ** 2) * cc.d_wet)
            put(o_w, ir(k), dt / (Lk * wet))
            dFn = self.blk_ch.dFn_dfar(far_w, dt)
            put(o_w + N_RAD - 1, iV(k), dFn * dfar_w_dV)
            for b, idxs in enumerate(ring_idx):
                put([o_w + N_RAD - 1] * len(idxs), idxs, [dFn * cc.s[b] / S_ / len(idxs)] * len(idxs))
            Ew = Qw[0] * Lk * wet - r[k]
            dEw = [(o_w, dQw["psi0"] * Lk * wet), (iV(k), dQw["wall"] * cc.d_head * Lk * wet + Qw[0] * Lk * cc.d_wet), (ir(k), -1.0)]
            # dry column
            o_d = L["dry"].start + m * N_RAD
            closed = cc.dry_closed or wet >= 1.0 - 1e-12
            wall_d = ("noflow", None) if closed else ("seepage", self.h_ae)
            if U_ > 0:
                a_d = cc.u * (psi_r + cc.off_dry)
                far_d = float(a_d.sum() / U_)
                dfar_d_dV = float(((cc.d_u * (psi_r + cc.off_dry) + cc.u * cc.d_off_dry).sum() * U_ - a_d.sum() * dU_) / U_ ** 2)
            else:
                far_d, dfar_d_dV = float("nan"), 0.0
            Fd, Jd, Qd, dQd = self.blk_ch.evaluate(Dr[m], old["th_dry"][m], dt, wall_d, far_d)
            F[o_d:o_d + N_RAD] = Fd
            Jd = Jd.tocoo()
            put(o_d + Jd.row, o_d + Jd.col, Jd.data)
            if U_ > 0:
                dFn_d = self.blk_ch.dFn_dfar(far_d, dt)
                put(o_d + N_RAD - 1, iV(k), dFn_d * dfar_d_dV)
                for b, idxs in enumerate(ring_idx):
                    put([o_d + N_RAD - 1] * len(idxs), idxs, [dFn_d * cc.u[b] / U_ / len(idxs)] * len(idxs))
            Ed = Qd[0] * Lk * (1.0 - wet)
            dEd = [(o_d, dQd["psi0"] * Lk * (1.0 - wet)), (iV(k), -Qd[0] * Lk * cc.d_wet)]
            E[k] = Ew + Ed
            dE += [(k, u_, v_) for u_, v_ in dEw + dEd]
            # placement: lay_b = Ew s_b / S + Ed u_b / U into each placement cell (coupler.py:1680-1693)
            ws, dws = cc.s / S_, (cc.d_s * S_ - cc.s * dS_) / S_ ** 2
            if U_ > 0:
                wu, dwu = cc.u / U_, (cc.d_u * U_ - cc.u * dU_) / U_ ** 2
            else:
                wu, dwu = np.zeros_like(cc.u), np.zeros_like(cc.u)
            lay = Ew * ws + Ed * wu
            npl = len(self.place[k])
            for (jj, ii) in self.place[k]:
                src3[self.band, jj, ii] += lay / npl
                for b, kb in enumerate(self.band):
                    hi_ = hidx(kb, jj, ii)
                    for u_, v_ in dEw:
                        dsrc.append((hi_, u_, v_ * ws[b] / npl))
                    for u_, v_ in dEd:
                        dsrc.append((hi_, u_, v_ * wu[b] / npl))
                    dsrc.append((hi_, iV(k), (Ew * dws[b] + Ed * dwu[b]) / npl))

        # ---- the drywell: one column per slice, a head / seepage ramp (DIFFERENCES B8), the valve's cut by wet thickness ----
        k = self.k_dw
        seg = segs[k]
        dw = self.dw
        hd, dh_seg = self.drywell_head(V)                              # registration §6.3: the blended full-drywell head
        dh = {iV(kk): v for kk, v in dh_seg.items() if v != 0.0}
        f, df = slice_wet(hd, dw["z"], self.ramp_width, self.h_ae)
        sc = dw["t"] * dw["f_wall"]                                # m: E_i = Q0_i sc_i (Q0 per unit wall length)
        A_d, dd_w = self.blk_dw.rr.A_wall, self.blk_dw.rr.d_w
        phi_ae = float(self.vg.phi(np.array([self.h_ae]))[0])
        n_sl = dw["k"].size
        psi0 = Dw[:, 0]
        phi0, K0 = self.vg.phi(psi0), self.vg.K(psi0)
        p_i = hd - dw["z"]
        phip, Kp = self.vg.phi(p_i), self.vg.K(p_i)
        qh = -A_d * (phi0 - phip) / dd_w
        dqh_d0, dqh_dp = -A_d * K0 / dd_w, A_d * Kp / dd_w
        act = psi0 > self.h_ae
        qs = np.where(act, -A_d * (phi0 - phi_ae) / dd_w, 0.0)
        dqs_d0 = np.where(act, -A_d * K0 / dd_w, 0.0)
        # the valve's cut, shared among the slices (DIFFERENCES B7): "headflux" in proportion to each slice's positive head flux,
        # "cap" as arm A's capped replay on C1 (one common cap on the head fluxes, gains kept); pmono.contacts.dw_cut
        a_w = f * sc
        cut, dcut_dr, dcut_dq, dcut_da = dw_cut(self.dw_share, r[k], qh, a_w)
        dcut_dpsi0_all = dcut_dq * dqh_d0[None, :]                                    # (i, j): d cut_i / d psi0_j
        dcut_dh_all = dcut_dq @ dqh_dp + dcut_da @ (df * sc)                          # d cut_i / d h
        Q0 = f * qh + (1.0 - f) * qs - cut / sc
        dQ0_d0_own = f * dqh_d0 + (1.0 - f) * dqs_d0                # before the cut's dependence
        dQ0_dh_nocut = df * (qh - qs) + f * dqh_dp
        for i_s in range(n_sl):
            kk = dw["k"][i_s]
            o_s = L["dw"].start + i_s * N_RAD
            ring_s = [hidx(kk, jj, ii) for (jj, ii) in dw["ring"]]
            far_s = float(np.mean([p[kk, jj, ii] for (jj, ii) in dw["ring"]]))
            Fs, Js, Qs, _ = self.blk_dw.evaluate(Dw[i_s], old["th_dw"][i_s], dt, ("noflow", None), far_s)
            Fs = Fs.copy()
            Fs[0] -= dt * Q0[i_s]
            F[o_s:o_s + N_RAD] = Fs
            Js = Js.tocoo()
            put(o_s + Js.row, o_s + Js.col, Js.data)
            dQ0_dpsi0 = -dcut_dpsi0_all[i_s] / sc[i_s]
            dQ0_dpsi0[i_s] += dQ0_d0_own[i_s]
            dQ0_dh = dQ0_dh_nocut[i_s] - dcut_dh_all[i_s] / sc[i_s]
            nzj = np.flatnonzero(dQ0_dpsi0)
            if nzj.size:
                put([o_s] * nzj.size, L["dw"].start + nzj * N_RAD, -dt * dQ0_dpsi0[nzj])
            for u_, v_ in dh.items():
                put(o_s, u_, -dt * dQ0_dh * v_)
            put(o_s, ir(k), dt * dcut_dr[i_s] / sc[i_s])
            dFn = self.blk_dw.dFn_dfar(far_s, dt)
            put([o_s + N_RAD - 1] * len(ring_s), ring_s, [dFn / len(ring_s)] * len(ring_s))
            Ei = Q0[i_s] * sc[i_s]
            E[k] += Ei
            dEi = [(L["dw"].start + jn * N_RAD, dQ0_dpsi0[jn] * sc[i_s]) for jn in nzj] + [(ir(k), -dcut_dr[i_s])] \
                + [(u_, dQ0_dh * v_ * sc[i_s]) for u_, v_ in dh.items()]
            dE += [(k, u_, v_) for u_, v_ in dEi]
            for (jj, ii), wg in zip(dw["kernel"], dw["weights"]):
                src3[kk, jj, ii] += Ei * wg
                hi_ = hidx(kk, jj, ii)
                for u_, v_ in dEi:
                    dsrc.append((hi_, u_, v_ * wg))

        # ---- capture, spill, overflow into the host's top cells ----
        ktop = nz - 1
        for i_c, (jj, ii) in enumerate(self.sumps):
            src3[ktop, jj, ii] -= c[i_c] + s[i_c]
            hi_ = hidx(ktop, jj, ii)
            dsrc.append((hi_, L["c"].start + i_c, -1.0))
            dsrc.append((hi_, L["s"].start + i_c, -1.0))
            he = hidx(ktop, *self.exit)
            src3[ktop][self.exit] += s[i_c]
            dsrc.append((he, L["s"].start + i_c, 1.0))
        for i_o, k_o in enumerate(self.no_sump):
            if k_o not in self.overflow_to:
                src3[ktop][self.exit] += O[i_o]
                dsrc.append((hidx(ktop, *self.exit), L["O"].start + i_o, 1.0))
        if src is not None:
            src3 += np.asarray(src, float).reshape(host.shape)

        # ---- the host rows ----
        if jacobian:
            Fh, Jh = host.residual(p, old["host"], dt, rain, src=src3, jacobian=True)
        else:
            Fh = host.residual(p, old["host"], dt, rain, src=src3)
        F[L["p"]] = Fh
        if dsrc:
            dsa = np.array(dsrc, float)
            put(dsa[:, 0].astype(np.int64), dsa[:, 1].astype(np.int64), -dt * dsa[:, 2])

        # ---- the segment rows ----
        hseg = net.h_of_V_ext(V)
        rates, _ = net.rates(hseg)
        Jn = net.jacobian_dh(hseg) * net.dh_dV()[None, :]
        I = np.zeros(len(segs))
        for i_c, k_c in enumerate(self.sump_seg):
            I[k_c] += c[i_c]
            put(iV(k_c), L["c"].start + i_c, -dt)
        Oout, Oin = np.zeros(len(segs)), np.zeros(len(segs))
        for i_o, k_o in enumerate(self.no_sump):
            Oout[k_o] += O[i_o]
            put(iV(k_o), L["O"].start + i_o, dt)
            if k_o in self.overflow_to:
                Oin[self.overflow_to[k_o]] += O[i_o]
                put(iV(self.overflow_to[k_o]), L["O"].start + i_o, -dt)
        F[L["V"]] = V - old["V"] - dt * (I + rates - E - Oout + Oin)
        if info is not None:
            info.update(E=E.copy(), rates=np.asarray(rates, float).copy())
        nz_r, nz_c = np.nonzero(np.eye(len(segs)) - dt * Jn)
        put(L["V"].start + nz_r, L["V"].start + nz_c, (np.eye(len(segs)) - dt * Jn)[nz_r, nz_c])
        for k_e, u_, v_ in dE:
            put(iV(k_e), u_, dt * v_)

        # ---- complementarity rows (semismooth min; the derivative of the active branch) ----
        for k in range(len(segs)):                                  # the valve: min(V, r dt)
            a, b = V[k], r[k] * dt
            F[ir(k)] = min(a, b)
            put(ir(k), iV(k) if a <= b else ir(k), 1.0 if a <= b else dt)
        for i_c, ((jj, ii), k_c) in enumerate(zip(self.sumps, self.sump_seg)):
            a, b = (c[i_c] + s[i_c]) * dt, -p[ktop, jj, ii] * host.box.area     # no pond on a sump cell
            row = L["c"].start + i_c
            F[row] = min(a, b)
            if a <= b:
                put([row, row], [L["c"].start + i_c, L["s"].start + i_c], [dt, dt])
            else:
                put(row, hidx(ktop, jj, ii), -host.box.area)
            a, b = s[i_c] * dt, self.Vmax[k_c] - V[k_c]                # spill only when the segment is full
            row = L["s"].start + i_c
            F[row] = min(a, b)
            put(row, L["s"].start + i_c if a <= b else iV(k_c), dt if a <= b else -1.0)
        for i_o, k_o in enumerate(self.no_sump):                      # overflow only when full
            a, b = O[i_o] * dt, self.Vmax[k_o] - V[k_o]
            row = L["O"].start + i_o
            F[row] = min(a, b)
            put(row, L["O"].start + i_o if a <= b else iV(k_o), dt if a <= b else -1.0)

        F *= self.row_scale
        if not jacobian:
            return F
        Jh = Jh.tocoo()
        R = np.concatenate([Jh.row.astype(np.int64)] + rows)
        C = np.concatenate([Jh.col.astype(np.int64)] + cols)
        Vv = np.concatenate([Jh.data] + vals)
        J = sp.csc_matrix((Vv * self.row_scale[R], (R, C)), shape=(self.n, self.n))
        return F, J
