"""
Child of load_models.py: loads NO model. Only Python + onnxruntime, so the parent can
measure the baseline that every other child's peak RAM includes.
RAM is not measured here: the parent runs this script inside /usr/bin/time -v.
"""
import onnxruntime as ort

print(f"onnxruntime {ort.__version__} imported, no model loaded", flush=True)
