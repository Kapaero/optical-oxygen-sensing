"""Optical oxygen sensing demo.

Shows the decay signal, the Stern-Volmer calibration curve, and a comparison of
two lifetime-estimation methods across noise levels.

Usage:
    python main.py
Figures are written to assets/.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from oxygen_sensing.sensor import (
    SensorModel,
    estimate_tau_curve_fit,
    estimate_tau_log_gradient,
    o2_from_lifetime,
    simulate_decay,
)

ASSETS = "assets"


def plot_decay_curves(model):
    fig, ax = plt.subplots(figsize=(10, 5))
    rng = np.random.default_rng(1)
    for o2 in (0.0, 3.0, 8.0):
        t, signal, tau = simulate_decay(model, o2, 25.0, noise=0.01, rng=rng)
        ax.plot(t * 1000, signal, lw=0.8, alpha=0.9,
                label=f"[O₂] = {o2:.0f} mg/L (τ = {tau*1000:.2f} ms)")
    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Normalized intensity")
    ax.set_title("Phosphorescence decay at different oxygen concentrations")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS, "decay_curves.png"), dpi=120)
    plt.close(fig)


def plot_calibration(model):
    o2_values = np.linspace(0, 12, 25)
    taus = [model.lifetime(o2, 25.0) * 1000 for o2 in o2_values]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(o2_values, taus, "o-", lw=1.6, ms=4)
    ax.set_xlabel("Dissolved oxygen (mg/L)")
    ax.set_ylabel("Lifetime τ (ms)")
    ax.set_title("Stern–Volmer calibration: lifetime vs. oxygen")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS, "calibration.png"), dpi=120)
    plt.close(fig)


def plot_method_comparison(model):
    noise_levels = np.linspace(0.005, 0.05, 10)
    true_o2 = 5.0
    rng = np.random.default_rng(2)
    err_fit, err_log = [], []
    for noise in noise_levels:
        fit_errs, log_errs = [], []
        for _ in range(30):
            t, signal, tau_true = simulate_decay(model, true_o2, 25.0, noise=noise, rng=rng)
            try:
                tau_fit = estimate_tau_curve_fit(t, signal)
                o2_fit = o2_from_lifetime(model, tau_fit, 25.0)
                fit_errs.append(abs(o2_fit - true_o2))
            except Exception:
                pass
            try:
                tau_log = estimate_tau_log_gradient(t, signal)
                o2_log = o2_from_lifetime(model, tau_log, 25.0)
                log_errs.append(abs(o2_log - true_o2))
            except Exception:
                pass
        err_fit.append(np.mean(fit_errs) if fit_errs else np.nan)
        err_log.append(np.mean(log_errs) if log_errs else np.nan)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(noise_levels, err_fit, "o-", label="Curve fit", lw=1.6)
    ax.plot(noise_levels, err_log, "s-", label="Log-gradient", lw=1.6)
    ax.set_xlabel("Noise level (rel. amplitude)")
    ax.set_ylabel("Mean |O₂ error| (mg/L)")
    ax.set_title("Robustness of lifetime-estimation methods to noise")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS, "method_comparison.png"), dpi=120)
    plt.close(fig)


def main():
    os.makedirs(ASSETS, exist_ok=True)
    model = SensorModel()
    plot_decay_curves(model)
    plot_calibration(model)
    plot_method_comparison(model)

    # quick sanity check on recovery
    t, signal, tau_true = simulate_decay(model, 5.0, 25.0, noise=0.01,
                                         rng=np.random.default_rng(3))
    tau_fit = estimate_tau_curve_fit(t, signal)
    o2_est = o2_from_lifetime(model, tau_fit, 25.0)
    print(f"True τ = {tau_true*1000:.3f} ms, fitted τ = {tau_fit*1000:.3f} ms")
    print(f"Recovered O₂ = {o2_est:.2f} mg/L (true 5.00)")
    print("\nFigures written to assets/.")


if __name__ == "__main__":
    main()
