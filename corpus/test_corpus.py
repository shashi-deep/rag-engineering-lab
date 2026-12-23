import re

from build_corpus import DOCS, questions, render

from raglab.corpus import load_docs, load_questions, sections


def test_the_rendered_files_match_their_source():
    rendered = render()
    assert rendered == load_docs(DOCS)
    assert questions(rendered) == load_questions("identifier", "paraphrase", "mixed", "none")


def test_every_answer_is_where_the_label_says():
    docs = load_docs()
    chunks = sections(docs)
    for q in load_questions():
        assert docs[q["doc"]][q["start"] : q["end"]] == q["evidence"]
        assert any(c.covers(q) for c in chunks), q["id"]


def test_questions_without_an_answer_name_nothing_that_exists():
    text = "\n".join(load_docs().values())
    for q in load_questions("none"):
        for name in re.findall(r"[A-Z]{3}-\d+|\w+\.\w+_\w+", q["question"]):
            assert name not in text


def test_the_documents_are_plain_ascii():
    for name, text in load_docs().items():
        assert text.isascii(), name
