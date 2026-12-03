"""Inspect the Stellenticket Atom feed."""

from xml.etree import ElementTree as ET

import httpx

URL = "https://stellenticket.tu-berlin.de/en/job-offers.atom"
NS = {"atom": "http://www.w3.org/2005/Atom"}


def main():
    response = httpx.get(
        URL,
        timeout=30,
        follow_redirects=True,
        headers={"User-Agent": "JobHunterAgents/0.1"},
    )

    print("HTTP status:", response.status_code)
    print("Content type:", response.headers.get("content-type"))

    response.raise_for_status()

    root = ET.fromstring(response.content)

    print("Feed title:", root.findtext("atom:title", namespaces=NS))

    entries = root.findall("atom:entry", NS)

    print("Total entries:", len(entries))

    for entry in entries[:5]:
        print("\n" + "=" * 70)

        for element in entry:
            tag = element.tag.split("}")[-1]

            print(f"{tag}:")
            print("  Attributes:", element.attrib)
            print("  Text:", "".join(element.itertext())[:1000])


if __name__ == "__main__":
    main()
