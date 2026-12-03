
import numpy as np

fs = 100.0

data = np.loadtxt(
    "analysis/equiripple_ema_ppg_cpp.csv",
    delimiter=",",
    skiprows=1
)

n = data[:, 0].astype(int)
t = n / fs

y = data[:, 4].astype(np.float32).astype(np.float64)

# Use the final 20 seconds to minimize
# the influence of the EMA startup transient
steady = t >= 40.0

t_fit = t[steady]
y_fit = y[steady]

f_drift = 0.1
f_cardiac = 1.2

# Construct the regression design matrix
X = np.column_stack([
    np.ones_like(t_fit),

    np.cos(2 * np.pi * f_drift * t_fit),
    np.sin(2 * np.pi * f_drift * t_fit),

    np.cos(2 * np.pi * f_cardiac * t_fit),
    np.sin(2 * np.pi * f_cardiac * t_fit)
])

# Examine orthogonality of regression basis functions
gram = X.T @ X

print("\nGRAM MATRIX")
print(gram)

print(
    f"\nCondition number of X: "
    f"{np.linalg.cond(X):.9f}"
)

# Solve the least-squares problem
beta, _, _, _ = np.linalg.lstsq(
    X, y_fit, rcond=None
)

dc = beta[0]

drift_amplitude = np.hypot(beta[1], beta[2])
cardiac_amplitude = np.hypot(beta[3], beta[4])

drift_gain = drift_amplitude / 5000.0
cardiac_gain = cardiac_amplitude / 500.0

drift_ratio = (
    100 * drift_amplitude / cardiac_amplitude
)

cardiac_error = 100 * abs(cardiac_gain - 1.0)

print(f"Fitted samples: {len(t_fit)}")
print(f"Residual DC: {dc:.9f} counts")

print("\nBASELINE DRIFT")
print(f"Amplitude: {drift_amplitude:.9f}")
print(f"Gain: {drift_gain:.9f}")
print(f"Gain (dB): {20*np.log10(drift_gain):.6f}")

print("\nCARDIAC COMPONENT")
print(f"Amplitude: {cardiac_amplitude:.9f}")
print(f"Gain: {cardiac_gain:.9f}")
print(f"Amplitude error: {cardiac_error:.6f}%")

print("\nENGINEERING SPECIFICATIONS")

print(f"Residual drift ratio: {drift_ratio:.6f}%")
print("PASS" if drift_ratio <= 10.0 else "FAIL")

print(f"Cardiac amplitude error: {cardiac_error:.6f}%")
print("PASS" if cardiac_error <= 1.0 else "FAIL")

# Evaluate the quality of the sinusoidal fit
y_fitted = X @ beta
residual = y_fit - y_fitted

rmse = np.sqrt(np.mean(residual**2))

print(f"\nRegression residual RMSE: {rmse:.9e}")
