"""Inspect the public Arbeitnow job board API."""

import httpx

URL = "https://www.arbeitnow.com/api/job-board-api"


def main():
    response = httpx.get(
        URL,
        timeout=30,
        follow_redirects=True,
        headers={"User-Agent": "JobHunterAgents/0.1"},
    )

    print("HTTP status:", response.status_code)
    response.raise_for_status()

    payload = response.json()
    jobs = payload.get("data", [])

    print("Jobs on first page:", len(jobs))
    print("Pagination:", payload.get("links"))

    if jobs:
        print("\nAvailable fields:", list(jobs[0]))

    for job in jobs[:10]:
        print("\n" + "-" * 60)
        print("Title:", job.get("title"))
        print("Company:", job.get("company_name"))
        print("Location:", job.get("location"))
        print("Remote:", job.get("remote"))
        print("Tags:", job.get("tags"))
        print("URL:", job.get("url"))


if __name__ == "__main__":
    main()
