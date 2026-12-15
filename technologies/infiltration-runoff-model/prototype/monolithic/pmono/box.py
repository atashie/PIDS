"""The host box: grid, soil, slopes, Manning and flow-barrier fields, read from a `parflow_host.HostConfig`.

Index order is ParFlow's (k, j, i) with k = 0 the bottom layer; a flat index is (k * ny + j) * nx + i. Face fields:
fbx[k, j, i] scales the face between i and i + 1 (nl_function_eval.c:841-843), fby between j and j + 1, fbz between k
and k + 1.
"""
from dataclasses import dataclass

import numpy as np

from pmono.soil import Soil


@dataclass
class Box:
    nx: int
    ny: int
    nz: int
    dx: float
    dy: float
    dz: np.ndarray                     # (nz,) layer thickness by k, 0 = bottom
    soil: Soil
    Ss: float
    sx: np.ndarray                     # (ny, nx) TopoSlopesX
    sy: np.ndarray                     # (ny, nx) TopoSlopesY
    n_man: np.ndarray                  # (ny, nx) Manning [d m^-1/3]
    Ks: np.ndarray = None              # (nz, ny, nx) saturated conductivity [m/d]; None = the soil's
    porosity: np.ndarray = None        # (nz, ny, nx); None = theta_s
    fbx: np.ndarray = None             # (nz, ny, nx - 1); None = 1
    fby: np.ndarray = None             # (nz, ny - 1, nx)
    fbz: np.ndarray = None             # (nz - 1, ny, nx)

    def __post_init__(self):
        shp = (self.nz, self.ny, self.nx)
        self.dz = np.asarray(self.dz, float)
        assert self.dz.shape == (self.nz,)
        self.Ks = np.full(shp, self.soil.Ks) if self.Ks is None else np.asarray(self.Ks, float)
        self.porosity = np.full(shp, self.soil.theta_s) if self.porosity is None else np.asarray(self.porosity, float)
        self.fbx = np.ones((self.nz, self.ny, self.nx - 1)) if self.fbx is None else np.asarray(self.fbx, float)
        self.fby = np.ones((self.nz, self.ny - 1, self.nx)) if self.fby is None else np.asarray(self.fby, float)
        self.fbz = np.ones((self.nz - 1, self.ny, self.nx)) if self.fbz is None else np.asarray(self.fbz, float)
        for a, s in ((self.Ks, shp), (self.porosity, shp), (self.sx, shp[1:]), (self.sy, shp[1:]), (self.n_man, shp[1:])):
            assert np.shape(a) == s, (np.shape(a), s)

    @property
    def area(self):
        return self.dx * self.dy

    @property
    def n(self):
        return self.nx * self.ny * self.nz

    def cell_volume(self):
        return (self.area * self.dz)[:, None, None] * np.ones((1, self.ny, self.nx))

    @classmethod
    def from_config(cls, cfg):
        """The box of a `parflow_host.HostConfig` as `build_host_run` writes it. The terrain-following grid is not built yet."""
        from pids_network.sidecar import parflow_host as ph
        if cfg.tfg:
            raise NotImplementedError("the terrain-following grid (the pad and FO boxes) is not in the prototype host yet")
        sx, sy = (f[0] for f in cfg.slope_fields())
        fb = []
        for f, cut in ((cfg.fbx_field(), np.s_[:, :, :-1]), (cfg.fby_field(), np.s_[:, :-1, :]), (cfg.fbz_field(), np.s_[:-1])):
            fb.append(None if f is None else np.asarray(f, float)[cut])
        return cls(nx=cfg.nx, ny=cfg.ny, nz=cfg.nz, dx=cfg.dx, dy=cfg.dy, dz=cfg.thick_k(), soil=Soil.of(cfg.soil), Ss=ph.SS,
                   sx=np.asarray(sx, float), sy=np.asarray(sy, float), n_man=np.asarray(cfg.manning_field()[0], float),
                   Ks=cfg.perm_field(), porosity=cfg.porosity_field(), fbx=fb[0], fby=fb[1], fbz=fb[2])
