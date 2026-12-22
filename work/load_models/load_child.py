"""
Child of load_models.py: loads the models it is given into one process, keeps them all
loaded, and prints how long loading took.
RAM is not measured here: the parent runs this script inside /usr/bin/time -v.

Usage (paths are relative to voicebank/Chiaki/):
    python load_child.py                                    no model (the baseline)
    python load_child.py files/dur.onnx                     one model
    python load_child.py files/dur.onnx files/pitch.onnx    several models together
"""
import os
import sys
import time
from pathlib import Path

import onnxruntime as ort

CHIAKI = Path(__file__).resolve().parent.parent / "voicebank" / "Chiaki"
models = sys.argv[1:]  # everything typed after the script name

opts = ort.SessionOptions()
opts.execution_mode = ort.ExecutionMode.ORT_PARALLEL  # parallel, so the inter-op threads are used
opts.inter_op_num_threads = os.cpu_count()            # one per core
opts.intra_op_num_threads = 1

sessions = []
start = time.perf_counter()
for model in models:
    sessions.append(ort.InferenceSession(str(CHIAKI / model), opts, providers=["CPUExecutionProvider"]))
load_s = time.perf_counter() - start

print(f"load_s={load_s:.3f}", flush=True)
