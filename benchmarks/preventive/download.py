"""Retrieve the public test split and read the prompt as data from the pinned evaluator."""

import hashlib
import os
from pathlib import Path
from urllib.request import urlopen

files = {
    "test.csv": (
        "https://huggingface.co/datasets/nsk7153/MedCalc-Bench-Verified/resolve/58fc3de568bfc53a68f32327e58f60dc6eaa17f8/test_data.csv",
        "9d296b09668d945d7c4ad8136032e984a3a3b8b0a7b046eb0f9f787331d9d97d",
    ),
    "run.py": (
        "https://raw.githubusercontent.com/nikhilk7153/MedCalc-Bench-Verified/v1.0.8/evaluation/run.py",
        "edc1725bceb993340a0ff7474173530e3988b356590d3fb8c97f04d83eedc9ac",
    ),
}
if __name__ == "__main__":
    for name, (url, expected) in files.items():
        data = urlopen(url, timeout=60).read()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("Unexpected content")
        (Path(os.environ["MEDCALC_DIR"]) / name).write_bytes(data)
        print("Verified", name)
