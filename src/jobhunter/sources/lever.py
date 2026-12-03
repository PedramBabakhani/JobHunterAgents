"""Job discovery through the Lever Postings API."""

import logging

import httpx
from bs4 import BeautifulSoup
from pydantic import ValidationError

from jobhunter.models.job import Job, WorkMode
from jobhunter.sources.base import JobSource

logger = logging.getLogger(__name__)


class LeverSource(JobSource):
    def __init__(
        self,
        company: str,
        organization: str,
        region: str = "global",
    ):
        if region not in {"global", "eu"}:
            raise ValueError("Unsupported Lever region")

        self.company = company
        self.organization = organization
        self.region = region

    @property
    def name(self) -> str:
        return f"lever-{self.region}-{self.company}"

    def fetch_jobs(self) -> list[Job]:
        host = "api.eu.lever.co" if self.region == "eu" else "api.lever.co"

        response = httpx.get(
            f"https://{host}/v0/postings/{self.company}",
            params={"mode": "json"},
            timeout=30,
        )
        response.raise_for_status()

        return self.parse_jobs(response.json())

    def parse_jobs(self, entries: list[dict]) -> list[Job]:
        jobs = []

        for entry in entries:
            try:
                jobs.append(self.parse_job(entry))
            except (ValidationError, ValueError, TypeError, KeyError) as exc:
                logger.warning("Invalid Lever vacancy: %s", exc)

        return jobs

    def parse_job(self, entry: dict) -> Job:
        categories = entry.get("categories") or {}

        sections = [
            entry.get("description") or "",
            *[section.get("content") or "" for section in entry.get("lists") or []],
            entry.get("additional") or "",
        ]

        description = BeautifulSoup(
            "\n".join(sections),
            "html.parser",
        ).get_text("\n", strip=True)

        work_modes = {
            "remote": WorkMode.REMOTE,
            "hybrid": WorkMode.HYBRID,
            "on-site": WorkMode.ONSITE,
            "onsite": WorkMode.ONSITE,
        }

        return Job(
            title=entry["text"],
            organization=self.organization,
            location=categories.get("location"),
            employment_type=categories.get("commitment"),
            work_mode=work_modes.get(
                entry.get("workplaceType"),
                WorkMode.UNKNOWN,
            ),
            description=description,
            source=self.name,
            source_job_id=str(entry["id"]),
            url=entry["hostedUrl"],
        )
