import matplotlib
print(f"✅ matplotlib version: {matplotlib.__version__}")

import numpy
print(f"✅ numpy version: {numpy.__version__}")

# Try to create a simple plot
import matplotlib.pyplot as plt
plt.figure(figsize=(8, 4))
plt.plot([1, 2, 3, 4], [1, 4, 2, 3])
plt.title("Test Plot - Matplotlib is Working!")
plt.xlabel("X Axis")
plt.ylabel("Y Axis")
plt.grid(True)
plt.savefig("test_plot.png")  # Save instead of show
print("✅ Plot saved as test_plot.png")

# Test Stage 3 analytics
from decimal import Decimal
print(f"✅ Decimal works: {Decimal('1.00')}")
