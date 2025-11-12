import streamlit as st
import subprocess
import pandas as pd
import matplotlib.pyplot as plt
import os
import time

st.set_page_config(page_title="DNA Sequence Alignment Benchmark", layout="wide")

st.title("🧬 DNA Sequence Alignment Benchmark (Needleman–Wunsch + OpenMP)")

# --- Input Section ---
st.subheader("Enter DNA Sequences")
seqA = st.text_area("Sequence A", "ATGCGTACGTAGCTAGCTAGCTA")
seqB = st.text_area("Sequence B", "ATGCGTAGCTAGCTACGTCGTA")

threads = st.slider("Number of Threads", 1, 8, 4)

run_button = st.button("🚀 Run Alignment")

# --- Run C++ executable ---
if run_button:
    st.info("Running DNA Alignment... Please wait ⏳")
    start = time.time()

    # Run your compiled program
    result = subprocess.run(
        ["./dna_alignment.exe"], 
        capture_output=True, text=True
    )
    end = time.time()

    # Display raw output
    st.subheader("📜 Console Output:")
    st.code(result.stdout)

    # Extract times from the output
    lines = result.stdout.splitlines()
    serial_time, parallel_time, speedup = None, None, None

    for line in lines:
        if "Serial Execution Time" in line:
            serial_time = float(line.split(":")[1].split()[0])
        elif "Parallel Execution Time" in line:
            parallel_time = float(line.split(":")[1].split()[0])
        elif "Speedup" in line:
            speedup = float(line.split(":")[1].split("x")[0])

    if serial_time and parallel_time:
        st.success(f"✅ Serial Time: {serial_time:.3f} sec | Parallel Time: {parallel_time:.3f} sec")
        st.info(f"⚡ Speedup: {speedup:.2f}x")

        # Save results
        data = {"Threads": [threads], "Serial Time": [serial_time], "Parallel Time": [parallel_time], "Speedup": [speedup]}
        df = pd.DataFrame(data)
        if os.path.exists("results.csv"):
            df.to_csv("results.csv", mode="a", header=False, index=False)
        else:
            df.to_csv("results.csv", index=False)

        # --- Plot Results ---
        if os.path.exists("results.csv"):
            history = pd.read_csv("results.csv")
            st.subheader("📈 Performance Over Runs")
            fig, ax = plt.subplots()
            ax.plot(history["Threads"], history["Speedup"], marker="o", label="Speedup")
            ax.set_xlabel("Threads")
            ax.set_ylabel("Speedup")
            ax.set_title("Parallel Speedup (OpenMP)")
            ax.legend()
            st.pyplot(fig)

    else:
        st.error("⚠️ Could not extract timing info. Check if the executable output format matches expected lines.")
