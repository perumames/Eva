"""
Child of load_models.py: loads ONE model, dsvocoder/chiaki_vocoder_2026.12.1.onnx, and prints how long loading took.
RAM is not measured here: the parent runs this script inside /usr/bin/time -v.
"""
import os
import time
from pathlib import Path

import onnxruntime as ort

MODEL = Path(__file__).resolve().parent.parent / "voicebank" / "Chiaki" / "dsvocoder" / "chiaki_vocoder_2026.12.1.onnx"

opts = ort.SessionOptions()
opts.execution_mode = ort.ExecutionMode.ORT_PARALLEL  # parallel, so the inter-op threads are used
opts.inter_op_num_threads = os.cpu_count()            # one per core
opts.intra_op_num_threads = 1

start = time.perf_counter()
session = ort.InferenceSession(str(MODEL), opts, providers=["CPUExecutionProvider"])
load_s = time.perf_counter() - start

print(f"load_s={load_s:.3f}", flush=True)
