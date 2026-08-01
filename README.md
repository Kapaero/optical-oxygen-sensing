# Optical Dissolved-Oxygen Sensing (Phosphorescence Lifetime)

Signal-processing model of a **luminescent dissolved-oxygen (LDO) sensor**. The
sensor measures oxygen concentration optically: a luminophore is excited and its
emission decay lifetime `τ` is measured. Oxygen quenches the luminescence, so `τ`
shortens as oxygen rises (Stern–Volmer relation), with a secondary temperature
dependence.

This repository models the decay signal and compares two ways to recover the
lifetime — and therefore the oxygen concentration — from a noisy measurement.

---

## Overview

- **Decay model** — single-exponential phosphorescence decay whose lifetime
  follows a Stern–Volmer dependence on O₂ plus a temperature term.
- **Lifetime estimation** — two methods: nonlinear curve fitting, and a
  log-gradient (slope of `ln I`) estimator.
- **Calibration** — Stern–Volmer curve mapping lifetime to oxygen.
- **Robustness study** — how each estimator's oxygen error grows with noise.

---

## Results

Phosphorescence decay at three oxygen concentrations — higher O₂ quenches the
luminescence and shortens the lifetime:

![Decay curves](assets/decay_curves.png)

Stern–Volmer calibration relating lifetime to dissolved oxygen:

![Calibration](assets/calibration.png)

Robustness of the two lifetime-estimation methods as measurement noise
increases — nonlinear curve fitting degrades more gracefully than the
log-gradient method:

![Method comparison](assets/method_comparison.png)

The included sanity check recovers ~4.96 mg/L from a noisy signal generated at a
true 5.00 mg/L.

---

## Repository structure

```
optical-oxygen-sensing/
├── oxygen_sensing/
│   └── sensor.py     # decay model, Stern-Volmer, tau estimators, O2 inversion
├── main.py           # demo: decay curves, calibration, robustness; writes assets/
├── assets/           # generated figures
├── requirements.txt
└── LICENSE
```

---

## Getting started

```bash
pip install -r requirements.txt
python main.py
```

Programmatic use:

```python
import numpy as np
from oxygen_sensing.sensor import (
    SensorModel, simulate_decay, estimate_tau_curve_fit, o2_from_lifetime,
)

model = SensorModel()
t, signal, tau_true = simulate_decay(model, o2_mg_l=5.0, temperature_c=25.0,
                                     noise=0.01, rng=np.random.default_rng(0))
tau_est = estimate_tau_curve_fit(t, signal)
print(o2_from_lifetime(model, tau_est, temperature_c=25.0))  # ~5 mg/L
```

---

## Notes

The model is dependency-light (NumPy + SciPy + Matplotlib) and fully
reproducible via seeded RNG. Sensor constants (`tau0_s`, `ksv`, `temp_coeff`)
are grouped in `SensorModel` so the calibration can be adapted to a specific
luminophore.

---

## License

Released under the MIT License — see [LICENSE](LICENSE).
