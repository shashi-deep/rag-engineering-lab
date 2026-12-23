"""Render corpus/docs and corpus/questions.jsonl from the files in corpus/source.

    uv run python corpus/build_corpus.py

The handbook pages are stored in docs/handbook and are not rendered. Service references, runbooks,
incident logs and release notes are rendered from source/services.toml with a fixed seed, so the
output is the same on every machine.
"""

from __future__ import annotations

import json
import random
import tomllib
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).parent
SOURCE = ROOT / "source"
DOCS = ROOT / "docs"
SEED = 7

SYMPTOMS = [
    "Requests from one zone were slow for a while and then recovered.",
    "Memory grew slowly for three days until a pod was killed.",
    "A customer reported old data in the portal.",
    "The error rate doubled shortly after a release.",
    "The queue in front of the service stopped shrinking.",
    "One pod answered with errors while the others were fine.",
    "The health check failed on two pods at the same time.",
    "A night job ran into the working day.",
    "Support received six similar complaints within an hour.",
    "The daily total did not match the total from the day before.",
    "A partner sent the same file twice.",
    "A certificate warning arrived for a test host.",
    "Latency went up at the full hour and came down ten minutes later.",
    "A replica fell behind the main database.",
    "The disk of one host was filling faster than usual.",
    "Two depots could not connect after a network change.",
    "A dashboard showed no data although the service was working.",
    "Retries came in waves every five minutes.",
]
ACTIONS = [
    "The pod was replaced and the problem did not return.",
    "The release was rolled back. A corrected build went out the next day.",
    "The limit was raised for one day and then put back.",
    "The night job was moved one hour earlier.",
    "The customer was told to clear the browser cache.",
    "The file was removed and the partner was informed.",
    "The alert was wrong. Its rule now needs two bad readings in a row.",
    "The replica was rebuilt from a fresh copy.",
    "Old files were deleted and a cleanup job was added.",
    "The network team restored the earlier routing table.",
    "Nothing was changed. The cause was on the side of a supplier.",
    "The pool of connections was made larger.",
    "The slow query got an index.",
    "The dashboard was pointed at the new metric name.",
    "A missing setting was added to the second zone.",
    "The retry delay now has a random part.",
]
CHANGES = [
    "Default of `{key}` can now be set per tenant.",
    "The value of `{key}` is printed at start-up.",
    "Fixed a crash when `{key}` was left empty.",
    "Error {code} now includes the request id.",
    "Error {code} is counted in its own metric.",
    "Fixed a rare case in which {code} was reported for a request that had worked.",
    "Smaller image and faster start.",
    "Updated libraries. No change in behaviour.",
    "The log line for {code} no longer contains the full address.",
    "Added a test for `{key}` with an extreme value.",
]
RUNBOOK_INTROS = [
    "This page is for the person on call. Read the common failure first if you are in a hurry.",
    "Use this page when an alert for the service fires. Keep it short and keep it correct.",
    "Written for somebody who has never worked on this service.",
]


def rows(block: str) -> list[list[str]]:
    return [[cell.strip() for cell in line.split("|")] for line in block.strip().splitlines()]


def service_reference(name: str, s: dict) -> str:
    out = [f"# {name}: service reference", ""]
    out += [f"The {name} service {s['about']}. It is owned by the {s['team']} team.", ""]
    out += ["## Error codes", ""]
    for number, title, cause, action in rows(s["codes"]):
        out += [f"### {s['prefix']}-{number} {title}", "", f"{cause} {action}", ""]
    out += ["## Configuration", "", "| Key | Default | Meaning |", "| --- | --- | --- |"]
    out += [f"| `{key}` | {value} | {text} |" for key, value, text in rows(s["config"])]
    return "\n".join(out) + "\n"


def runbook(name: str, s: dict, rng: random.Random) -> str:
    parts = [
        ("Service level", f"{s['slo']}. Owner: {s['team']}."),
        ("Depends on", f"The {name} service calls: {s['depends']}. Check these before you dig in."),
        ("Restarting", s["restart"]),
        ("Scaling", s["scale"]),
        ("Common failure", f"{s['failure']}\n\nFirst action: {s['first']}"),
        ("Good to know", s["quirk"]),
    ]
    out = [f"# {name}: runbook", "", rng.choice(RUNBOOK_INTROS), ""]
    for title, body in parts:
        out += [f"## {title}", "", body, ""]
    return "\n".join(out).rstrip() + "\n"


def incident_log(month: int, services: dict, rng: random.Random, first_id: int) -> str:
    out = [f"# Incident log 2026-{month:02d}", "", "Small incidents, SEV3 and SEV4 only.", ""]
    for offset in range(50):
        name = rng.choice(list(services))
        s = services[name]
        number = rng.choice(rows(s["codes"]))[0]
        out += [
            f"### INC-{first_id + offset * 3 + rng.randrange(3)} {name}",
            "",
            f"Day {rng.randint(1, 28)}, {rng.randrange(24):02d}:{rng.randrange(60):02d} UTC, "
            f"{rng.randint(4, 190)} minutes. {rng.choice(SYMPTOMS)} "
            f"Logs showed {s['prefix']}-{number}. {rng.choice(ACTIONS)}",
            "",
        ]
    return "\n".join(out).rstrip() + "\n"


def release_notes(quarter: int, services: dict, rng: random.Random) -> str:
    out = [f"# Release notes 2026 Q{quarter}", ""]
    start = date(2026, 3 * quarter - 2, 1)
    for name, s in services.items():
        for patch in range(2):
            day = start + timedelta(days=rng.randrange(88))
            values = {
                "key": rng.choice(rows(s["config"]))[0],
                "code": f"{s['prefix']}-{rng.choice(rows(s['codes']))[0]}",
            }
            lines = [text.format(**values) for text in rng.sample(CHANGES, 2)]
            version = f"{quarter + 1}.{rng.randrange(30)}.{patch}"
            out += [f"### {name} {version} ({day.isoformat()})", "", *[f"- {x}" for x in lines], ""]
    return "\n".join(out).rstrip() + "\n"


def render() -> dict[str, str]:
    services = tomllib.loads((SOURCE / "services.toml").read_text("utf-8"))
    rng = random.Random(SEED)
    docs = {}
    for name, s in services.items():
        docs[f"services/{name}.md"] = service_reference(name, s)
        docs[f"runbooks/{name}.md"] = runbook(name, s, rng)
    for month in range(1, 13):
        docs[f"incidents/2026-{month:02d}.md"] = incident_log(
            month, services, rng, 20000 + (month - 1) * 150
        )
    for quarter in range(1, 5):
        docs[f"releases/2026-q{quarter}.md"] = release_notes(quarter, services, rng)
    for path in sorted((DOCS / "handbook").glob("*.md")):
        docs[f"handbook/{path.name}"] = path.read_text("utf-8")
    return docs


def find_span(docs: dict[str, str], doc: str, quote: str) -> tuple[int, int]:
    """`@ID` means the entry with that identifier; `first words ... last words` means that range."""
    text = docs[doc]
    if quote.startswith("@"):
        ident = quote[1:]
        if f"| `{ident}` |" in text:
            start = text.index(f"| `{ident}` |")
            return start, text.index("\n", start)
        start = text.index(f"### {ident} ")
        end = min(i for i in (text.find("\n#", start + 5), len(text)) if i != -1)
        return start, len(text[:end].rstrip())
    head, _, tail = quote.partition(" ... ")
    if text.count(head) != 1:
        raise ValueError(f"{doc}: {text.count(head)} matches for {head!r}")
    start = text.index(head)
    return start, text.index(tail, start) + len(tail) if tail else start + len(head)


def questions(docs: dict[str, str]) -> list[dict]:
    out = []
    lines = (SOURCE / "questions.txt").read_text("utf-8").splitlines()
    for line in lines:
        if not line.strip() or line.startswith("#"):
            continue
        kind, doc, question, quote = [part.strip() for part in line.split("|", 3)]
        entry = {"id": f"q{len(out) + 1:03d}", "type": kind, "question": question}
        if doc != "-":
            start, end = find_span(docs, f"{doc}.md", quote)
            entry |= {"doc": f"{doc}.md", "start": start, "end": end}
            entry["evidence"] = docs[f"{doc}.md"][start:end]
        out.append(entry)
    return out


def main() -> None:
    docs = render()
    for name, text in docs.items():
        path = DOCS / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, "utf-8", newline="\n")
    found = questions(docs)
    with (ROOT / "questions.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(q) + "\n" for q in found)
    print(f"{len(docs)} documents, {len(found)} questions")


if __name__ == "__main__":
    main()
