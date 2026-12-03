
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, sosfreqz

fs = 100.0

sos = butter(
    N=4,
    Wn=(0.3, 10.0),
    btype="bandpass",
    fs=fs,
    output="sos"
)

f, H_bw = sosfreqz(sos, worN=8192, fs=fs)

omega = 2 * np.pi * f / fs
z_inv = np.exp(-1j * omega)

plt.figure(figsize=(10, 6))

plt.plot(
    f,
    20 * np.log10(np.maximum(np.abs(H_bw), 1e-12)),
    label="Butterworth only",
    linewidth=2
)

for alpha in [0.001, 0.01, 0.05]:

    H_ema_hp = (
        (1 - alpha) * (1 - z_inv)
        / (1 - (1 - alpha) * z_inv)
    )

    H_total = H_ema_hp * H_bw

    magnitude_db = 20 * np.log10(
        np.maximum(np.abs(H_total), 1e-12)
    )

    plt.plot(
        f,
        magnitude_db,
        label=f"EMA + Butterworth, alpha={alpha}"
    )

plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude (dB)")
plt.title("Effect of EMA Baseline Subtraction")
plt.xlim(0, 5)
plt.ylim(-40, 2)
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()
