
import numpy as np
import matplotlib.pyplot as plt

# Sampling configuration
fs = 100.0
duration = 5.0
t = np.arange(0, duration, 1 / fs)

# Unit step occurs at t = 1 second
x = np.where(t >= 1.0, 1.0, 0.0)

# EMA coefficients to compare
alphas = [0.01, 0.05, 0.10]


def ema_filter(signal, alpha):
    y = np.zeros_like(signal)

    for n in range(1, len(signal)):
        y[n] = alpha * signal[n] + (1 - alpha) * y[n - 1]

    return y


plt.figure(figsize=(10, 6))
plt.plot(t, x, "k--", label="Input step")

for alpha in alphas:
    y = ema_filter(x, alpha)
    pole = 1 - alpha

    # Find the first sample after the step reaching 98%
    step_index = np.searchsorted(t, 1.0)

    post_step = y[step_index:]
    settled_index = np.where(post_step >= 0.98)[0][0]

    settling_time = settled_index / fs

    print(
        f"alpha={alpha:.2f}, "
        f"pole={pole:.2f}, "
        f"2% settling time={settling_time:.3f} s"
    )

    plt.plot(t, y, label=f"alpha={alpha}, pole={pole:.2f}")

plt.xlabel("Time (seconds)")
plt.ylabel("Amplitude")
plt.title("EMA Step Response at 100 Hz")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
