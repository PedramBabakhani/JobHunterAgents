"""Tests for the Stellenticket Atom adapter."""

import pytest

from jobhunter.sources.stellenticket import StellenticketSource

SAMPLE_FEED = """
<feed xmlns="http://www.w3.org/2005/Atom">
    <title>Example Job Feed</title>
    <entry>
        <id>tag:example.com,2026:Vacancy/123</id>
        <title>Machine Learning Researcher</title>
        <published>2026-12-02T11:34:09+01:00</published>
        <link rel="alternate"
              href="https://example.com/jobs/123"/>
        <author>
            <name>Example University</name>
        </author>
        <summary type="html">
            &lt;p&gt;Python and PyTorch required.&lt;/p&gt;
        </summary>
    </entry>
</feed>
"""


def test_parse_feed():
    source = StellenticketSource()

    jobs = source.parse_feed(SAMPLE_FEED)

    assert len(jobs) == 1
    assert jobs[0].title == "Machine Learning Researcher"
    assert jobs[0].organization == "Example University"


def test_parse_job_metadata():
    source = StellenticketSource()

    job = source.parse_feed(SAMPLE_FEED)[0]

    assert job.source == "stellenticket-tu-berlin"
    assert job.source_job_id == "tag:example.com,2026:Vacancy/123"
    assert str(job.url) == "https://example.com/jobs/123"
    assert str(job.published_date) == "2026-12-02"


def test_clean_html_description():
    source = StellenticketSource()

    job = source.parse_feed(SAMPLE_FEED)[0]

    assert job.description == "Python and PyTorch required."


def test_empty_feed():
    source = StellenticketSource()

    jobs = source.parse_feed('<feed xmlns="http://www.w3.org/2005/Atom"/>')

    assert jobs == []


def test_invalid_entry():
    source = StellenticketSource()

    jobs = source.parse_feed(
        """
        <feed xmlns="http://www.w3.org/2005/Atom">
            <entry>
                <title>Missing URL</title>
            </entry>
        </feed>
        """
    )

    assert jobs == []


def test_custom_source_name():
    source = StellenticketSource(source_name="another-university")

    job = source.parse_feed(SAMPLE_FEED)[0]

    assert job.source == "another-university"


def test_non_atom_document():
    source = StellenticketSource()

    with pytest.raises(ValueError):
        source.parse_feed("<html></html>")
