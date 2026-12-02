"""Tests for persistent job storage."""

import pytest

from jobhunter.models.job import Job, JobSector
from jobhunter.storage.database import create_database
from jobhunter.storage.repository import JobRepository


@pytest.fixture
def repository():
    engine = create_database("sqlite:///:memory:")

    yield JobRepository(engine)

    engine.dispose()


@pytest.fixture
def sample_job():
    return Job(
        title="Machine Learning Researcher",
        organization="Example University",
        location="Berlin",
        sector=JobSector.ACADEMIA,
        source="example",
        url="https://example.com/jobs/123",
        skills=["Python", "PyTorch"],
    )


def test_empty_database(repository):
    assert repository.count() == 0
    assert repository.list_jobs() == []


def test_save_job(repository, sample_job):
    assert repository.add(sample_job) is True
    assert repository.count() == 1


def test_prevent_duplicate(repository, sample_job):
    assert repository.add(sample_job) is True
    assert repository.add(sample_job) is False
    assert repository.count() == 1


def test_retrieve_job(repository, sample_job):
    repository.add(sample_job)

    jobs = repository.list_jobs()

    assert len(jobs) == 1
    assert jobs[0] == sample_job


def test_multiple_jobs(repository, sample_job):
    second_job = Job(
        title="Data Scientist",
        organization="Example Company",
        source="example",
        url="https://example.com/jobs/456",
    )

    repository.add(sample_job)
    repository.add(second_job)

    assert repository.count() == 2


def test_persistence_after_restart(tmp_path, sample_job):
    database_url = f"sqlite:///{tmp_path / 'jobs.db'}"

    engine = create_database(database_url)
    JobRepository(engine).add(sample_job)
    engine.dispose()

    new_engine = create_database(database_url)

    try:
        repository = JobRepository(new_engine)

        assert repository.count() == 1
        assert repository.list_jobs()[0] == sample_job
    finally:
        new_engine.dispose()
