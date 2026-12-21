"""Structured-output schemas for the LLM (pydantic, used as ``response_format``).

No length/range constraints here on purpose: a slightly long reason must not fail the whole
parse. Limits are enforced after parsing (``services.recommend``).
"""

from pydantic import BaseModel, ConfigDict


class CuratorPick(BaseModel):
    model_config = ConfigDict(extra="forbid")

    book_id: int
    reason: str


class CuratorResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    picks: list[CuratorPick]


class QueryExpansion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str
