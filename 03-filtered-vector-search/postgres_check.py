"""The same test on a real server. Needs Postgres with pgvector, which CI starts in a container.

An existing table called `items` is dropped and created again.

    DATABASE_URL=postgresql://... \\
    uv run --group postgres python 03-filtered-vector-search/postgres_check.py
"""

import os
import sys
from statistics import mean

import numpy as np
import psycopg
from filtered import WANTED, exact, make_table
from filtered import overlap as recall

ROWS = 50_000
COLUMNS = {"10.0% of rows": "ten_pct", "1.0% of rows": "one_pct", "far cluster": "far"}
NEAREST = f"SELECT id FROM items {{where}} ORDER BY embedding <-> %s::vector LIMIT {WANTED}"


def literal(vector: np.ndarray) -> str:
    return "[" + ",".join(f"{x:.6f}" for x in vector) + "]"


def load(db: psycopg.Connection, table) -> None:
    db.execute("CREATE EXTENSION IF NOT EXISTS vector")
    db.execute("DROP TABLE IF EXISTS items")
    flags = ", ".join(f"{c} boolean" for c in COLUMNS.values())
    db.execute(f"CREATE TABLE items (id int PRIMARY KEY, embedding vector(32), {flags})")
    with db.cursor().copy("COPY items FROM STDIN") as copy:
        for i, vector in enumerate(table.vectors):
            copy.write_row((i, literal(vector), *(bool(table.labels[n][i]) for n in COLUMNS)))
    db.execute("CREATE INDEX items_hnsw ON items USING hnsw (embedding vector_l2_ops)")
    db.execute("VACUUM ANALYZE items")


def measure(db: psycopg.Connection, table, name: str, truth: list) -> tuple[float, int, float, str]:
    query = NEAREST.format(where=f"WHERE {COLUMNS[name]}")
    plan = "\n".join(r[0] for r in db.execute("EXPLAIN " + query, [literal(table.queries[0])]))
    names = {"items_part": "partial hnsw", "items_btree": "btree, sort", "items_hnsw": "hnsw"}
    used = next((label for index, label in names.items() if index in plan), "full scan")
    found = [[r[0] for r in db.execute(query, [literal(q)])] for q in table.queries]
    counts = [len(f) for f in found]
    return mean(counts), min(counts), mean(map(recall, found, truth)), used


def main() -> None:
    table = make_table(ROWS)
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as db:
        load(db, table)
        version = db.execute("SELECT extversion FROM pg_extension WHERE extname='vector'")
        version = version.fetchone()[0]
        default = db.execute("SHOW hnsw.iterative_scan").fetchone()[0]
        server = db.execute("SHOW server_version").fetchone()[0].split()[0]
        print(f"Postgres {server}, pgvector {version}, {ROWS} rows, top {WANTED}")
        print(f"hnsw.iterative_scan is {default!r} when nobody sets it\n")
        print(f"{'filter':<15}{'setting':<24}{'plan':<15}{'rows back':>10}{'fewest':>8}", end="")
        print(f"{'recall':>8}")
        results = {}
        for name in COLUMNS:
            truth = [exact(table, table.labels[name], q) for q in table.queries]
            steps = {
                "planner decides": ["RESET ALL"],
                "index, default setting": ["SET enable_seqscan = off"],
                "index, off": ["SET hnsw.iterative_scan = off"],
                "index, strict_order": ["SET hnsw.iterative_scan = strict_order"],
                "index, relaxed_order": ["SET hnsw.iterative_scan = relaxed_order"],
                "strict, high limits": [
                    "SET hnsw.iterative_scan = strict_order",
                    f"SET hnsw.max_scan_tuples = {ROWS}",
                    "SET hnsw.scan_mem_multiplier = 20",
                ],
                "B-tree on the filter": [
                    "RESET ALL",
                    f"CREATE INDEX items_btree_{COLUMNS[name]} ON items ({COLUMNS[name]})",
                    "ANALYZE items",
                ],
                "HNSW per filter value": [
                    f"DROP INDEX items_btree_{COLUMNS[name]}",
                    f"CREATE INDEX items_part_{COLUMNS[name]} ON items "
                    f"USING hnsw (embedding vector_l2_ops) WHERE {COLUMNS[name]}",
                    "ANALYZE items",
                ],
            }
            for setting, commands in steps.items():
                for command in commands:
                    db.execute(command)
                rows, fewest, right, plan = measure(db, table, name, truth)
                results[name, setting] = fewest
                print(f"{name:<15}{setting:<24}{plan:<15}{rows:>10.1f}{fewest:>8}{right:>8.2f}")
            print()

    major = int(version.split(".")[0])
    checks = {
        "default matches the changelog": default == ("strict_order" if major >= 1 else "off"),
        "off loses rows": results["1.0% of rows", "index, off"] < WANTED,
        "strict_order returns them": results["1.0% of rows", "index, strict_order"] == WANTED,
        "a B-tree returns them too": results["far cluster", "B-tree on the filter"] == WANTED,
    }
    for text, passed in checks.items():
        print(f"{'ok  ' if passed else 'FAIL'} {text}")
    sys.exit(not all(checks.values()))


if __name__ == "__main__":
    main()
