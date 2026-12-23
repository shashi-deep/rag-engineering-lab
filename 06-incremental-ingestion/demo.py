"""Show stale answers, then a sync that leaves none:
uv run python 06-incremental-ingestion/demo.py"""

import re
import tempfile
from pathlib import Path

from days import day_one, day_two
from ingest import by_content, by_position, live_rows, stale, sync
from stores import Manifest, Row, VectorStore, search

from raglab.embed import VectorCache

# question -> the words to look for in the results
QUESTIONS = {
    "How long do we hold on to pictures of people's doorsteps?": r"kept for \d+ days only",
    "How long can vans manage if the map company goes away?": r"Without the map supplier",
}


class Crash(Exception):
    pass


def crash_at(number: int):
    """A step function that stops the run just before write number `number`."""
    count = 0

    def step(name: str) -> None:
        nonlocal count
        count += 1
        if count == number:
            raise Crash(f"before write {number}: {name}")

    return step


def show(rows: list[Row], old: list[Row], cache: VectorCache) -> None:
    for question, words in QUESTIONS.items():
        print(f"    {question}")
        for row in search(rows, cache.queries([question])[0], 3):
            found = re.search(words, row.text)
            text = f'"{found.group()}"' if found else ""
            print(f"      {'STALE' if row in old else 'ok':<6}{row.doc:<41}{text}")


def main() -> None:
    cache = VectorCache("data/sections-768.npz")
    one, two = day_one(), day_two()

    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        for title, ingest in {"position ids": by_position, "content ids": by_content}.items():
            store = VectorStore(folder / f"{ingest.__name__}.db")
            ingest(one, store, cache.docs)
            ingest(two, store, cache.docs)
            rows = store.rows()
            old = stale(rows, two)
            print(f"=== {title}: {len(rows)} chunks after day two, {len(old)} of them stale")
            show(rows, old, cache)
            store.db.close()  # Windows cannot delete a file that is open

        print("=== sync")
        store, manifest = VectorStore(folder / "v.db"), Manifest(folder / "m.db")
        print("    day one  ", sync(one, store, manifest, cache.docs))
        for number in (3, 9):
            store.step = manifest.step = crash_at(number)
            try:
                sync(two, store, manifest, cache.docs)
            except Crash as crash:
                left = len(store.rows()) - len(live_rows(store, manifest))
                print(f"    crash {crash}; {left} unpublished or old chunks, hidden from readers")
        store.step = manifest.step = lambda name: None
        print("    day two  ", sync(two, store, manifest, cache.docs))
        print("    once more", sync(two, store, manifest, cache.docs))
        rows = live_rows(store, manifest)
        print(f"    {len(rows)} chunks, {len(stale(store.rows(), two))} stale")
        show(rows, stale(rows, two), cache)
        store.db.close()
        manifest.db.close()


if __name__ == "__main__":
    main()
