
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import freqz

fs = 100.0
alpha = 0.001

N = 201
M = (N - 1) // 2

f_low = 0.3
f_high = 10.0

n = np.arange(-M, M + 1)

# Hamming-window FIR
h_ideal = (
    (2 * f_high / fs)
    * np.sinc(2 * f_high * n / fs)
    - (2 * f_low / fs)
    * np.sinc(2 * f_low * n / fs)
)

h = h_ideal * np.hamming(N)

# FIR frequency response
f, H_fir = freqz(h, worN=32768, fs=fs)

omega = 2 * np.pi * f / fs
z_inv = np.exp(-1j * omega)

# EMA baseline subtraction
H_ema = (
    (1 - alpha) * (1 - z_inv)
    / (1 - (1 - alpha) * z_inv)
)

# Combined frequency response
H_total = H_ema * H_fir

responses = {
    "EMA high-pass": H_ema,
    "Hamming FIR": H_fir,
    "Combined pipeline": H_total
}

test_frequencies = [
    0.0, 0.01, 0.05, 0.1, 0.2,
    0.3, 0.5, 1.2, 2.4, 3.6,
    4.8, 6.0, 10.0, 12.0, 15.0
]

print("Frequency, EMA (dB), FIR (dB), Combined (dB)")

# Evaluate exactly at test frequencies
_, H_fir_test = freqz(
    h, worN=test_frequencies, fs=fs
)

omega_test = (
    2 * np.pi * np.array(test_frequencies) / fs
)

z_test = np.exp(-1j * omega_test)

H_ema_test = (
    (1 - alpha) * (1 - z_test)
    / (1 - (1 - alpha) * z_test)
)

H_total_test = H_ema_test * H_fir_test

def to_db(response):
    return 20 * np.log10(
        np.maximum(np.abs(response), 1e-12)
    )

for i, frequency in enumerate(test_frequencies):

    print(
        f"{frequency:.2f}, "
        f"{to_db(H_ema_test[i]):.3f}, "
        f"{to_db(H_fir_test[i]):.3f}, "
        f"{to_db(H_total_test[i]):.3f}"
    )

fig, axes = plt.subplots(2, 1, figsize=(10, 8))

for name, H in responses.items():

    axes[0].plot(f, to_db(H), label=name)
    axes[1].plot(f, to_db(H), label=name)

axes[0].set_title("EMA-FIR Combined Response")
axes[0].set_xlim(0, 15)
axes[0].set_ylim(-100, 5)

axes[1].set_title("Low-Frequency Response")
axes[1].set_xlim(0, 1)
axes[1].set_ylim(-60, 5)

for ax in axes:
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Magnitude (dB)")
    ax.legend()
    ax.grid(True)

plt.tight_layout()
plt.show()
