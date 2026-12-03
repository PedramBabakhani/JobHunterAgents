"""Job discovery adapter for the public Arbeitnow API."""

import logging
from datetime import UTC, datetime

import httpx
from bs4 import BeautifulSoup
from pydantic import ValidationError

from jobhunter.models.job import Job, JobSector, WorkMode
from jobhunter.sources.base import JobSource

logger = logging.getLogger(__name__)

API_URL = "https://www.arbeitnow.com/api/job-board-api"


class ArbeitnowSource(JobSource):
    """Retrieve industry vacancies from Arbeitnow."""

    def __init__(self, max_pages: int = 3):
        if max_pages < 1:
            raise ValueError("max_pages must be at least 1")

        self.max_pages = max_pages

    @property
    def name(self) -> str:
        return "arbeitnow"

    def fetch_jobs(self) -> list[Job]:
        jobs = []

        with httpx.Client(
            timeout=30,
            follow_redirects=True,
            headers={"User-Agent": "JobHunterAgents/0.1"},
        ) as client:
            for page in range(1, self.max_pages + 1):
                response = client.get(
                    API_URL,
                    params={"page": page},
                )
                response.raise_for_status()

                payload = response.json()
                entries = payload.get("data", [])

                jobs.extend(self.parse_jobs(entries))

                if not entries or not payload.get("links", {}).get("next"):
                    break

        return jobs

    def parse_jobs(self, entries: list[dict]) -> list[Job]:
        jobs = []

        for entry in entries:
            try:
                jobs.append(self.parse_job(entry))
            except (ValidationError, ValueError, TypeError, KeyError) as exc:
                logger.warning("Skipping invalid Arbeitnow vacancy: %s", exc)

        return jobs

    def parse_job(self, entry: dict) -> Job:
        description = BeautifulSoup(
            entry.get("description") or "",
            "html.parser",
        ).get_text(separator="\n", strip=True)

        created_at = entry.get("created_at")
        published_date = (
            datetime.fromtimestamp(created_at, tz=UTC).date() if created_at is not None else None
        )

        return Job(
            title=entry["title"],
            organization=entry["company_name"],
            location=entry.get("location"),
            sector=JobSector.INDUSTRY,
            work_mode=(WorkMode.REMOTE if entry.get("remote") is True else WorkMode.UNKNOWN),
            description=description,
            skills=entry.get("tags") or [],
            source=self.name,
            source_job_id=entry.get("slug"),
            url=entry["url"],
            published_date=published_date,
        )
