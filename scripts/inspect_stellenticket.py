"""Inspect the public Stellenticket job listing structure."""

from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup

URL = "https://stellenticket.tu-berlin.de/en/job-offers"


def main():
    response = httpx.get(
        URL,
        timeout=30,
        follow_redirects=True,
        headers={"User-Agent": "JobHunterAgents/0.1"},
    )

    print("HTTP status:", response.status_code)
    print("Final URL:", response.url)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    print("Page title:", soup.title.get_text(strip=True) if soup.title else "Unknown")

    links = {}

    for link in soup.select("a[href]"):
        href = urljoin(str(response.url), link["href"])
        title = link.get_text(" ", strip=True)

        if title:
            links[href] = title

    print(f"\nFound {len(links)} unique links.\n")

    for href, title in list(links.items())[:80]:
        print(f"{title} -> {href}")


if __name__ == "__main__":
    main()
