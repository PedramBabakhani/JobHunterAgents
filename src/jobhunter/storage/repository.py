"""Repository for saving and retrieving job vacancies."""

from sqlalchemy import func, select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from jobhunter.models.job import Job
from jobhunter.storage.database import JobRecord


class JobRepository:
    """Provide database operations for job vacancies."""

    def __init__(self, engine: Engine):
        self.engine = engine

    def add(self, job: Job) -> bool:
        """Save a vacancy. Return False for a duplicate URL."""

        with Session(self.engine) as session:
            existing = session.scalar(select(JobRecord).where(JobRecord.url == str(job.url)))

            if existing is not None:
                return False

            record = JobRecord(
                id=str(job.id),
                title=job.title,
                organization=job.organization,
                sector=job.sector.value,
                source=job.source,
                url=str(job.url),
                payload=job.model_dump(mode="json"),
            )

            session.add(record)

            try:
                session.commit()
            except IntegrityError:
                session.rollback()

                duplicate = session.scalar(select(JobRecord).where(JobRecord.url == str(job.url)))

                if duplicate is not None:
                    return False

                raise

            return True

    def list_jobs(self) -> list[Job]:
        """Retrieve all stored vacancies."""

        with Session(self.engine) as session:
            records = session.scalars(select(JobRecord).order_by(JobRecord.title)).all()

            return [Job.model_validate(record.payload) for record in records]

    def count(self) -> int:
        """Return the number of stored vacancies."""

        with Session(self.engine) as session:
            result = session.scalar(select(func.count()).select_from(JobRecord))

            return int(result or 0)
