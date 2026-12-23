"""Embed every section and question once with the local model and save the vectors.

RAGLAB_LIVE=1 uv run python corpus/record_sections.py
"""

from raglab.corpus import load_docs, load_questions, sections
from raglab.embed import VectorCache

cache = VectorCache("data/sections-768.npz")
print("sections", cache.docs([c.text for c in sections(load_docs())]).shape)
everything = load_questions("identifier", "paraphrase", "mixed", "none")
print("questions", cache.queries([q["question"] for q in everything]).shape)
