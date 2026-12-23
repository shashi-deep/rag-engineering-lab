import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from days import day_one, day_two
from ingest import RefusedError, by_content, by_position, live_rows, stale, sync
from stores import Manifest, VectorStore

from raglab.corpus import sections


class Crash(Exception):
    pass


def embed(texts: list[str]) -> np.ndarray:
    """These tests do not look at relevance, so any vector will do."""
    return np.array([[len(t), 1.0] for t in texts], "float32")


def open_both(folder: Path, crash_at: int = 0):
    count = 0

    def step(name: str) -> None:
        nonlocal count
        count += 1
        if count == crash_at:
            raise Crash

    return VectorStore(folder / "v.db", step), Manifest(folder / "m.db", step)


def view(store, manifest) -> dict[str, list[str]]:
    seen = {}
    for row in live_rows(store, manifest):
        seen.setdefault(row.doc, []).append(row.text)
    return {doc: sorted(texts) for doc, texts in seen.items()}


def expected(docs) -> dict[str, list[str]]:
    return {doc: sorted(c.text for c in sections({doc: text})) for doc, text in docs.items()}


@pytest.fixture
def after_day_one(tmp_path):
    sync(day_one(), *open_both(tmp_path), embed)
    return tmp_path


@pytest.mark.parametrize("ingest", [by_position, by_content])
def test_both_common_versions_leave_stale_chunks(tmp_path, ingest):
    store = VectorStore(tmp_path / "v.db")
    ingest(day_one(), store, embed)
    assert stale(store.rows(), day_one()) == []
    ingest(day_two(), store, embed)
    assert len(stale(store.rows(), day_two())) >= 9


def test_sync_leaves_exactly_the_current_documents(after_day_one):
    store, manifest = open_both(after_day_one)
    report = sync(day_two(), store, manifest, embed)
    assert view(store, manifest) == expected(day_two())
    assert stale(store.rows(), day_two()) == []
    assert report.embedded == 1  # one section has new text; the rest is reused or skipped


def test_a_second_run_writes_nothing(after_day_one):
    store, manifest = open_both(after_day_one, crash_at=1)  # any write would raise
    report = sync(day_one(), store, manifest, embed)
    assert (report.embedded, report.deleted) == (0, 0)


def test_a_crash_before_any_write_is_safe(after_day_one):
    old, new = expected(day_one()), expected(day_two())
    crashes = 0
    for number in range(1, 200):
        # Start from a copy of day one each time and stop just before write `number`.
        folder = after_day_one / str(number)
        folder.mkdir()
        for name in ("v.db", "m.db"):
            (folder / name).write_bytes((after_day_one / name).read_bytes())
        try:
            sync(day_two(), *open_both(folder, number), embed)
        except Crash:
            crashes += 1
        else:
            break

        store, manifest = open_both(folder)
        for doc, texts in view(store, manifest).items():
            assert texts in (old.get(doc), new.get(doc)), f"{doc} is half old, half new"
        assert set(new) & set(old) <= set(view(store, manifest)), "a document went missing"

        sync(day_two(), store, manifest, embed)
        assert view(store, manifest) == new
        assert stale(store.rows(), day_two()) == []
    assert crashes > 20


KILLED = """
import os, sys
from pathlib import Path
from test_ingest import day_two, embed, open_both, sync
store, manifest = open_both(Path(sys.argv[1]))
count = 0
def step(name):
    global count
    count += 1
    if count == 12:
        os._exit(9)  # no clean-up, no commit, no close
store.step = manifest.step = step
sync(day_two(), store, manifest, embed)
"""


def test_a_killed_process_leaves_a_state_that_the_next_run_repairs(after_day_one):
    here = Path(__file__).parent
    done = subprocess.run([sys.executable, "-c", KILLED, str(after_day_one)], cwd=here)
    assert done.returncode == 9
    store, manifest = open_both(after_day_one)
    assert len(store.rows()) != len(live_rows(store, manifest))
    sync(day_two(), store, manifest, embed)
    assert view(store, manifest) == expected(day_two())
    assert stale(store.rows(), day_two()) == []


def test_an_empty_source_does_not_empty_the_index(after_day_one):
    store, manifest = open_both(after_day_one)
    with pytest.raises(RefusedError, match="38 of 38"):
        sync({}, store, manifest, embed)
    assert view(store, manifest) == expected(day_one())
    sync({}, store, manifest, embed, allow_mass_delete=True)
    assert store.rows() == []
