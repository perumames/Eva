"""
How much RAM does each CHiAKi model cost just to LOAD, and how long does loading take?

Every model is loaded by its own child script, in its own fresh process, so no model
inherits memory left behind by another. Each child runs inside /usr/bin/time -v, whose
"Maximum resident set size" is that process's peak RAM. The children print their own
load time.

Run on the Pi, inside the venv:
    python load_models.py

Writes one CSV per run next to this script: load_models_YYYY-MM-DD_HH-MM-SS.csv
A child killed by the OOM killer gets completed = no and a note; the others still run.
"""
import csv
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent

# (child script, what it loads)
CHILDREN = [
    ("load_none.py",                 "none (Python + onnxruntime only)"),
    ("load_linguistic_dur.py",       "files/linguistic-dur.onnx"),
    ("load_dur.py",                  "files/dur.onnx"),
    ("load_linguistic_pitch.py",     "files/linguistic-pitch.onnx"),
    ("load_pitch.py",                "files/pitch.onnx"),
    ("load_linguistic_variance.py",  "files/linguistic-variance.onnx"),
    ("load_variance.py",             "files/variance.onnx"),
    ("load_acoustic.py",             "files/acoustic.onnx"),
    ("load_vocoder.py",              "dsvocoder/chiaki_vocoder_2026.12.1.onnx"),
    ("load_all.py",                  "all 8 together"),
]

COLUMNS = ["date", "script", "model", "peak_ram_mb", "load_s", "completed", "notes"]

started = datetime.now()
csv_path = HERE / f"load_models_{started:%Y-%m-%d_%H-%M-%S}.csv"

with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=COLUMNS)
    writer.writeheader()

    for script, model in CHILDREN:
        print(f"--- {script} ({model})", flush=True)
        try:
            result = subprocess.run(
                ["/usr/bin/time", "-v", sys.executable, str(HERE / script)],
                capture_output=True, text=True,
            )
        except FileNotFoundError:
            sys.exit("/usr/bin/time not found. Run this on the Pi (sudo apt install time if it's missing).")

        # /usr/bin/time -v writes its report to stderr, after anything the child wrote there.
        child_err, _, time_report = result.stderr.partition("\tCommand being timed:")

        # Peak RAM: "Maximum resident set size (kbytes): N", in KiB; / 1024 = MB as free -m counts it.
        peak_ram_mb = ""
        for line in time_report.splitlines():
            if "Maximum resident set size" in line:
                peak_ram_mb = f"{int(line.split(':')[-1]) / 1024:.1f}"

        # Load time: the child prints "load_s=N" on stdout.
        load_s = ""
        for line in result.stdout.splitlines():
            if line.startswith("load_s="):
                load_s = line.split("=", 1)[1]

        if "Command terminated by signal 9" in time_report:
            completed, notes = "no", "killed (signal 9, OOM killer)"
        elif "Command terminated by signal" in time_report or "Command exited with non-zero status" in time_report:
            completed, notes = "no", "failed, see the error printed above this row"
        else:
            completed, notes = "yes", ""

        if child_err.strip():
            print(child_err.rstrip(), flush=True)

        row = {
            "date": f"{started:%Y-%m-%d}",
            "script": script,
            "model": model,
            "peak_ram_mb": peak_ram_mb,
            "load_s": load_s,
            "completed": completed,
            "notes": notes,
        }
        writer.writerow(row)
        f.flush()  # each row is on disk as soon as it's measured
        print(f"    peak_ram_mb={peak_ram_mb}  load_s={load_s}  completed={completed}  {notes}", flush=True)

print(f"\nSaved {csv_path.name}")
