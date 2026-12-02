"""Standardized job vacancy model."""

from datetime import UTC, date, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, HttpUrl


class JobSector(StrEnum):
    ACADEMIA = "academia"
    RESEARCH = "research"
    INDUSTRY = "industry"
    UNKNOWN = "unknown"


class WorkMode(StrEnum):
    ONSITE = "onsite"
    HYBRID = "hybrid"
    REMOTE = "remote"
    UNKNOWN = "unknown"


class Seniority(StrEnum):
    INTERNSHIP = "internship"
    JUNIOR = "junior"
    MID_LEVEL = "mid-level"
    SENIOR = "senior"
    LEAD = "lead"
    PHD = "phd"
    POSTDOC = "postdoc"
    UNKNOWN = "unknown"


class Job(BaseModel):
    """A normalized vacancy from any supported job source."""

    id: UUID = Field(default_factory=uuid4)

    title: str = Field(min_length=1)
    organization: str = Field(min_length=1)
    location: str | None = None

    sector: JobSector = JobSector.UNKNOWN
    work_mode: WorkMode = WorkMode.UNKNOWN
    seniority: Seniority = Seniority.UNKNOWN

    description: str = ""
    requirements: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)

    source: str = Field(min_length=1)
    source_job_id: str | None = None
    url: HttpUrl

    salary_text: str | None = None
    employment_type: str | None = None
    remote_eligibility: str | None = None

    published_date: date | None = None
    application_deadline: date | None = None

    discovered_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
