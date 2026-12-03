
import numpy as np

fs = 100.0
f0 = 1.2

data = np.loadtxt(
    "analysis/equiripple_ema_morphology_cpp.csv",
    delimiter=",",
    skiprows=1
)

assert data.shape == (6000, 5)
assert np.all(np.isfinite(data))

n = data[:, 0].astype(int)
t = n / fs

y = data[:, 4].astype(np.float32).astype(np.float64)

# Use the final 20 seconds
steady = t >= 40.0

t_fit = t[steady]
y_fit = y[steady]

frequencies = np.array([
    0.1,
    1.2,
    2.4,
    3.6,
    4.8,
    6.0
])

input_amplitudes = np.array([
    5000.0,
    500.0,
    250.0,
    125.0,
    62.5,
    31.25
])

# Construct the 13-column design matrix
columns = [np.ones_like(t_fit)]

for f in frequencies:
    columns.append(np.cos(2 * np.pi * f * t_fit))
    columns.append(np.sin(2 * np.pi * f * t_fit))

X = np.column_stack(columns)

beta, _, _, _ = np.linalg.lstsq(
    X, y_fit, rcond=None
)

dc = beta[0]

cos_coefficients = beta[1::2]
sin_coefficients = beta[2::2]

output_amplitudes = np.hypot(
    cos_coefficients,
    sin_coefficients
)

phases = np.arctan2(
    cos_coefficients,
    sin_coefficients
)

gains = output_amplitudes / input_amplitudes

amplitude_errors = 100 * np.abs(gains - 1.0)

print(f"Design matrix shape: {X.shape}")
print(f"Condition number: {np.linalg.cond(X):.9f}")
print(f"Residual DC: {dc:.9f}")

print("\nMEASURED FREQUENCY RESPONSE")

print(
    "Frequency,Input amplitude,Output amplitude,"
    "Gain,Phase (deg),Amplitude error (%)"
)

for i, f in enumerate(frequencies):
    print(
        f"{f:.1f},"
        f"{input_amplitudes[i]:.6f},"
        f"{output_amplitudes[i]:.6f},"
        f"{gains[i]:.9f},"
        f"{np.degrees(phases[i]):.6f},"
        f"{amplitude_errors[i]:.6f}"
    )

# Exclude baseline drift from cardiac metrics
cardiac_errors = amplitude_errors[1:]

max_cardiac_error = np.max(cardiac_errors)

drift_ratio = (
    100 * output_amplitudes[0]
    / output_amplitudes[1]
)

print("\nENGINEERING SPECIFICATIONS")

print(
    f"Maximum cardiac amplitude error: "
    f"{max_cardiac_error:.6f}%"
)

print("PASS" if max_cardiac_error <= 1.0 else "FAIL")

print(f"Residual drift ratio: {drift_ratio:.6f}%")
print("PASS" if drift_ratio <= 10.0 else "FAIL")

# Regression residual
residual = y_fit - X @ beta

rmse = np.sqrt(np.mean(residual**2))

print(f"\nRegression residual RMSE: {rmse:.9e}")


# Compensate for known FIR linear phase

N = 381
M = (N - 1) // 2

alpha = float(np.float32(0.001))

cardiac_frequencies = frequencies[1:]
cardiac_phases = phases[1:]

omega = (
    2 * np.pi * cardiac_frequencies / fs
)

# Known FIR phase contribution
fir_phase = -omega * M

# Remove FIR phase contribution
compensated_phase = cardiac_phases - fir_phase

# Wrap residual phase into [-pi, pi]
residual_phase = np.angle(
    np.exp(1j * compensated_phase)
)

# Theoretical complementary EMA response
z_inv = np.exp(-1j * omega)

H_ema = (
    (1 - alpha) * (1 - z_inv)
    / (1 - (1 - alpha) * z_inv)
)

theoretical_phase = np.angle(H_ema)

# Circular phase estimation error
phase_error = np.angle(
    np.exp(
        1j * (residual_phase - theoretical_phase)
    )
)

print("\nRESIDUAL PHASE ANALYSIS")

print(
    "Frequency,Measured residual (deg),"
    "Theoretical residual (deg),"
    "Phase error (deg)"
)

for i, f in enumerate(cardiac_frequencies):
    print(
        f"{f:.1f},"
        f"{np.degrees(residual_phase[i]):.9f},"
        f"{np.degrees(theoretical_phase[i]):.9f},"
        f"{np.degrees(phase_error[i]):.9f}"
    )

max_phase_error = np.max(
    np.abs(np.degrees(phase_error))
)

print(
    f"\nMaximum phase estimation error: "
    f"{max_phase_error:.9f} degrees"
)


import matplotlib.pyplot as plt

# Reconstruct three cardiac cycles
t_morph = np.arange(250) / fs

x_original = np.zeros_like(t_morph)
y_magnitude = np.zeros_like(t_morph)
y_phase = np.zeros_like(t_morph)
y_full = np.zeros_like(t_morph)

for i, f in enumerate(cardiac_frequencies):

    A = input_amplitudes[i + 1]
    G = gains[i + 1]
    phi = residual_phase[i]

    theta = 2 * np.pi * f * t_morph

    x_original += A * np.sin(theta)

    y_magnitude += A * G * np.sin(theta)

    y_phase += A * np.sin(theta + phi)

    y_full += A * G * np.sin(theta + phi)


def nrmse(reference, estimate):
    return 100 * np.sqrt(
        np.sum((estimate - reference)**2)
        / np.sum(reference**2)
    )


print("\nMORPHOLOGY DISTORTION")

print(
    f"Magnitude-only NRMSE: "
    f"{nrmse(x_original, y_magnitude):.9f}%"
)

print(
    f"Phase-only NRMSE: "
    f"{nrmse(x_original, y_phase):.9f}%"
)

print(
    f"Combined NRMSE: "
    f"{nrmse(x_original, y_full):.9f}%"
)

print(
    f"Maximum absolute waveform error: "
    f"{np.max(np.abs(y_full - x_original)):.9f}"
    " counts"
)

plt.figure(figsize=(10, 5))

plt.plot(
    t_morph, x_original,
    label="Original cardiac waveform"
)

plt.plot(
    t_morph, y_full,
    "--",
    label="Reconstructed filtered waveform"
)

plt.xlabel("Time (s)")
plt.ylabel("Amplitude (counts)")
plt.title("Cardiac morphology preservation")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.figure(figsize=(10, 5))

plt.plot(
    t_morph,
    y_magnitude - x_original,
    label="Magnitude distortion"
)

plt.plot(
    t_morph,
    y_phase - x_original,
    label="Phase distortion"
)

plt.plot(
    t_morph,
    y_full - x_original,
    label="Combined distortion"
)

plt.xlabel("Time (s)")
plt.ylabel("Error (counts)")
plt.title("Sources of morphology distortion")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.show()
