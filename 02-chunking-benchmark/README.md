# 02 Chunking benchmark

Chunking strategies are often compared by "is the answer in the best 5 chunks". That favours large
chunks, because five large chunks are simply more text. This project compares seven strategies twice:
with the same number of chunks, and with the same number of tokens.

## Run it

```
uv run python 02-chunking-benchmark/demo.py
uv run pytest 02-chunking-benchmark
```

No model is needed. The vectors are recorded in `data/chunks-256.npz`.

## Result

94 documents, 201 questions, vector search only. A question counts as answered only if the chunks
that are sent contain every character of the labelled answer.

```
Same number of chunks (5): the usual comparison
strategy               chunks  tokens each  answered  tokens sent
words-300                 166          319      0.65         1224
words-300-overlap-60      179          339      0.67         1297
words-80                  517          102      0.48          485
paragraph                1273           42      0.66          254
section                  1223           43      0.68          281
section+title            1223           48      0.61          308
small-to-big             1273           48      0.70          313

Same number of tokens: the fair comparison
strategy                 250 tokens   500 tokens  1000 tokens  2000 tokens
words-300                      0.18         0.42         0.57         0.76
words-300-overlap-60           0.18         0.45         0.58         0.75
words-80                       0.38         0.47         0.58         0.67
paragraph                      0.65         0.73         0.77         0.83
section                        0.65         0.72         0.78         0.84
section+title                  0.57         0.64         0.76         0.84
small-to-big                   0.64         0.74         0.80         0.86
```

- With five chunks, 300-word windows look as good as sections (0.65 and 0.68). They send four times
  as many tokens for it. With 500 tokens for both, it is 0.42 against 0.72.
- Overlap changed little.
- Putting the document title in front of each section made search worse overall (0.61 against 0.68).
  By question type, it helped questions that name a service (0.93 to 0.98) and hurt exact error codes
  (0.73 to 0.52), because all sections of a document start to look alike.

## How it works

- `chunkers.py` has the strategies. Each returns the text to index and the chunk to send. They are the
  same except for small-to-big, which indexes paragraphs and sends the section around the hit.
- `bench.py` takes chunks in rank order until the budget is used up, then checks if the answer arrived
  complete. Two chunks that meet in the middle of an answer count as complete.
- A test checks that no strategy drops text. It found a real mistake in my first small-to-big: 62
  chunks, among them the first section of every handbook page, were never indexed.

## Limits

- Tokens are counted as words and punctuation marks, which needs no model. For the local chat model
  (Ministral 3 3B) one of these was about 1.6 real tokens, measured on 11 sections.
- "The text arrived" is not "the model answered well". The section strategy can send "Safe at any time."
  without saying which service is meant. Small-to-big sends the title with it.
- The documents are short and have clean headings. Scanned PDFs or long prose would rank differently.
- Vectors are cut to 256 numbers to keep the repo small. The scores are a little lower than with 768.

## Sources

- [Evaluating chunking strategies](https://www.trychroma.com/research/evaluating-chunking) by Chroma, which
  measures at token level as well
- [Contextual retrieval](https://www.anthropic.com/research/contextual-retrieval) by Anthropic, a stronger
  form of adding context to chunks: a model writes a sentence for each one. Not tested here.
