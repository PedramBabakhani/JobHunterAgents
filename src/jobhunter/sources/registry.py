"""Central registry of supported job discovery sources."""

from jobhunter.sources.arbeitnow import ArbeitnowSource
from jobhunter.sources.base import JobSource
from jobhunter.sources.stellenticket import StellenticketSource


def get_sources() -> dict[str, JobSource]:
    """Return all currently supported discovery sources."""

    return {
        "Stellenticket - TU Berlin": StellenticketSource(),
        "Arbeitnow": ArbeitnowSource(max_pages=3),
    }
