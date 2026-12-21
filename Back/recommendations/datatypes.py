"""Plain data passed between the recommendation services."""

from dataclasses import dataclass

from . import conf


@dataclass(frozen=True)
class RecommendParams:
    """Validated input of ``POST /recommendations/``."""

    category_id: int | None
    category_name: str | None
    mood: str
    difficulty: str
    extra_request: str = ""

    @property
    def mood_option(self) -> conf.Option:
        return conf.MOOD_BY_VALUE[self.mood]

    @property
    def difficulty_option(self) -> conf.Option:
        return conf.DIFFICULTY_BY_VALUE[self.difficulty]

    def to_log(self) -> dict:
        return {
            "category": self.category_id,
            "category_name": self.category_name,
            "mood": self.mood,
            "difficulty": self.difficulty,
            "extra_request": self.extra_request,
        }


@dataclass(frozen=True)
class Pick:
    """One recommended book (by id) with the sentence shown to the user."""

    book_id: int
    reason: str
