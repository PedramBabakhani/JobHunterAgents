"""Database connection and persistence models."""

import os
from pathlib import Path

from sqlalchemy import JSON, String, Text, create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class JobRecord(Base):
    """Database representation of a job vacancy."""

    __tablename__ = "jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)

    title: Mapped[str] = mapped_column(String(500))
    organization: Mapped[str] = mapped_column(String(300))
    sector: Mapped[str] = mapped_column(String(50), index=True)

    source: Mapped[str] = mapped_column(String(100))

    url: Mapped[str] = mapped_column(Text, unique=True)

    payload: Mapped[dict] = mapped_column(JSON)


def create_database(
    database_url: str | None = None,
) -> Engine:
    """Initialize the database and return its engine."""

    database_url = database_url or os.getenv("DATABASE_URL")

    if database_url is None:
        data_dir = Path("data")
        data_dir.mkdir(parents=True, exist_ok=True)

        database_url = "sqlite:///data/jobhunter.db"

    engine = create_engine(database_url)

    Base.metadata.create_all(engine)

    return engine
