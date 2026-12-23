"""Run the gate on the main version and on three proposed changes:
uv run python 05-rag-eval-in-ci/demo.py"""

import quality_gate
from evaluate import agreement
from pipeline import Pipeline

CHANGES = {
    "main": "no change",
    "no-keyword": "a clean-up removes keyword search",
    "friendly-prompt": "somebody makes the prompt shorter and friendlier",
    "edited-prompt": "one sentence is added to the prompt, answers are not recorded again",
}

if __name__ == "__main__":
    for name, title in CHANGES.items():
        print(f"\n{title}")
        code = quality_gate.main(["--config", name])
        print(f"  exit code {code}")
    same, total = agreement(Pipeline())
    print(
        f"\nThe rule for 'correct' agrees with {same} of {total} labels made by reading the answers"
    )
