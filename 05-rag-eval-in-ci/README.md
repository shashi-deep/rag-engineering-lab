# 05 RAG evaluation in CI

A small change to a RAG pipeline, such as another prompt or one retriever less, can make answers worse while
every unit test stays green. This project is a gate for that. It runs 40 questions through the pipeline, scores
the answers with plain rules and returns exit code 1 if a score drops. The model answers are recorded, so it
needs no model in CI.

## Run it

```
uv run python 05-rag-eval-in-ci/demo.py                        # main, then three proposed changes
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

The third column is a real trade. With the strict prompt this small model refuses too often. With the friendlier
one it answers more questions correctly, but it also guesses. Asked about an error code that does not exist, it
wrote that the code "likely refers to a specific error code in Ledger 3.x/4.x". The gate does not decide which is
better. It makes sure that somebody does, and accepting the change means updating `baseline.json` in the same
pull request.

A fourth change adds one sentence to the prompt and does not record new answers:

```
one sentence is added to the prompt, answers are not recorded again
  FAIL 40 requests have no recorded answer. Run record.py.
  build fails
```

## How it works

- `pipeline.py` takes three sections from keyword search and three from vector search. Answers are stored under
  a hash of the full request. Change the prompt, the passages or the model name and the hash no longer matches,
  so an old answer can never vouch for a new version.
- `checks.py` has the rules: expected facts with accepted spellings, numbers and names that appear nowhere in the
  passages, and one agreed sentence for "no answer".
- `quality_gate.py` compares with `baseline.json`. One of 30 answers may flip, two may not.
- `record.py` asks the model for answers that are missing. The diff of `recordings.jsonl` then shows in the pull
  request what the model says now.

## Limits

- The rules are simple. I compared the rule for expected facts with labels made by reading 60 answers against
  the documents (Claude did the reading). They agree on 51. For example, "more than 60 days after the promised
  date" passes the rule although the claim must be made within 60 days.
- The check for numbers and names cannot see a wrong statement made of correct words. It also raised one false
  alarm, "12:00" where the document says noon.
- 40 questions find large drops, not small ones.
- Recorded answers show what this model said once. They do not notice when a hosted model changes behind its name.
  Run `record.py` against the live model on a schedule for that.

## Sources

- [vcrpy](https://github.com/kevin1024/vcrpy) records HTTP calls for tests in the same spirit.
- [Ragas](https://github.com/vibrantlabsai/ragas) and [promptfoo](https://github.com/promptfoo/promptfoo) are full
  evaluation tools, including checks where a second model judges the answer.
