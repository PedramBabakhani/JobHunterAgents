import pytest
from pydantic import ValidationError

from jobhunter.models.job import Job, JobSector, WorkMode


def test_create_academic_job():
    job = Job(
        title="Research Associate - Machine Learning",
        organization="Example University",
        location="Berlin",
        sector=JobSector.ACADEMIA,
        work_mode=WorkMode.HYBRID,
        source="example",
        url="https://example.com/jobs/123",
    )

    assert job.title == "Research Associate - Machine Learning"
    assert job.sector == JobSector.ACADEMIA
    assert job.location == "Berlin"
    assert job.id is not None


def test_invalid_job_url():
    with pytest.raises(ValidationError):
        Job(
            title="Data Scientist",
            organization="Example Company",
            source="example",
            url="invalid-url",
        )


def test_unique_job_ids():
    data = {
        "title": "Python Developer",
        "organization": "Example Company",
        "source": "example",
        "url": "https://example.com/jobs/456",
    }

    assert Job(**data).id != Job(**data).id


def test_missing_optional_information():
    job = Job(
        title="Research Engineer",
        organization="Example Institute",
        source="example",
        url="https://example.com/jobs/789",
    )

    assert job.application_deadline is None
    assert job.work_mode == WorkMode.UNKNOWN
    assert job.skills == []
