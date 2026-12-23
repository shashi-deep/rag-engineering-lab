"""The handbook on two days. Between them somebody edits, shortens, renames and deletes files."""

from raglab.corpus import load_docs


def day_one() -> dict[str, str]:
    docs = load_docs()
    return {name: text for name, text in docs.items() if name.startswith("handbook/")}


def day_two() -> dict[str, str]:
    docs = day_one()

    # One number changes.
    name = "handbook/data-retention.md"
    docs[name] = docs[name].replace("are kept for 90 days only", "are kept for 45 days only")

    # A section in the middle is removed, so everything after it moves up.
    name = "handbook/cost-review.md"
    start, end = docs[name].index("## Common waste"), docs[name].index("## Commitments")
    docs[name] = docs[name][:start] + docs[name][end:]

    # One file is renamed, one is deleted.
    docs["handbook/partner-sandbox.md"] = docs.pop("handbook/sandbox.md")
    del docs["handbook/vendor-outages.md"]
    return docs
