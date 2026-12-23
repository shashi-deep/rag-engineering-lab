"""Run the gate on the main version and on three proposed changes:
uv run python 05-rag-eval-in-ci/demo.py"""

import gate

CHANGES = {
    "main": "no change",
    "no-keyword": "a clean-up removes keyword search",
    "friendly-prompt": "somebody makes the prompt shorter and friendlier",
    "edited-prompt": "one sentence is added to the prompt, answers are not recorded again",
}

if __name__ == "__main__":
    for name, title in CHANGES.items():
        print(f"\n{title}")
        code = gate.main(["--config", name])
        print(f"  exit code {code}")
