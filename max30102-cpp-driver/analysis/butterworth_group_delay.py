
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
).astype(np.float32).astype(np.float64)

# Calculate complex frequency response
f, H = sosfreqz(sos, worN=16384, fs=fs)

# Convert frequency to radians per sample
omega = 2 * np.pi * f / fs

# Unwrap phase
phase = np.unwrap(np.angle(H))

# Calculate group delay in samples
group_delay = -np.gradient(phase, omega)

# Convert to milliseconds
group_delay_ms = 1000 * group_delay / fs

# Evaluate cardiac fundamental and harmonics
frequencies = [1.2, 2.4, 3.6, 4.8, 6.0]

print("Frequency (Hz), Group delay (ms)")

for frequency in frequencies:
    delay = np.interp(
        frequency, f, group_delay_ms
    )

    print(f"{frequency:.1f}, {delay:.3f}")

# Plot phase and group delay
fig, axes = plt.subplots(2, 1, figsize=(10, 8))

axes[0].plot(f, phase)
axes[0].set_title("Unwrapped Phase Response")
axes[0].set_ylabel("Phase (radians)")
axes[0].set_xlim(0.3, 12)

axes[1].plot(f, group_delay_ms)
axes[1].set_title("Butterworth Group Delay")
axes[1].set_xlabel("Frequency (Hz)")
axes[1].set_ylabel("Group delay (ms)")
axes[1].set_xlim(0.3, 12)

for ax in axes:
    ax.grid(True)

plt.tight_layout()
plt.show()
