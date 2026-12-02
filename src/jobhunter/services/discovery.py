"""Coordinate job discovery and persistent storage."""

import logging
from dataclasses import dataclass, field

from jobhunter.sources.base import JobSource
from jobhunter.storage.repository import JobRepository

logger = logging.getLogger(__name__)


@dataclass
class DiscoveryResult:
    """Summary of a discovery execution."""

    discovered: int = 0
    saved: int = 0
    duplicates: int = 0
    errors: dict[str, str] = field(default_factory=dict)


class DiscoveryService:
    """Execute job source adapters and store their results."""

    def __init__(
        self,
        sources: list[JobSource],
        repository: JobRepository,
    ):
        self.sources = sources
        self.repository = repository

    def run(self) -> DiscoveryResult:
        """Execute all configured job sources."""

        result = DiscoveryResult()

        for source in self.sources:
            logger.info("Starting source: %s", source.name)

            try:
                jobs = source.fetch_jobs()
            except Exception as exc:
                logger.exception("Source failed: %s", source.name)
                result.errors[source.name] = str(exc)
                continue

            result.discovered += len(jobs)

            for job in jobs:
                if self.repository.add(job):
                    result.saved += 1
                else:
                    result.duplicates += 1

            logger.info(
                "Finished source %s: %d vacancies",
                source.name,
                len(jobs),
            )

        return result
