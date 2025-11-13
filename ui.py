import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import matplotlib.pyplot as plt
import numpy as np
import os
import re
import threading
import time

# ---------------------- DNA Alignment Matrix Visualizer ----------------------
class MatrixVisualizer(tk.Toplevel):
    def __init__(self, parent, mode="serial"):
        super().__init__(parent)
        self.title(f"Matrix Filling Visualization ({mode.capitalize()} Mode)")
        self.config(bg="#121212")
        self.geometry("700x700")
        self.canvas = tk.Canvas(self, width=600, height=600, bg="#1e1e1e", highlightthickness=0)
        self.canvas.pack(pady=20)
        self.mode = mode
        self.cell_size = 20
        self.matrix_size = 20  # Small for animation
        self.rects = []
        self.create_grid()
        threading.Thread(target=self.animate_fill, daemon=True).start()

    def create_grid(self):
        for i in range(self.matrix_size):
            row = []
            for j in range(self.matrix_size):
                x1, y1 = j * self.cell_size, i * self.cell_size
                x2, y2 = x1 + self.cell_size, y1 + self.cell_size
                rect = self.canvas.create_rectangle(x1, y1, x2, y2, outline="#444", fill="#222")
                row.append(rect)
            self.rects.append(row)

    def animate_fill(self):
        delay = 0.02
        if self.mode == "serial":
            for i in range(self.matrix_size):
                for j in range(self.matrix_size):
                    self.canvas.itemconfig(self.rects[i][j], fill="#4CAF50")
                    self.canvas.update()
                    time.sleep(delay)
        else:
            for wave in range(2, self.matrix_size * 2):
                for i in range(self.matrix_size):
                    j = wave - i - 1
                    if 0 <= j < self.matrix_size:
                        self.canvas.itemconfig(self.rects[i][j], fill="#2196F3")
                self.canvas.update()
                time.sleep(delay * 2)
        self.canvas.update()


# ---------------------- Backend Execution Functions ----------------------
def run_alignment(seq1_path, seq2_path):
    """Run compiled C++ program with two input files."""
    try:
        # Pass file paths as command-line arguments
        result = subprocess.run(["./dna2", seq1_path, seq2_path], capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Error running dna2: {e}\n{e.stderr}"


def analyze_results(output):
    serial_time = re.search(r"Serial Execution Time:\s+([0-9.]+)", output)
    parallel_time = re.search(r"Parallel Execution Time.*:\s+([0-9.]+)", output)
    speedup = re.search(r"Speedup:\s+([0-9.]+)", output)

    if serial_time and parallel_time and speedup:
        return float(serial_time.group(1)), float(parallel_time.group(1)), float(speedup.group(1))
    return None, None, None


# ---------------------- Graph Generation ----------------------
def generate_bar_graph(serial_time, parallel_time):
    plt.figure(figsize=(5, 4))
    plt.bar(["Serial", "Parallel"], [serial_time, parallel_time], color=["#4CAF50", "#2196F3"])
    plt.ylabel("Execution Time (sec)")
    plt.title("DNA Alignment Performance (Bar Graph)")
    os.makedirs("results", exist_ok=True)
    plt.savefig("results/performance_bar.png")
    plt.close()

def generate_line_graph(serial_time, parallel_time):
    plt.figure(figsize=(5, 4))
    plt.plot(["Serial", "Parallel"], [serial_time, parallel_time], marker='o', linewidth=2, color="#FF9800")
    plt.ylabel("Execution Time (sec)")
    plt.title("DNA Alignment Performance (Line Graph)")
    plt.grid(True)
    os.makedirs("results", exist_ok=True)
    plt.savefig("results/performance_line.png")
    plt.close()

def generate_amdahl_graph(measured_speedup):
    P = 1 - (1 / measured_speedup)
    N = np.arange(1, 33)
    S = 1 / ((1 - P) + (P / N))
    plt.figure(figsize=(6, 4))
    plt.plot(N, S, marker='o', color="#9C27B0")
    plt.xlabel("Number of Threads (N)")
    plt.ylabel("Speedup S(N)")
    plt.title("Amdahl's Law Speedup Curve")
    plt.grid(True)
    os.makedirs("results", exist_ok=True)
    plt.savefig("results/amdahl_speedup.png")
    plt.close()


# ---------------------- Tkinter UI Logic ----------------------
def browse_file(entry):
    path = filedialog.askopenfilename(title="Select DNA sequence file",
                                      filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
    if path:
        entry.delete(0, tk.END)
        entry.insert(0, path)


def run_and_display():
    seq1_path = entry1.get()
    seq2_path = entry2.get()

    if not seq1_path or not seq2_path:
        messagebox.showerror("Error", "Please select both DNA sequence files.")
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
        else:
            text_output.insert(tk.END, "\n⚠️ Could not parse alignment results.\n")

    threading.Thread(target=task, daemon=True).start()


# ---------------------- UI Setup ----------------------
root = tk.Tk()
root.title("DNA Sequence Alignment (Serial vs Parallel)")
root.geometry("700x650")
root.config(bg="#121212")

tk.Label(root, text="DNA Sequence Alignment Visualizer", font=("Segoe UI", 18, "bold"),
         fg="white", bg="#121212").pack(pady=15)

# File input section
file_frame = tk.Frame(root, bg="#121212")
file_frame.pack(pady=10)

tk.Label(file_frame, text="Sequence File 1:", fg="white", bg="#121212").grid(row=0, column=0, padx=5, pady=5)
entry1 = tk.Entry(file_frame, width=45)
entry1.grid(row=0, column=1, padx=5)
tk.Button(file_frame, text="Browse", command=lambda: browse_file(entry1)).grid(row=0, column=2, padx=5)

tk.Label(file_frame, text="Sequence File 2:", fg="white", bg="#121212").grid(row=1, column=0, padx=5, pady=5)
entry2 = tk.Entry(file_frame, width=45)
entry2.grid(row=1, column=1, padx=5)
tk.Button(file_frame, text="Browse", command=lambda: browse_file(entry2)).grid(row=1, column=2, padx=5)

# Buttons for running and visualization
btn_frame = tk.Frame(root, bg="#121212")
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="▶ Run Alignment", font=("Segoe UI", 11, "bold"),
          bg="#2196F3", fg="white", command=run_and_display, width=18).grid(row=0, column=0, padx=10)

tk.Button(btn_frame, text="🧬 Visualize Serial Matrix", font=("Segoe UI", 11),
          bg="#4CAF50", fg="white", command=lambda: MatrixVisualizer(root, "serial"), width=20).grid(row=0, column=1, padx=10)

tk.Button(btn_frame, text="⚡ Visualize Parallel Matrix", font=("Segoe UI", 11),
          bg="#9C27B0", fg="white", command=lambda: MatrixVisualizer(root, "parallel"), width=22).grid(row=0, column=2, padx=10)

# Output area
text_output = tk.Text(root, wrap="word", height=18, width=85,
                      bg="#1e1e1e", fg="lightgreen", insertbackground="white")
text_output.pack(padx=10, pady=10)

root.mainloop()
