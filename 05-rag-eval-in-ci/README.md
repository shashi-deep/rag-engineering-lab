# 05 RAG evaluation in CI

A quality gate for a RAG pipeline that runs in CI without a model. A change to the prompt or the retrieval can make
answers worse while every unit test stays green. The gate runs 40 questions through the pipeline, scores the answers
with string rules and returns exit code 1 if a score drops. The model answers are recorded.

## Run it

```
uv run python 05-rag-eval-in-ci/demo.py                                # main, then three proposed changes
uv run python 05-rag-eval-in-ci/quality_gate.py --config no-keyword    # one change; exit code 1
uv run pytest 05-rag-eval-in-ci
```

## Result

30 questions with an answer in the documents and 10 without. The model is Ministral 3 3B at temperature 0.

| Score | Main | Keyword search removed | Shorter, friendlier prompt |
| --- | --- | --- | --- |
| Answer was in the passages | 0.93 | **0.67** | 0.93 |
| Answer has the expected facts | 0.63 | **0.47** | 0.73 |
| Every number and name is in the passages | 1.00 | 1.00 | **0.95** |
| Says "Not in the documents" when it should | 1.00 | 1.00 | **0.00** |
| Build | passes | fails | fails |

The third column is a trade-off. With the strict prompt this model refuses too often. With the friendlier one it
answers more questions correctly, but it also guesses. Asked about an error code that does not exist, it wrote that
the code "likely refers to a specific error code in Ledger 3.x/4.x". The gate does not decide which prompt is
better. It stops the build until the change is accepted by updating `baseline.json` in the same pull request.

A fourth change adds one sentence to the prompt and does not record new answers:

```
one sentence is added to the prompt, answers are not recorded again
  FAIL 40 requests have no recorded answer. Run record.py.
  build fails
```

## How it works

- `pipeline.py` takes three sections from keyword search and three from vector search. Answers are stored under a
  hash of the full request. If the prompt, the passages or the model name change, the hash no longer matches, so an
  old answer cannot be used for a new version.
- `checks.py` has the rules: expected facts with accepted spellings, numbers and names that appear nowhere in the
  passages, and one agreed sentence for "no answer".
- `quality_gate.py` compares the scores with `baseline.json` and accepts a drop of up to 0.04. One of the 30
  answerable questions may flip, two may not. A single wrong answer to the 10 unanswerable ones fails the build.
- `record.py` asks the model for answers that are missing. The diff of `recordings.jsonl` then shows in the pull
  request what the model says now.

## Limits

- The rule for expected facts was compared with labels for 60 answers. The labels were assigned by an LLM that read
  each answer against the documents, and were not checked by independent annotators. Rule and labels agree on 51.
  For example, "more than 60 days after the promised date" passes the rule although the claim must be made within
  60 days.
- The check for numbers and names cannot see a wrong statement made of correct words. It also raised one false
  alarm, "12:00" where the document says noon.
- 40 questions are enough to find large drops only.
- Recorded answers do not show when a hosted model changes behind its name. Running `record.py` against the live
  model on a schedule covers that case.

## Sources

- [vcrpy](https://github.com/kevin1024/vcrpy) records HTTP calls for tests in a similar way.
- [Ragas](https://github.com/vibrantlabsai/ragas) and [promptfoo](https://github.com/promptfoo/promptfoo) are full
  evaluation tools, including checks where a second model judges the answer.
