
import numpy as np
import matplotlib.pyplot as plt

fs = 100.0
alphas = [0.01, 0.05, 0.10]

# Frequency range from 0 to Nyquist
f = np.linspace(0, fs / 2, 2000)
omega = 2 * np.pi * f / fs

plt.figure(figsize=(10, 6))

for alpha in alphas:
    H = alpha / (1 - (1 - alpha) * np.exp(-1j * omega))
    H_ac = 1 - H
    magnitude_db = 20 * np.log10(
        np.maximum(np.abs(H_ac), 1e-12)
    )

    plt.plot(f, magnitude_db, label=f"alpha={alpha}")

plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude (dB)")
plt.title("EMA-Based AC Extraction: High-Pass Frequency Response")
plt.xlim(0, 5)
plt.ylim(-60, 5)
plt.grid(True)
plt.legend()
plt.tight_layout()


# Evaluate cardiac frequency preservation
heart_rates = [60, 90, 120]

print("\nAC extraction gain at cardiac frequencies")
print("Alpha    BPM    Gain     Gain (dB)")

for alpha in alphas:
    for bpm in heart_rates:
        frequency = bpm / 60.0
        omega_hr = 2 * np.pi * frequency / fs

        H_lp = alpha / (
            1 - (1 - alpha) * np.exp(-1j * omega_hr)
        )

        H_hp = 1 - H_lp
        gain = np.abs(H_hp)
        gain_db = 20 * np.log10(gain)

        print(
            f"{alpha:.2f}     "
            f"{bpm:3d}    "
            f"{gain:.3f}    "
            f"{gain_db:.2f}"
        )


plt.show()
