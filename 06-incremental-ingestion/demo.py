"""Show stale answers, then a sync that leaves none:
uv run python 06-incremental-ingestion/demo.py"""

import tempfile
from pathlib import Path

from days import day_one, day_two
from ingest import by_content, by_position, live_rows, stale, sync
from stores import Manifest, VectorStore, search

from raglab.embed import VectorCache

QUESTIONS = [
    "How long do we hold on to pictures of people's doorsteps?",
    "How long can vans manage if the map company goes away?",
]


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


def main() -> None:
    cache = VectorCache("data/sections-768.npz")
    one, two = day_one(), day_two()

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as name:
        folder = Path(name)
        for title, ingest in {"position ids": by_position, "content ids": by_content}.items():
            store = VectorStore(folder / f"{ingest.__name__}.db")
            ingest(one, store, cache.docs)
            ingest(two, store, cache.docs)
            rows = store.rows()
            old = stale(rows, two)
            print(f"=== {title}: {len(rows)} chunks after day two, {len(old)} of them stale")
            for question in QUESTIONS:
                print(f"    {question}")
                for row in search(rows, cache.queries([question])[0], 3):
                    mark = "STALE" if row in old else "ok"
                    print(f"      {mark:<6}{row.doc:<34}{row.text.split(chr(10))[2][:40]}")

        print("\n=== sync")
        store, manifest = VectorStore(folder / "v.db"), Manifest(folder / "m.db")
        print("    day one  ", sync(one, store, manifest, cache.docs))
        for number in (3, 9, 30):
            store.step = manifest.step = crash_at(number)
            try:
                sync(two, store, manifest, cache.docs)
            except Crash as crash:
                seen = live_rows(store, manifest)
                versions = {r.doc: 0 for r in seen}
                print(f"    crash {crash}; readers see {len(versions)} documents")
        store.step = manifest.step = lambda name: None
        print("    day two  ", sync(two, store, manifest, cache.docs))
        print("    once more", sync(two, store, manifest, cache.docs))
        rows = live_rows(store, manifest)
        print(f"    {len(rows)} chunks, {len(stale(store.rows(), two))} stale")
        for question in QUESTIONS:
            print(f"    {question}")
            for row in search(rows, cache.queries([question])[0], 3):
                print(f"      ok    {row.doc:<34}{row.text.split(chr(10))[2][:40]}")


if __name__ == "__main__":
    main()
