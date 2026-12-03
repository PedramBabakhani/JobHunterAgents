"""Live job discovery and vacancy exploration."""

import os
from collections import Counter

import streamlit as st

from jobhunter.services.discovery import DiscoveryService
from jobhunter.sources.registry import get_sources
from jobhunter.storage.database import create_database
from jobhunter.storage.repository import JobRepository


@st.cache_resource
def _cached_repository(database_url: str | None) -> JobRepository:
    return JobRepository(create_database(database_url))


def get_repository() -> JobRepository:
    return _cached_repository(os.getenv("DATABASE_URL"))


def render_live_jobs():
    st.title("Live Job Discovery")
    st.caption("Discover, explore and manage real job opportunities.")

    repository = get_repository()
    sources = get_sources()

    with st.expander("Discovery settings", expanded=True):
        selected = st.multiselect(
            "Job sources",
            options=list(sources),
            default=list(sources),
        )

        if st.button(
            "Discover jobs",
            type="primary",
            disabled=not selected,
        ):
            with st.spinner("Retrieving vacancies..."):
                result = DiscoveryService(
                    sources=[sources[name] for name in selected],
                    repository=repository,
                ).run()

            st.session_state["discovery_result"] = result

        result = st.session_state.get("discovery_result")

        if result is not None:
            c1, c2, c3 = st.columns(3)
            c1.metric("Discovered", result.discovered)
            c2.metric("New jobs", result.saved)
            c3.metric("Duplicates", result.duplicates)

            for source, error in result.errors.items():
                st.warning(f"{source}: {error}")

    jobs = repository.list_jobs()
    counts = Counter(job.source for job in jobs)

    c1, c2, c3 = st.columns(3)
    c1.metric("Stored vacancies", len(jobs))
    c2.metric("Stellenticket", counts["stellenticket-tu-berlin"])
    c3.metric("Arbeitnow", counts["arbeitnow"])

    st.divider()
    st.subheader("Vacancy explorer")

    c1, c2 = st.columns(2)

    with c1:
        query = st.text_input(
            "Search keywords",
            placeholder="Python, AI, Research Engineer...",
        )

    with c2:
        source_filter = st.selectbox(
            "Source",
            ["All sources", *sorted(counts)],
        )

    location = st.text_input(
        "Location",
        placeholder="Berlin, Germany...",
    )

    remote_only = st.checkbox("Explicitly remote jobs only")

    filtered = []

    for job in jobs:
        searchable = " ".join(
            [
                job.title,
                job.organization,
                job.location or "",
                job.description,
            ]
        ).casefold()

        if query.casefold() not in searchable:
            continue

        if location.casefold() not in (job.location or "").casefold():
            continue

        if source_filter != "All sources" and job.source != source_filter:
            continue

        if remote_only and job.work_mode.value != "remote":
            continue

        filtered.append(job)

    st.caption(f"{len(filtered)} matching vacancies")

    if not filtered:
        st.info("No matching vacancies. Run discovery or adjust filters.")
        return

    page_size = 20
    page_count = (len(filtered) + page_size - 1) // page_size

    page = st.number_input(
        "Page",
        min_value=1,
        max_value=page_count,
        value=1,
        key=f"page_{query}_{location}_{source_filter}_{remote_only}_{page_count}",
    )

    start = (page - 1) * page_size

    for job in filtered[start : start + page_size]:
        with st.container(border=True):
            st.subheader(job.title)
            st.write(job.organization)

            st.caption(
                f"{job.location or 'Location unknown'} | {job.work_mode.value} | {job.source}"
            )

            if job.published_date:
                st.caption(f"Published: {job.published_date}")

            with st.expander("Job description"):
                st.text(job.description or "Description unavailable")

            st.link_button(
                "View original vacancy",
                str(job.url),
            )
