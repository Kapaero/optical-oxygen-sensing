"""Luminescent dissolved-oxygen (LDO) sensing via phosphorescence lifetime.

An optical oxygen sensor works by exciting a luminophore and measuring how fast
its emission decays. The decay lifetime tau shortens as oxygen concentration
rises (Stern-Volmer quenching) and also depends on temperature. This module
models the decay signal and provides two ways to recover tau from a noisy
measurement.
"""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import curve_fit


@dataclass(frozen=True)
class SensorModel:
    """Parameters of the luminophore and its response."""

    tau0_s: float = 0.003        # unquenched lifetime, s
    ksv: float = 0.2             # Stern-Volmer quenching constant, (mg/L)^-1
    temp_coeff: float = -0.015   # 1/°C, lifetime temperature dependence
    temp_ref_c: float = 25.0     # reference temperature, °C

    def lifetime(self, o2_mg_l: float, temperature_c: float) -> float:
        """Phosphorescence lifetime tau at a given O2 and temperature."""
        tau = self.tau0_s / (1.0 + self.ksv * o2_mg_l)
        tau *= np.exp(self.temp_coeff * (temperature_c - self.temp_ref_c))
        return tau


def decay_model(t, i0, tau):
    """Single-exponential luminescence decay."""
    return i0 * np.exp(-t / tau)


def simulate_decay(model: SensorModel, o2_mg_l: float, temperature_c: float,
                   noise: float = 0.01, n: int = 1000, t_end: float = 0.01,
                   rng: np.random.Generator | None = None):
    """Generate a noisy decay curve. Returns (t, signal, true_tau)."""
    if rng is None:
        rng = np.random.default_rng(0)
    t = np.linspace(0.0, t_end, n)
    tau = model.lifetime(o2_mg_l, temperature_c)
    clean = decay_model(t, 1.0, tau)
    signal = clean + rng.normal(0.0, noise, size=t.shape)
    return t, signal, tau


def estimate_tau_curve_fit(t, signal) -> float:
    """Recover tau by nonlinear least-squares fit of the exponential model."""
    popt, _ = curve_fit(decay_model, t, signal, p0=[1.0, 0.003], maxfev=10000)
    return float(popt[1])


def estimate_tau_log_gradient(t, signal, floor: float = 1e-3) -> float:
    """Recover tau from the slope of log(signal): ln I = ln I0 - t/tau."""
    mask = signal > floor
    log_signal = np.log(signal[mask])
    slope = np.polyfit(t[mask], log_signal, 1)[0]
    return float(-1.0 / slope)


def o2_from_lifetime(model: SensorModel, tau: float, temperature_c: float) -> float:
    """Invert the Stern-Volmer relation to estimate O2 from a measured lifetime."""
    tau_unquenched = model.tau0_s * np.exp(model.temp_coeff * (temperature_c - model.temp_ref_c))
    return (tau_unquenched / tau - 1.0) / model.ksv
