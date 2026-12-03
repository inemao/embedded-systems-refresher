
import numpy as np
import matplotlib.pyplot as plt

fs = 100.0
duration = 30.0
t = np.arange(0, duration, 1 / fs)

rng = np.random.default_rng(42)

# Simulated PPG components
dc = np.ones_like(t)
drift = 0.2 * np.sin(2 * np.pi * 0.05 * t)
cardiac = 0.05 * np.sin(2 * np.pi * 1.2 * t)
noise = 0.005 * rng.standard_normal(len(t))

raw_ppg = dc + drift + cardiac + noise


def ema_filter(signal, alpha):
    y = np.zeros_like(signal)
    y[0] = signal[0]

    for n in range(1, len(signal)):
        y[n] = alpha * signal[n] + (1 - alpha) * y[n - 1]

    return y


alphas = [0.01, 0.05, 0.10]

plt.figure(figsize=(12, 7))

plt.plot(t, cardiac, "k--", label="True cardiac signal")

for alpha in alphas:
    dc_estimate = ema_filter(raw_ppg, alpha)
    ac_estimate = raw_ppg - dc_estimate

    plt.plot(
        t,
        ac_estimate,
        label=f"EMA AC, alpha={alpha}",
        alpha=0.8
    )

plt.xlabel("Time (seconds)")
plt.ylabel("AC amplitude")
plt.title("EMA-Based PPG AC Extraction")
plt.xlim(10, 15)
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()
