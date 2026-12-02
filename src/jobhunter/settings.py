"""Initial search preferences, independent of the user interface."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SearchSettings:
    location: str = "Berlin"
    remote: str = "Remote from Germany"
    sectors: tuple[str, ...] = ("Academia", "Research", "Industry")
    seniority: tuple[str, ...] = ("Junior", "Mid-level", "Senior")
    languages: tuple[str, ...] = ("English", "German")
