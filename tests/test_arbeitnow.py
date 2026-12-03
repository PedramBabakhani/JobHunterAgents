"""Tests for the Arbeitnow source adapter."""

import pytest

from jobhunter.models.job import JobSector, WorkMode
from jobhunter.sources.arbeitnow import ArbeitnowSource


@pytest.fixture
def sample_entry():
    return {
        "slug": "python-developer-example",
        "company_name": "Example Company",
        "title": "Python Developer",
        "description": "<p>Python and SQL experience.</p>",
        "remote": True,
        "url": "https://example.com/jobs/123",
        "tags": ["Python", "SQL"],
        "location": "Berlin",
        "created_at": 1767225600,
    }


def test_parse_job(sample_entry):
    job = ArbeitnowSource().parse_job(sample_entry)

    assert job.title == "Python Developer"
    assert job.organization == "Example Company"
    assert job.location == "Berlin"
    assert job.sector == JobSector.INDUSTRY


def test_remote_job(sample_entry):
    job = ArbeitnowSource().parse_job(sample_entry)

    assert job.work_mode == WorkMode.REMOTE
    assert job.remote_eligibility is None


def test_non_remote_job(sample_entry):
    sample_entry["remote"] = False

    job = ArbeitnowSource().parse_job(sample_entry)

    assert job.work_mode == WorkMode.UNKNOWN


def test_html_description(sample_entry):
    job = ArbeitnowSource().parse_job(sample_entry)

    assert job.description == "Python and SQL experience."


def test_job_metadata(sample_entry):
    job = ArbeitnowSource().parse_job(sample_entry)

    assert job.source == "arbeitnow"
    assert job.source_job_id == "python-developer-example"
    assert job.skills == ["Python", "SQL"]


def test_invalid_entry(sample_entry):
    jobs = ArbeitnowSource().parse_jobs([{"title": "Invalid vacancy"}, sample_entry])

    assert len(jobs) == 1


def test_empty_response():
    assert ArbeitnowSource().parse_jobs([]) == []


def test_invalid_page_limit():
    with pytest.raises(ValueError):
        ArbeitnowSource(max_pages=0)
