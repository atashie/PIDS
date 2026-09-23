"""Cumulative mass ledger for the network: in = dS + outlets + overflow + exchange + residual."""
import numpy as np


class Ledger:
    def __init__(self, n_segments, n_outlets):
        self.n, self.n_out = n_segments, n_outlets
        self.inflow_cum = 0.0
        self.dS_cum = 0.0
        self.outlet_cum = np.zeros(n_outlets)
        self.overflow_cum = np.zeros(n_segments)
        self.exchange_cum = np.zeros(n_segments)

    def book(self, dt, inflow, dV, outlet, overflow, exchange):
        """All arguments are RATES [m^3/d] except dV [m^3] (the step's storage change)."""
        self.inflow_cum += float(np.sum(inflow)) * dt
        self.dS_cum += float(np.sum(dV))
        self.outlet_cum += np.asarray(outlet, float) * dt
        self.overflow_cum += np.asarray(overflow, float) * dt
        self.exchange_cum += np.asarray(exchange, float) * dt

    def residual(self):
        return (self.inflow_cum - self.dS_cum - self.outlet_cum.sum()
                - self.overflow_cum.sum() - self.exchange_cum.sum())

    def residual_rel(self):
        scale = max(abs(self.inflow_cum), abs(self.dS_cum), abs(self.outlet_cum.sum()),
                    abs(self.overflow_cum.sum()), abs(self.exchange_cum.sum()), 1e-300)
        return abs(self.residual()) / scale
