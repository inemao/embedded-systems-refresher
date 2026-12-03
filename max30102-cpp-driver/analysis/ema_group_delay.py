
import numpy as np
import matplotlib.pyplot as plt

fs = 100.0

alphas = [0.001, 0.01, 0.05]

# Exclude DC, where the high-pass phase is undefined
f = np.linspace(0.001, 15.0, 30000)

omega = 2 * np.pi * f / fs
z_inv = np.exp(-1j * omega)

harmonics = np.arange(1, 6) * 1.2

fig, axes = plt.subplots(3, 1, figsize=(10, 10))

for alpha in alphas:

    H = (
        (1 - alpha) * (1 - z_inv)
        / (1 - (1 - alpha) * z_inv)
    )

    magnitude = np.abs(H)

    phase = np.unwrap(np.angle(H))

    group_delay = -np.gradient(phase, omega)

    group_delay_ms = 1000 * group_delay / fs

    axes[0].plot(
        f, magnitude,
        label=f"alpha={alpha}"
    )

    axes[1].plot(
        f, np.degrees(phase),
        label=f"alpha={alpha}"
    )

    axes[2].plot(
        f, group_delay_ms,
        label=f"alpha={alpha}"
    )

    print(f"\nAlpha: {alpha}")
    print("Frequency, Gain, Phase (deg), Delay (ms)")

    for frequency in harmonics:

        gain = np.interp(
            frequency, f, magnitude
        )

        phase_deg = np.interp(
            frequency, f, np.degrees(phase)
        )

        delay = np.interp(
            frequency, f, group_delay_ms
        )

        print(
            f"{frequency:.1f}, "
            f"{gain:.6f}, "
            f"{phase_deg:.4f}, "
            f"{delay:.4f}"
        )

axes[0].set_title("EMA High-Pass Response")
axes[0].set_ylabel("Magnitude")

axes[1].set_ylabel("Phase (degrees)")

axes[2].set_ylabel("Group delay (ms)")
axes[2].set_xlabel("Frequency (Hz)")

for ax in axes:
    ax.set_xlim(0.3, 10)
    ax.legend()
    ax.grid(True)

plt.tight_layout()
plt.show()