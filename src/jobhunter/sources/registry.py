"""Central registry of supported job discovery sources."""

from jobhunter.sources.arbeitnow import ArbeitnowSource
from jobhunter.sources.base import JobSource
from jobhunter.sources.greenhouse import GreenhouseSource
from jobhunter.sources.jobicy import JobicySource
from jobhunter.sources.lever import LeverSource
from jobhunter.sources.stellenticket import StellenticketSource


def get_sources() -> dict[str, JobSource]:
    """Return all currently supported discovery sources."""

    return {
        "Stellenticket - TU Berlin": StellenticketSource(),
        "Arbeitnow": ArbeitnowSource(max_pages=3),
        "Jobicy - Europe": JobicySource(),
        "Contentful": GreenhouseSource("contentful", "Contentful"),
        "Staffbase": GreenhouseSource("staffbase", "Staffbase"),
        "commercetools": GreenhouseSource("commercetools", "commercetools"),
        "DigitalService": GreenhouseSource("digitalservice", "DigitalService"),
        "Grover": GreenhouseSource("grover", "Grover"),
        "Superchat": GreenhouseSource("superchat", "Superchat"),
        "Agicap": LeverSource("agicap", "Agicap"),
        "Malt": LeverSource("malt", "Malt"),
        "Unzer": LeverSource("unzer", "Unzer", region="eu"),
    }
