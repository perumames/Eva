"""
Test 1: How much RAM does each DiffSinger ONNX model cost just to LOAD?
Run on the Pi (inside the venv):
    /usr/bin/time -v python load_models.py [folder]
Default folder: voicebank/ next to this script (searched recursively for
.onnx files; virtualenvs, site-packages and hidden folders are skipped)
"""
import gc
import os
import sys
import time

import onnxruntime as ort
import psutil

proc = psutil.Process(os.getpid())


def rss_mb():
    return proc.memory_info().rss / 1024 / 1024


def make_options():
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 1      # the Pi Zero test uses one core
    opts.inter_op_num_threads = 1
    return opts


root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "voicebank")

# Folders that can hold .onnx files that are not voicebank models
# (onnxruntime ships tiny test models inside site-packages).
SKIP_DIRS = {".venv", "venv", "env", "site-packages", "__pycache__", ".idea", ".git"}

models = []
configs = []
for d, dirs, files in os.walk(root):
    dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith(".")]
    for f in files:
        if f.lower().endswith(".onnx"):
            models.append(os.path.join(d, f))
        elif f == "dsconfig.yaml" or f == "vocoder.yaml":
            configs.append(os.path.join(d, f))
models.sort()

if not models:
    msg = f"No .onnx files found under {root}."
    if configs:
        msg += (
            "\nFound DiffSinger config files but no models: the configs probably point to a"
            "\nseparate shared model pack (e.g. '../0_CORE/...'). Download that pack and"
            "\nextract it where the paths in dsconfig.yaml / vocoder.yaml expect it."
        )
    else:
        msg += " Put a DiffSinger voicebank in voicebank/ (next to this script) first."
    sys.exit(msg)

print(f"onnxruntime {ort.__version__} | found {len(models)} model(s)\n")
baseline = rss_mb()
print(f"Python + onnxruntime baseline: {baseline:.1f} MB\n")

# --- Part 1: each model on its own (load, measure, unload) ---
print("=== Each model alone ===")
results = []
for path in models:
    gc.collect()
    before = rss_mb()
    t0 = time.perf_counter()
    try:
        sess = ort.InferenceSession(path, make_options(), providers=["CPUExecutionProvider"])
    except Exception as e:
        print(f"FAILED  {os.path.relpath(path, root)}: {e}\n")
        continue
    load_s = time.perf_counter() - t0
    cost = rss_mb() - before
    size = os.path.getsize(path) / 1024 / 1024
    results.append((os.path.relpath(path, root), size, cost, load_s))

    print(f"{os.path.relpath(path, root)}")
    print(f"  file {size:7.1f} MB | RAM +{cost:7.1f} MB | load {load_s:5.2f} s")
    for i in sess.get_inputs():
        print(f"    in : {i.name:<20} {i.type:<20} {i.shape}")
    for o in sess.get_outputs():
        print(f"    out: {o.name:<20} {o.type:<20} {o.shape}")
    print()
    del sess

# --- Part 2: everything loaded at once (worst case; a render that loads
#     one stage at a time only needs the biggest single model) ---
print("=== All models loaded together ===")
gc.collect()
start = rss_mb()
sessions = []
for path in models:
    try:
        sessions.append(ort.InferenceSession(path, make_options(), providers=["CPUExecutionProvider"]))
    except Exception:
        pass
total = rss_mb()
print(f"Process RSS with all models: {total:.1f} MB  (+{total - start:.1f} MB over baseline)")

print("\n=== Summary (biggest first) ===")
for name, size, cost, load_s in sorted(results, key=lambda r: -r[2]):
    print(f"{cost:7.1f} MB RAM  ({size:6.1f} MB file)  {name}")
print("\nLog this, plus the 'Maximum resident set size' line from /usr/bin/time.")
