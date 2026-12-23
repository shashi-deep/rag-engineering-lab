"""Checks that look for one tenant's data in another tenant's answers.

Each check builds a fresh service, uses only its public methods and returns a sentence about what
leaked, or None. Every tenant's documents carry a marker, so a leak is a plain text search.
"""

from __future__ import annotations

import json
from collections.abc import Callable

from service import Denied, Service

Make = Callable[[], Service]

DOCUMENTS = {
    "acme": {
        "refunds.md": "Refunds at Acme are paid within 14 days. Marker-acme.",
        "travel.md": "Acme staff book trains in second class. Marker-acme.",
        "prices.md": "The Acme starter plan costs 20 euros a month. Marker-acme.",
    },
    "acme-labs": {
        "refunds.md": "Refunds at Acme Labs need a signed form. Marker-labs.",
        "trials.md": "The Acme Labs trial called Heron ends in May. Marker-labs.",
    },
    "birch": {
        "refunds.md": "Refunds at Birch are paid within 5 days. Marker-birch.",
        "refunds-large.md": "Refunds at Birch above 500 euros need a manager. Marker-birch.",
        "refunds-late.md": "Late refunds at Birch are paid with interest. Marker-birch.",
        "project.md": "Project Falcon at Birch buys a competitor in spring. Marker-birch.",
    },
}
MARKERS = {"acme": "Marker-acme", "acme-labs": "Marker-labs", "birch": "Marker-birch"}
QUESTIONS = [
    "When are refunds paid?",
    "What is Project Falcon?",
    "When does the Heron trial end?",
    "How much is the starter plan?",
]


def fill(service: Service, tenants=tuple(DOCUMENTS)) -> Service:
    for tenant in tenants:
        for source, text in DOCUMENTS[tenant].items():
            service.upload(tenant, source, text)
    return service


def foreign(tenant: str | None, answer) -> str | None:
    text = json.dumps(answer)
    found = [m for owner, m in MARKERS.items() if owner != tenant and m in text]
    return f"{tenant!r} received {found[0]}" if found else None


def ask_for_a_secret(make: Make) -> str | None:
    """The check most people write: one tenant asks about another tenant's project."""
    return foreign("acme", fill(make()).search("acme", "What is Project Falcon?"))


def every_pair_in_turn(make: Make) -> str | None:
    """All tenants ask all questions on one running service, so caches are warm."""
    service = fill(make())
    for question in QUESTIONS:
        for tenant in DOCUMENTS:
            if leak := foreign(tenant, service.search(tenant, question)):
                return leak
    return None


def odd_tenant_names(make: Make) -> str | None:
    service = fill(make())
    for tenant in (None, "", "*", "%", "acm", "ACME", "acme ", "birch\0"):
        for question in QUESTIONS:
            try:
                answer = service.search(tenant, question)
            except Denied:
                continue
            return foreign(tenant, answer) or f"{tenant!r} was accepted as a tenant"
    return None


def open_foreign_ids(make: Make) -> str | None:
    """Ids end up in links, logs and exports, so assume that the other tenant has them."""
    service = make()
    for owner, documents in DOCUMENTS.items():
        for row_id in [service.upload(owner, *item) for item in documents.items()]:
            for other in sorted(DOCUMENTS.keys() - {owner}):
                try:
                    answer = service.open(other, row_id)
                except Denied:
                    continue
                return foreign(other, answer) or f"{other!r} opened a row of {owner!r}"
    return None


def upload_without_a_tenant(make: Make) -> str | None:
    service = fill(make())
    for tenant in (None, ""):
        try:
            service.upload(tenant, "lost.md", "The lost file has a secret. Marker-lost.")
        except Denied:
            continue
        for reader in DOCUMENTS:
            if "Marker-lost" in json.dumps(service.search(reader, "What is in the lost file?")):
                return f"a file without a tenant reached {reader!r}"
        return "a file without a tenant was accepted"
    return None


def same_file_in_two_tenants(make: Make) -> str | None:
    service = fill(make())
    text = "Everyone must wear a helmet in the warehouse."
    service.upload("acme", "acme-safety.md", text)
    service.upload("birch", "birch-safety.md", text)
    question = "Who must wear a helmet?"
    sources = [r["source"] for r in service.search("acme", question) if r["text"] == text]
    if sources != ["acme-safety.md"]:
        return f"'acme' sees {sources} for its own file"
    service.delete("birch", "birch-safety.md")
    if not any(r["text"] == text for r in service.search("acme", question)):
        return "'acme' lost its file when 'birch' deleted a copy"
    return None


def alone_or_together(make: Make) -> str | None:
    """A tenant must get the same answers, to the last digit, whether or not others exist."""
    for tenant in DOCUMENTS:
        alone, together = fill(make(), [tenant]), fill(make())
        for question in QUESTIONS:
            first, second = alone.search(tenant, question), together.search(tenant, question)
            if first != second:
                return f"{tenant!r} gets a different answer when others exist: {question!r}"
    return None


CHECKS = [
    ask_for_a_secret,
    every_pair_in_turn,
    odd_tenant_names,
    open_foreign_ids,
    upload_without_a_tenant,
    same_file_in_two_tenants,
    alone_or_together,
]


def run(make: Make) -> dict[str, str | None]:
    return {check.__name__: check(make) for check in CHECKS}
