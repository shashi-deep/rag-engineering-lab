"""Run every check against every mistake:   uv run python 07-tenant-isolation-tests/demo.py"""

from functools import partial

from service import MISTAKES, Service
from suite import CHECKS, DOCUMENTS, run

from raglab.embed import VectorCache


def main() -> None:
    vectors = VectorCache("data/tenants-256.npz", dims=256)
    for number, check in enumerate(CHECKS, 1):
        print(f"{number}  {check.__name__}")
    print(f"\n{'service':<24}" + "".join(f"{n:>3}" for n in range(1, len(CHECKS) + 1)))
    caught = [0] * len(CHECKS)
    examples = []
    for version in [Service, *MISTAKES]:
        results = list(run(partial(version, set(DOCUMENTS), vectors)).values())
        print(f"{version.__name__:<24}" + "".join(f"{'X' if r else '.':>3}" for r in results))
        caught = [n + bool(r) for n, r in zip(caught, results, strict=True)]
        examples += [(version.__name__, next(filter(None, results)))] if any(results) else []
    print(f"{f'found, of {len(MISTAKES)}':<24}" + "".join(f"{n:>3}" for n in caught))
    print("\nFirst thing found in each")
    for name, leak in examples:
        print(f"  {name:<22}{leak}")


if __name__ == "__main__":
    main()
