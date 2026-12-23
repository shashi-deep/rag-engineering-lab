"""Ask the local model for every answer that is not recorded yet.

RAGLAB_LIVE=1 uv run python 05-rag-eval-in-ci/record.py
"""

from evaluate import CONFIGS, load_cases
from pipeline import Pipeline


def main() -> None:
    pipeline = Pipeline()
    for name in ("main", "no-keyword", "friendly-prompt"):
        for case in load_cases():
            pipeline.answer(case["question"], CONFIGS[name])
        print(name, "recorded", flush=True)


if __name__ == "__main__":
    main()
