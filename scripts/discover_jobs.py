"""Run multi-source job discovery."""

import logging
from collections import Counter

from jobhunter.services.discovery import DiscoveryService
from jobhunter.sources.arbeitnow import ArbeitnowSource
from jobhunter.sources.stellenticket import StellenticketSource
from jobhunter.storage.database import create_database
from jobhunter.storage.repository import JobRepository


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    engine = create_database()

    try:
        repository = JobRepository(engine)

        sources = [
            StellenticketSource(),
            ArbeitnowSource(max_pages=3),
        ]

        service = DiscoveryService(
            sources=sources,
            repository=repository,
        )

        result = service.run()

        print("\n--- Discovery results ---")
        print("Discovered:", result.discovered)
        print("Saved:", result.saved)
        print("Duplicates:", result.duplicates)
        print("Errors:", result.errors)
        print("Total stored jobs:", repository.count())

        jobs = repository.list_jobs()

        print("\n--- Jobs by source ---")

        for source, count in Counter(job.source for job in jobs).items():
            print(f"{source}: {count}")

        print("\n--- Sample vacancies ---")

        for job in jobs[:10]:
            print(f"\nTitle: {job.title}")
            print(f"Organization: {job.organization}")
            print(f"Location: {job.location}")
            print(f"Source: {job.source}")
            print(f"URL: {job.url}")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
