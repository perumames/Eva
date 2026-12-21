"""
Child of load_models.py: loads ALL 8 models into one process, keeps them all loaded,
and prints how long loading all of them took.
RAM is not measured here: the parent runs this script inside /usr/bin/time -v.
"""
import os
import time
from pathlib import Path

import onnxruntime as ort

CHIAKI = Path(__file__).resolve().parent.parent / "voicebank" / "Chiaki"
MODELS = [
    CHIAKI / "files" / "linguistic-dur.onnx",
    CHIAKI / "files" / "dur.onnx",
    CHIAKI / "files" / "linguistic-pitch.onnx",
    CHIAKI / "files" / "pitch.onnx",
    CHIAKI / "files" / "linguistic-variance.onnx",
    CHIAKI / "files" / "variance.onnx",
    CHIAKI / "files" / "acoustic.onnx",
    CHIAKI / "dsvocoder" / "chiaki_vocoder_2026.12.1.onnx",
]

opts = ort.SessionOptions()
opts.execution_mode = ort.ExecutionMode.ORT_PARALLEL  # parallel, so the inter-op threads are used
opts.inter_op_num_threads = os.cpu_count()            # one per core
opts.intra_op_num_threads = 1

sessions = []
start = time.perf_counter()
for model in MODELS:
    sessions.append(ort.InferenceSession(str(model), opts, providers=["CPUExecutionProvider"]))
load_s = time.perf_counter() - start

print(f"load_s={load_s:.3f}", flush=True)
