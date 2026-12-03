import numpy as np

h = np.float32(0.1)

x1 = np.float32(100000.0)
x2 = np.float32(-99999.0)

# Conventional calculation
y1 = h * x1 + h * x2

# Symmetric calculation
y2 = h * (x1 + x2)

# Double-precision reference using the same
# quantized coefficient and input values
reference = float(h) * (float(x1) + float(x2))

print(f"Reference:    {reference:.12f}")
print(f"Conventional: {y1:.12f}")
print(f"Symmetric:    {y2:.12f}")

print(f"Conventional error: "
      f"{abs(float(y1) - reference):.12e}")

print(f"Symmetric error: "
      f"{abs(float(y2) - reference):.12e}")