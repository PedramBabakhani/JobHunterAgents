"""Tests for the job discovery service."""

import pytest

from jobhunter.models.job import Job
from jobhunter.services.discovery import DiscoveryService
from jobhunter.sources.base import JobSource
from jobhunter.storage.database import create_database
from jobhunter.storage.repository import JobRepository


class MockSource(JobSource):
    @property
    def name(self) -> str:
        return "mock-source"

    def fetch_jobs(self) -> list[Job]:
        return [
            Job(
                title="Research Engineer",
                organization="Example University",
                location="Berlin",
                source=self.name,
                url="https://example.com/jobs/1",
            ),
            Job(
                title="Junior Data Scientist",
                organization="Example Company",
                location="Berlin",
                source=self.name,
                url="https://example.com/jobs/2",
            ),
        ]


class FailingSource(JobSource):
    @property
    def name(self) -> str:
        return "failing-source"

    def fetch_jobs(self) -> list[Job]:
        raise RuntimeError("Source unavailable")


@pytest.fixture
def repository():
    engine = create_database("sqlite:///:memory:")

    yield JobRepository(engine)

    engine.dispose()


def test_discover_jobs(repository):
    service = DiscoveryService(
        sources=[MockSource()],
        repository=repository,
    )

    result = service.run()

    assert result.discovered == 2
    assert result.saved == 2
    assert result.duplicates == 0
    assert repository.count() == 2


def test_repeated_discovery(repository):
    service = DiscoveryService(
        sources=[MockSource()],
        repository=repository,
    )

    service.run()
    result = service.run()

    assert result.discovered == 2
    assert result.saved == 0
    assert result.duplicates == 2
    assert repository.count() == 2


def test_source_failure(repository):
    service = DiscoveryService(
        sources=[FailingSource(), MockSource()],
        repository=repository,
    )

    result = service.run()

    assert "failing-source" in result.errors
    assert result.saved == 2
    assert repository.count() == 2


def test_no_sources(repository):
    service = DiscoveryService(
        sources=[],
        repository=repository,
    )

    result = service.run()

    assert result.discovered == 0
    assert result.saved == 0
    assert result.errors == {}
