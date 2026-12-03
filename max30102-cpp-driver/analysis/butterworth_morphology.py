
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, sosfreqz

fs = 100.0
f0 = 1.2

t = np.arange(0, 5, 1 / fs)

sos = butter(
    N=4,
    Wn=(0.3, 10.0),
    btype="bandpass",
    fs=fs,
    output="sos"
).astype(np.float32).astype(np.float64)

harmonics = np.arange(1, 6)

frequencies = f0 * harmonics

amplitudes = np.array([
    1.0,
    0.5,
    0.25,
    0.125,
    0.0625
])

# Initial harmonic phases
phases = np.zeros(5)

# Evaluate filter at each harmonic
_, H = sosfreqz(
    sos,
    worN=frequencies,
    fs=fs
)

original = np.zeros_like(t)
magnitude_only = np.zeros_like(t)
full_response = np.zeros_like(t)

for i in range(len(harmonics)):
    theta = (
        2 * np.pi * frequencies[i] * t
        + phases[i]
    )

    original += amplitudes[i] * np.sin(theta)

    magnitude_only += (
        amplitudes[i]
        * np.abs(H[i])
        * np.sin(theta)
    )

    full_response += (
        amplitudes[i]
        * np.abs(H[i])
        * np.sin(theta + np.angle(H[i]))
    )

# Phase shift of the fundamental
phi1 = np.angle(H[0])

# Common temporal shift to align the fundamental
time_shift = -phi1 / (2 * np.pi * f0)

aligned_response = np.zeros_like(t)

print(f"\nTime shift: {1000 * time_shift:.3f} ms")
print("Frequency, Residual phase (degrees)")

for i in range(len(harmonics)):
    theta = (
        2 * np.pi * frequencies[i] * t
        + phases[i]
    )

    residual_phase = (
        np.angle(H[i])
        + 2 * np.pi * frequencies[i] * time_shift
    )

    aligned_response += (
        amplitudes[i]
        * np.abs(H[i])
        * np.sin(theta + residual_phase)
    )

    print(
        f"{frequencies[i]:.1f}, "
        f"{np.degrees(residual_phase):.3f}"
    )

print("Frequency, Gain, Phase (degrees)")

for i in range(len(harmonics)):
    print(
        f"{frequencies[i]:.1f}, "
        f"{np.abs(H[i]):.6f}, "
        f"{np.angle(H[i], deg=True):.3f}"
    )

def nrmse(reference, estimate):
    return (
        np.sqrt(np.mean((reference - estimate)**2))
        / np.sqrt(np.mean(reference**2))
    ) * 100

print("\nNormalized RMSE:")

print(f"Magnitude only: "
      f"{nrmse(original, magnitude_only):.4f}%")

print(f"Full response: "
      f"{nrmse(original, full_response):.4f}%")

print(f"Fundamental aligned: "
      f"{nrmse(original, aligned_response):.4f}%")

plt.figure(figsize=(10, 5))

plt.plot(t, original, label="Original")
plt.plot(t, magnitude_only, "--",
         label="Magnitude only")
plt.plot(t, full_response,
         label="Magnitude and phase")
plt.plot(t, aligned_response, ":",
         label="Fundamental aligned")

plt.xlim(0, 2.5)
plt.xlabel("Time (s)")
plt.ylabel("Amplitude")
plt.title("Butterworth Harmonic Morphology Distortion")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
