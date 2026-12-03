
import numpy as np
from scipy.signal import remez

fs = 100.0
N = 381
M = (N - 1) // 2

bands = [
    0.0, 0.1,
    0.7, 10.0,
    10.75, 50.0
]

h = remez(
    N,
    bands,
    [0, 1, 0],
    weight=[1, 1, 1],
    fs=fs
).astype(np.float32)

# Verify symmetry before discarding coefficients
assert np.array_equal(h, h[::-1])
assert np.all(np.isfinite(h))

# Retain independent coefficients
coefficients = h[:M + 1]

print("#pragma once")
print()
print("#include <array>")
print("#include <cstddef>")
print()
print("namespace ppg {")
print()
print(f"inline constexpr std::size_t fir_taps = {N};")
print()
print(
    f"inline constexpr std::array<float, {M + 1}> "
    "fir_coefficients = {{"
)

for coefficient in coefficients:
    print(f"    {coefficient:.9e}f,")

print("}};")
print()
print("} // namespace ppg")
