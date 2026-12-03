"""Job discovery through the Greenhouse Job Board API."""

import logging
from html import unescape

import httpx
from bs4 import BeautifulSoup
from pydantic import ValidationError

from jobhunter.models.job import Job
from jobhunter.sources.base import JobSource

logger = logging.getLogger(__name__)


class GreenhouseSource(JobSource):
    def __init__(self, board_token: str, organization: str):
        self.board_token = board_token
        self.organization = organization

    @property
    def name(self) -> str:
        return f"greenhouse-{self.board_token}"

    def fetch_jobs(self) -> list[Job]:
        url = f"https://boards-api.greenhouse.io/v1/boards/{self.board_token}/jobs"

        response = httpx.get(
            url,
            params={"content": "true"},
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
                logger.warning("Invalid Greenhouse vacancy: %s", exc)

        return jobs

    def parse_job(self, entry: dict) -> Job:
        description = BeautifulSoup(
            unescape(entry.get("content") or ""),
            "html.parser",
        ).get_text(" ", strip=True)

        return Job(
            title=entry["title"],
            organization=self.organization,
            location=(entry.get("location") or {}).get("name"),
            description=description,
            source=self.name,
            source_job_id=str(entry["id"]),
            url=entry["absolute_url"],
        )
