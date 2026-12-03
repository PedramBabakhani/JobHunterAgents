"""Retrieve vacancies from Stellenticket Atom feeds."""

import logging
from datetime import datetime
from xml.etree import ElementTree as ET

import httpx
from bs4 import BeautifulSoup
from pydantic import ValidationError

from jobhunter.models.job import Job
from jobhunter.sources.base import JobSource

logger = logging.getLogger(__name__)

NS = {"atom": "http://www.w3.org/2005/Atom"}

TU_BERLIN_FEED = "https://stellenticket.tu-berlin.de/en/job-offers.atom"


class StellenticketSource(JobSource):
    """Reusable adapter for Stellenticket Atom feeds."""

    def __init__(
        self,
        feed_url: str = TU_BERLIN_FEED,
        source_name: str = "stellenticket-tu-berlin",
    ):
        self.feed_url = feed_url
        self.source_name = source_name

    @property
    def name(self) -> str:
        return self.source_name

    def fetch_jobs(self) -> list[Job]:
        """Retrieve and parse the configured Atom feed."""

        response = httpx.get(
            self.feed_url,
            timeout=30,
            follow_redirects=True,
            headers={"User-Agent": "JobHunterAgents/0.1"},
        )

        response.raise_for_status()

        return self.parse_feed(response.content)

    def parse_feed(self, content: bytes | str) -> list[Job]:
        """Normalize Atom entries into validated Job objects."""

        root = ET.fromstring(content)

        if root.tag != f"{{{NS['atom']}}}feed":
            raise ValueError("Expected an Atom feed")

        jobs = []

        for entry in root.findall("atom:entry", NS):
            try:
                job = self.parse_entry(entry)

                if job is not None:
                    jobs.append(job)

            except (ValidationError, ValueError) as exc:
                logger.warning("Skipping invalid vacancy: %s", exc)

        return jobs

    def parse_entry(self, entry: ET.Element) -> Job | None:
        """Convert an individual Atom entry into a vacancy."""

        title = entry.findtext("atom:title", default="", namespaces=NS).strip()

        source_id = entry.findtext("atom:id", default="", namespaces=NS).strip()

        author = entry.findtext(
            "atom:author/atom:name",
            default="",
            namespaces=NS,
        ).strip()

        link = entry.find("atom:link[@rel='alternate']", NS)

        if link is None:
            link = entry.find("atom:link", NS)

        url = link.get("href") if link is not None else None

        if not title or not url:
            logger.warning("Skipping entry without title or URL")
            return None

        summary = entry.findtext("atom:summary", default="", namespaces=NS)

        description = BeautifulSoup(summary, "html.parser").get_text(separator="\n", strip=True)

        published = entry.findtext("atom:published", namespaces=NS)

        published_date = datetime.fromisoformat(published).date() if published else None

        return Job(
            title=title,
            organization=author or "Unknown",
            source=self.name,
            source_job_id=source_id or None,
            url=url,
            description=description,
            published_date=published_date,
        )
