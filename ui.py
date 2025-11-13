import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import matplotlib.pyplot as plt
import os
import re
import threading
import numpy as np

def run_alignment(seq1_path, seq2_path):
    """Run the compiled C++ program with two input files and return results."""
    try:
        result = subprocess.run(
            ["./dna2"], capture_output=True, text=True, check=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Error: {e}\n{e.stderr}"

def browse_file(entry):
    path = filedialog.askopenfilename(
        title="Select DNA sequence file", filetypes=[("Text Files", ".txt"), ("All Files", ".*")]
    )
    if path:
        entry.delete(0, tk.END)
        entry.insert(0, path)

def analyze_results(output):
    serial_time = re.search(r"Serial Execution Time:\s+([0-9.]+)", output)
    parallel_time = re.search(r"Parallel Execution Time.*:\s+([0-9.]+)", output)
    speedup = re.search(r"Speedup:\s+([0-9.]+)", output)

    if serial_time and parallel_time and speedup:
        return float(serial_time.group(1)), float(parallel_time.group(1)), float(speedup.group(1))
    return None, None, None

def generate_bar_graph(serial_time, parallel_time):
    plt.figure(figsize=(5, 4))
    plt.bar(["Serial", "Parallel"], [serial_time, parallel_time],
            color=["skyblue", "lightgreen"])
    plt.ylabel("Execution Time (sec)")
    plt.title("DNA Alignment Performance (Bar Graph)")
    os.makedirs("results", exist_ok=True)
    plt.savefig("results/performance_bar.png")
    plt.close()

def generate_line_graph(serial_time, parallel_time):
    plt.figure(figsize=(5, 4))
    plt.plot(["Serial", "Parallel"], [serial_time, parallel_time],
             marker='o', linewidth=2)
    plt.ylabel("Execution Time (sec)")
    plt.title("DNA Alignment Performance (Line Graph)")
    plt.grid(True)
    os.makedirs("results", exist_ok=True)
    plt.savefig("results/performance_line.png")
    plt.close()

def generate_amdahl_graph(measured_speedup):
    """Generate Amdahl’s Law speedup curve."""
    # Estimate P (parallelizable portion)
    P = 1 - (1 / measured_speedup)

    N = np.arange(1, 33)  # Threads 1 to 32
    S = 1 / ((1 - P) + (P / N))

    plt.figure(figsize=(6, 4))
    plt.plot(N, S, marker='o')
    plt.xlabel("Number of Threads (N)")
    plt.ylabel("Speedup S(N)")
    plt.title("Amdahl's Law Speedup Curve")
    plt.grid(True)

    os.makedirs("results", exist_ok=True)
    plt.savefig("results/amdahl_speedup.png")
    plt.close()

def run_and_display():
    seq1_path = entry1.get()
    seq2_path = entry2.get()

    if not seq1_path or not seq2_path:
        messagebox.showerror("Error", "Please select both input files.")
        return

    text_output.delete(1.0, tk.END)
    text_output.insert(tk.END, "Running DNA Alignment...\n")

    def task():
        output = run_alignment(seq1_path, seq2_path)
        text_output.insert(tk.END, "\n" + output)

        serial_time, parallel_time, speedup = analyze_results(output)
        if serial_time and parallel_time:

            generate_bar_graph(serial_time, parallel_time)
            generate_line_graph(serial_time, parallel_time)
            generate_amdahl_graph(speedup)

            text_output.insert(
                tk.END,
                "\n📊 Bar graph saved: results/performance_bar.png"
                "\n📈 Line graph saved: results/performance_line.png"
                "\n📐 Amdahl's Law graph saved: results/amdahl_speedup.png\n"
            )

    threading.Thread(target=task).start()

# ---------------------- UI SETUP ----------------------
root = tk.Tk()
root.title("DNA Sequence Alignment (Serial vs Parallel)")
root.geometry("600x500")
root.config(bg="#121212")

tk.Label(root, text="DNA Sequence Alignment", font=("Segoe UI", 18, "bold"),
         fg="white", bg="#121212").pack(pady=15)

frame = tk.Frame(root, bg="#121212")
frame.pack(pady=10)

tk.Label(frame, text="Sequence File 1:", fg="white", bg="#121212").grid(row=0, column=0, padx=5, pady=5)
entry1 = tk.Entry(frame, width=40)
entry1.grid(row=0, column=1, padx=5)
tk.Button(frame, text="Browse", command=lambda: browse_file(entry1)).grid(row=0, column=2, padx=5)

tk.Label(frame, text="Sequence File 2:", fg="white", bg="#121212").grid(row=1, column=0, padx=5, pady=5)
entry2 = tk.Entry(frame, width=40)
entry2.grid(row=1, column=1, padx=5)
tk.Button(frame, text="Browse", command=lambda: browse_file(entry2)).grid(row=1, column=2, padx=5)

tk.Button(root, text="Run Alignment", font=("Segoe UI", 11, "bold"),
          bg="#2196F3", fg="white", command=run_and_display).pack(pady=15)

text_output = tk.Text(root, wrap="word", height=15, width=70,
                      bg="#1e1e1e", fg="lightgreen", insertbackground="white")
text_output.pack(padx=10, pady=10)

root.mainloop()
