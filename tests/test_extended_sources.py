"""Tests for additional public job source adapters."""

import pytest

from jobhunter.models.job import WorkMode
from jobhunter.sources.greenhouse import GreenhouseSource
from jobhunter.sources.jobicy import JobicySource
from jobhunter.sources.lever import LeverSource
from jobhunter.sources.registry import get_sources


def test_jobicy():
    job = JobicySource().parse_job(
        {
            "id": 123,
            "jobTitle": "Machine Learning Engineer",
            "companyName": "Example AI",
            "jobGeo": "Europe",
            "jobDescription": "<p>Python and PyTorch</p>",
            "pubDate": "2026-12-01T10:00:00+00:00",
            "url": "https://example.com/jobs/123",
        }
    )

    assert job.title == "Machine Learning Engineer"
    assert job.work_mode == WorkMode.REMOTE
    assert job.remote_eligibility == "Europe"
    assert job.description == "Python and PyTorch"


def test_greenhouse():
    source = GreenhouseSource("example", "Example Company")

    job = source.parse_job(
        {
            "id": 456,
            "title": "Data Scientist",
            "location": {"name": "Berlin"},
            "content": "&lt;p&gt;Python required&lt;/p&gt;",
            "absolute_url": "https://example.com/jobs/456",
        }
    )

    assert job.organization == "Example Company"
    assert job.location == "Berlin"
    assert job.description == "Python required"
    assert job.source == "greenhouse-example"


def test_lever():
    source = LeverSource("example", "Example Company")

    job = source.parse_job(
        {
            "id": "789",
            "text": "Research Engineer",
            "categories": {
                "location": "Berlin",
                "commitment": "Full-time",
            },
            "workplaceType": "hybrid",
            "description": "<p>Research and development</p>",
            "hostedUrl": "https://example.com/jobs/789",
        }
    )

    assert job.title == "Research Engineer"
    assert job.location == "Berlin"
    assert job.work_mode == WorkMode.HYBRID


def test_invalid_lever_region():
    with pytest.raises(ValueError):
        LeverSource("example", "Example", region="invalid")


@pytest.mark.parametrize(
    "source",
    [
        JobicySource(),
        GreenhouseSource("example", "Example"),
        LeverSource("example", "Example"),
    ],
)
def test_invalid_entries(source):
    assert source.parse_jobs([{}]) == []


def test_source_registry():
    sources = get_sources()

    assert len(sources) >= 12

    names = [source.name for source in sources.values()]

    assert len(names) == len(set(names))
