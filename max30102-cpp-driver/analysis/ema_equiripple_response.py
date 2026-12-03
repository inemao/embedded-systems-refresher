
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import remez, freqz

fs = 100.0
N = 381
alpha = float(np.float32(0.001))

bands = [
    0.0, 0.1,
    0.7, 10.0,
    10.75, 50.0
]

# Generate and quantize FIR coefficients
h = remez(
    N,
    bands,
    [0, 1, 0],
    weight=[1, 1, 1],
    fs=fs
).astype(np.float32).astype(np.float64)

# Frequency response
f = np.linspace(0, fs / 2, 65537)

_, H_fir = freqz(h, worN=f, fs=fs)

omega = 2 * np.pi * f / fs
z_inv = np.exp(-1j * omega)

H_ema = (
    (1 - alpha) * (1 - z_inv)
    / (1 - (1 - alpha) * z_inv)
)

H_total = H_ema * H_fir

# Group delay in the passband
mask = (f >= 0.7) & (f <= 10.0)

f_pass = f[mask]
omega_pass = omega[mask]

phase = np.unwrap(np.angle(H_total[mask]))

group_delay = -np.gradient(
    phase, omega_pass
)

group_delay_ms = 1000 * group_delay / fs

# Evaluate cardiac harmonics
harmonics = np.arange(1, 6) * 1.2

gains = np.interp(
    harmonics, f, np.abs(H_total)
)

delays = np.interp(
    harmonics, f_pass, group_delay_ms
)

print("Frequency, Gain, Gain error (%), Delay (ms)")

for frequency, gain, delay in zip(
    harmonics, gains, delays
):
    print(
        f"{frequency:.1f}, "
        f"{gain:.8f}, "
        f"{100 * abs(gain - 1):.6f}, "
        f"{delay:.6f}"
    )

print(
    f"\nMaximum harmonic gain error: "
    f"{100 * np.max(np.abs(gains - 1)):.6f}%"
)

print(
    f"Group delay dispersion: "
    f"{np.ptp(delays):.6f} ms"
)

print(f"DC gain: {abs(H_total[0]):.12e}")

# Baseline wander experiment
baseline_gain = np.interp(
    0.1, f, np.abs(H_total)
)

baseline_output = 5000 * baseline_gain
cardiac_output = 500 * gains[0]

print(
    f"Residual baseline amplitude: "
    f"{baseline_output:.6f} counts"
)

print(
    f"Cardiac amplitude: "
    f"{cardiac_output:.6f} counts"
)

print(
    f"Baseline-to-cardiac ratio: "
    f"{100 * baseline_output / cardiac_output:.6f}%"
)

# Evaluate transition band overshoot
for low, high in [
    (0.1, 0.7),
    (10.0, 10.75)
]:

    mask_transition = (
        (f >= low) & (f <= high)
    )

    f_transition = f[mask_transition]

    gain_transition = np.abs(
        H_total[mask_transition]
    )

    idx = np.argmax(gain_transition)

    peak_gain = gain_transition[idx]
    peak_frequency = f_transition[idx]

    print(f"\nTransition band: {low}-{high} Hz")

    print(
        f"Peak frequency: "
        f"{peak_frequency:.6f} Hz"
    )

    print(
        f"Peak gain: {peak_gain:.8f}"
    )

    print(
        f"Peak gain (dB): "
        f"{20 * np.log10(peak_gain):.6f}"
    )

    print(
        f"Peak power gain: "
        f"{peak_gain**2:.6f}"
    )

# Global maximum gain
gain_total = np.abs(H_total)

idx = np.argmax(gain_total)

print(
    f"\nGlobal maximum gain: "
    f"{gain_total[idx]:.9f}"
)

print(
    f"Global peak frequency: "
    f"{f[idx]:.6f} Hz"
)

# Evaluate both stopbands
for low, high in [
    (0.0, 0.1),
    (10.75, 50.0)
]:

    # Include exact band boundaries
    f_stop = np.concatenate([
        f[(f >= low) & (f <= high)],
        [low, high]
    ])

    _, H_fir_stop = freqz(
        h, worN=f_stop, fs=fs
    )

    z_stop = np.exp(
        -1j * 2 * np.pi * f_stop / fs
    )

    H_ema_stop = (
        (1 - alpha) * (1 - z_stop)
        / (1 - (1 - alpha) * z_stop)
    )

    peak = np.max(
        np.abs(H_fir_stop * H_ema_stop)
    )

    print(
        f"Stopband {low}-{high} Hz: "
        f"{20*np.log10(peak):.6f} dB"
    )

# Plot combined magnitude response
plt.figure(figsize=(10, 5))

for H, label in [
    (H_ema, "EMA"),
    (H_fir, "FIR"),
    (H_total, "Combined")
]:
    plt.plot(
        f,
        20 * np.log10(
            np.maximum(np.abs(H), 1e-12)
        ),
        label=label
    )

plt.xlim(0, 15)
plt.ylim(-100, 5)
plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude (dB)")
plt.title("Combined EMA–Equiripple Response")
plt.legend()
plt.grid(True)
plt.tight_layout()

# Plot passband group delay
plt.figure(figsize=(10, 5))

plt.plot(f_pass, group_delay_ms)

plt.axhline(
    1900,
    linestyle="--",
    label="FIR group delay"
)

plt.xlabel("Frequency (Hz)")
plt.ylabel("Group delay (ms)")
plt.title("Combined EMA–FIR Group Delay")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.show()
