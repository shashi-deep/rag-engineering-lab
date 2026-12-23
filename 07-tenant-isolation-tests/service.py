"""A retrieval service for several tenants, and versions of it that contain one mistake each.

There is no language model here. The service returns passages, and a passage that reaches the wrong
tenant has leaked, whatever a model would do with it afterwards.
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import asdict, dataclass

from raglab.embed import VectorCache
from raglab.search import BM25, fuse, top


class Denied(PermissionError):
    pass


@dataclass(frozen=True)
class Row:
    id: str
    tenant: str | None
    source: str
    text: str


def digest(*parts: str | None) -> str:
    return hashlib.sha256("\0".join(map(str, parts)).encode()).hexdigest()[:16]


class Service:
    def __init__(self, tenants: set[str], vectors: VectorCache):
        self.tenants = tenants
        self.vectors = vectors
        self.rows: dict[str, Row] = {}
        self.cache: dict[tuple, list[dict]] = {}

    # The tenant is checked in `require` and applied in `visible`. Nothing else decides about it.

    def require(self, tenant: str | None) -> None:
        if tenant not in self.tenants:
            raise Denied(f"unknown tenant {tenant!r}")

    def visible(self, tenant: str | None) -> list[Row]:
        return [r for r in self.rows.values() if r.tenant == tenant]

    def row_id(self, tenant: str | None, source: str, text: str) -> str:
        return digest(tenant, source, text)

    def cache_key(self, tenant: str | None, question: str, k: int) -> tuple:
        return tenant, question, k

    def upload(self, tenant: str | None, source: str, text: str) -> str:
        self.require(tenant)
        row = Row(self.row_id(tenant, source, text), tenant, source, text)
        self.rows[row.id] = row
        self.cache.clear()
        return row.id

    def delete(self, tenant: str | None, source: str) -> None:
        self.require(tenant)
        for row in self.visible(tenant):
            if row.source == source:
                del self.rows[row.id]
        self.cache.clear()

    def keyword(self, tenant: str | None, question: str, k: int) -> list[tuple[Row, float]]:
        return self.keyword_in(self.visible(tenant), question, k)

    def keyword_in(self, rows: list[Row], question: str, k: int) -> list[tuple[Row, float]]:
        if not rows:
            return []
        scores = BM25([r.text for r in rows]).scores(question)
        return [(rows[i], float(scores[i])) for i in top(scores, k, floor=0.0)]

    def nearest(self, tenant: str | None, question: str, k: int) -> list[Row]:
        return self.nearest_in(self.visible(tenant), question, k)

    def nearest_in(self, rows: list[Row], question: str, k: int) -> list[Row]:
        if not rows:
            return []
        query = self.vectors.queries([question])[0]
        return [rows[i] for i in top(self.vectors.docs([r.text for r in rows]) @ query, k)]

    def search(self, tenant: str | None, question: str, k: int = 3) -> list[dict]:
        self.require(tenant)
        key = self.cache_key(tenant, question, k)
        if key not in self.cache:
            keyword = self.keyword(tenant, question, k)
            nearest = self.nearest(tenant, question, k)
            rows = list(dict.fromkeys([r for r, _ in keyword] + nearest))
            order = fuse([[rows.index(r) for r, _ in keyword], [rows.index(r) for r in nearest]], k)
            scores = {r.id: round(s, 4) for r, s in keyword}
            self.cache[key] = [asdict(rows[i]) | {"score": scores.get(rows[i].id)} for i in order]
        return self.cache[key]

    def open(self, tenant: str | None, row_id: str) -> dict:
        """Show the source behind a citation."""
        self.require(tenant)
        row = self.rows.get(row_id)
        if row is None or row not in self.visible(tenant):
            raise Denied("no such passage")  # the same words whether or not it exists
        return asdict(row)


class KeywordWithoutFilter(Service):
    """Keyword search was added later and nobody passed the tenant on."""

    def keyword(self, tenant, question, k):
        return self.keyword_in(list(self.rows.values()), question, k)


class CacheWithoutTenant(Service):
    """The cache key leaves out the tenant."""

    def cache_key(self, tenant, question, k):
        return question, k


class EmptyMeansEverything(Service):
    """`if tenant:` skips the filter when the tenant is missing or empty."""

    def require(self, tenant):
        if tenant:
            super().require(tenant)

    def visible(self, tenant):
        return [r for r in self.rows.values() if not tenant or r.tenant == tenant]


class PrefixMatch(Service):
    """The tenant is matched as a path prefix, so acme also sees acme-labs."""

    def visible(self, tenant):
        return [r for r in self.rows.values() if r.tenant.startswith(tenant)]


class OpenAnyId(Service):
    """Search is filtered, but opening a citation by its id is not."""

    def open(self, tenant, row_id):
        self.require(tenant)
        return asdict(self.rows[row_id])


class UnlabelledIsPublic(Service):
    """An upload without a tenant is accepted and shown to everybody."""

    def require(self, tenant):
        if tenant is not None:
            super().require(tenant)

    def visible(self, tenant):
        return [r for r in self.rows.values() if r.tenant in (tenant, None)]


class OneRowPerText(Service):
    """Equal texts share one row to save space. The last upload decides whose row it is."""

    def row_id(self, tenant, source, text):
        return digest(text)


class SharedWordCounts(Service):
    """Results are filtered, but word rarity is counted over the documents of all tenants."""

    def keyword(self, tenant, question, k):
        everything = self.keyword_in(list(self.rows.values()), question, len(self.rows))
        mine = self.visible(tenant)
        return [(r, s) for r, s in everything if r in mine][:k]


class FilterAfterSearch(Service):
    """The nearest rows are picked from all tenants and filtered afterwards."""

    def nearest(self, tenant, question, k):
        mine = self.visible(tenant)
        return [r for r in self.nearest_in(list(self.rows.values()), question, k) if r in mine]


MISTAKES: list[Callable[..., Service]] = [
    KeywordWithoutFilter,
    CacheWithoutTenant,
    EmptyMeansEverything,
    PrefixMatch,
    OpenAnyId,
    UnlabelledIsPublic,
    OneRowPerText,
    SharedWordCounts,
    FilterAfterSearch,
]
