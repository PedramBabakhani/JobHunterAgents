"""Remote job discovery through the Jobicy public API."""

import logging
from datetime import datetime

import httpx
from bs4 import BeautifulSoup
from pydantic import ValidationError

from jobhunter.models.job import Job, WorkMode
from jobhunter.sources.base import JobSource

logger = logging.getLogger(__name__)

API_URL = "https://jobicy.com/api/jobs"


class JobicySource(JobSource):
    def __init__(self, count: int = 50, geo: str = "europe"):
        self.count = count
        self.geo = geo

    @property
    def name(self) -> str:
        return "jobicy"

    def fetch_jobs(self) -> list[Job]:
        response = httpx.get(
            API_URL,
            params={"count": self.count, "geo": self.geo},
            timeout=30,
        )
        response.raise_for_status()

        return self.parse_jobs(response.json()["jobs"])

    def parse_jobs(self, entries: list[dict]) -> list[Job]:
        jobs = []

        for entry in entries:
            try:
                jobs.append(self.parse_job(entry))
            except (ValidationError, ValueError, TypeError, KeyError) as exc:
                logger.warning("Invalid Jobicy vacancy: %s", exc)

        return jobs

    def parse_job(self, entry: dict) -> Job:
        description = BeautifulSoup(
            entry.get("jobDescription") or "",
            "html.parser",
        ).get_text(" ", strip=True)

        published = entry.get("pubDate")
        geography = entry.get("jobGeo")

        return Job(
            title=entry["jobTitle"],
            organization=entry["companyName"],
            location=geography,
            remote_eligibility=geography,
            work_mode=WorkMode.REMOTE,
            description=description,
            source=self.name,
            source_job_id=str(entry["id"]),
            url=entry["url"],
            published_date=(datetime.fromisoformat(published).date() if published else None),
        )
