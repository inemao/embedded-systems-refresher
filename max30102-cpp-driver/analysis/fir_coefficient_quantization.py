
import numpy as np
from scipy.signal import remez, freqz

fs = 100.0
N = 401

bands = [
    0.0, 0.1,
    0.7, 10.0,
    12.0, 50.0
]

# Original double-precision coefficients
h = remez(
    N,
    bands,
    [0, 1, 0],
    weight=[1, 1, 1],
    fs=fs
)

# Quantize coefficients to float32
h_float32 = h.astype(np.float32)

# Convert back to float64 to isolate
# coefficient quantization from arithmetic error
h_quantized = h_float32.astype(np.float64)

epsilon = h_quantized - h

# Theoretical upper bound
error_bound = np.sum(np.abs(epsilon))

# Evaluate both frequency responses
f, H = freqz(h, worN=65536, fs=fs)

_, H_quantized = freqz(
    h_quantized,
    worN=f,
    fs=fs
)

response_error = np.abs(H_quantized - H)

print(f"Number of coefficients: {N}")

print(
    f"Maximum coefficient error: "
    f"{np.max(np.abs(epsilon)):.12e}"
)

print(
    f"Theoretical error bound: "
    f"{error_bound:.12e}"
)

print(
    f"Maximum measured response error: "
    f"{np.max(response_error):.12e}"
)

print(
    f"Quantized symmetry error: "
    f"{np.max(np.abs(h_quantized - h_quantized[::-1])):.12e}"
)

print(
    f"Original DC gain: "
    f"{np.sum(h):.12e}"
)

print(
    f"Quantized DC gain: "
    f"{np.sum(h_quantized):.12e}"
)
