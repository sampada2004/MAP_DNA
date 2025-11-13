import pandas as pd
import matplotlib.pyplot as plt

# Load CSV (make sure results.csv is in the same folder)
df = pd.read_csv("results.csv")

print(df)

# -------- Plot 1: Serial vs Parallel Time vs Threads -------- #
plt.figure(figsize=(7,5))
plt.plot(df["Threads"], df["Serial Time"], marker='o', label="Serial Time")
plt.plot(df["Threads"], df["Parallel Time"], marker='o', label="Parallel Time")
plt.xlabel("Number of Threads")
plt.ylabel("Execution Time (seconds)")
plt.title("Serial vs Parallel Execution Time")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# -------- Plot 2: Speedup vs Threads -------- #
plt.figure(figsize=(7,5))
plt.plot(df["Threads"], df["Speedup"], marker='o')
plt.xlabel("Number of Threads")
plt.ylabel("Speedup")
plt.title("Speedup vs Number of Threads")
plt.grid(True)
plt.tight_layout()
plt.show()
