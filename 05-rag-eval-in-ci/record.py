"""Ask the local model for every answer that is not recorded yet.

RAGLAB_LIVE=1 uv run python 05-rag-eval-in-ci/record.py
"""

from evaluate import CONFIGS, load_cases
from pipeline import Pipeline

pipeline = Pipeline()
for name, config in CONFIGS.items():
    for case in load_cases():
        pipeline.answer(case["question"], config)
    print(name, "recorded", flush=True)
