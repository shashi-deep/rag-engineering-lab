import json
from pipeline import *
from raglab.corpus import load_questions
CONFIGS = {"main": Config(), "no-keyword": Config(keyword=0), "friendly-prompt": Config(prompt=FRIENDLY)}
def load_cases():
    labels = {q["question"]: q for q in load_questions("identifier", "paraphrase", "mixed", "none")}
    cases = json.loads((HERE / "cases.json").read_text("utf-8"))
    out = [labels[c["question"]] | {"facts": c["facts"]} for c in cases]
    return out + [q | {"facts": []} for q in load_questions("none")[:10]]
