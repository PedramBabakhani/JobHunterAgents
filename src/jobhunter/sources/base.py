"""Common interface for job discovery sources."""

from abc import ABC, abstractmethod

from jobhunter.models.job import Job


class JobSource(ABC):
    """Base interface for all job source adapters."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the unique name of the source."""
        raise NotImplementedError

    @abstractmethod
    def fetch_jobs(self) -> list[Job]:
        """Retrieve and normalize available vacancies."""
        raise NotImplementedError
