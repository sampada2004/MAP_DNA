from flask import Flask, request, jsonify
import subprocess

app = Flask(_name_)

@app.route("/run")
def run_alignment():
    seq1 = request.args.get("seq1")
    seq2 = request.args.get("seq2")

    serial = subprocess.run(["./serial_alignment", f"../data/{seq1}", f"../data/{seq2}"], capture_output=True, text=True)
    parallel = subprocess.run(["./parallel_alignment", f"../data/{seq1}", f"../data/{seq2}"], capture_output=True, text=True)

    return jsonify({
        "serial": serial.stdout,
        "parallel": parallel.stdout
    })

if _name_ == "_main_":
    app.run(port=5000)