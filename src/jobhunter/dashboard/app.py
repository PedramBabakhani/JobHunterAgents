"""Main JobHunterAgents dashboard."""

from collections import Counter

import streamlit as st

from jobhunter.dashboard.live_jobs import get_repository, render_live_jobs
from jobhunter.settings import SearchSettings
from jobhunter.sources.registry import get_sources


def render_overview() -> None:
    repository = get_repository()
    jobs = repository.list_jobs()

    counts = Counter(job.source for job in jobs)

    st.title("Career Intelligence Workspace")
    st.caption("Berlin | Remote from Germany | Academic and Industry")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Discovered jobs", len(jobs))
    c2.metric("Organizations", len({job.organization for job in jobs}))
    c3.metric(
        "Remote jobs",
        sum(job.work_mode.value == "remote" for job in jobs),
    )
    c4.metric("Available sources", len(get_sources()))

    st.divider()

    if jobs:
        st.subheader("Vacancies by source")
        st.bar_chart(dict(counts))

        st.subheader("Recently discovered vacancies")

        recent_jobs = sorted(
            jobs,
            key=lambda job: job.discovered_at,
            reverse=True,
        )[:10]

        for job in recent_jobs:
            with st.container(border=True):
                st.markdown(f"**{job.title}**")
                st.write(job.organization)
                st.caption(f"{job.location or 'Location unknown'} | {job.source}")
                st.link_button("View vacancy", str(job.url))

    else:
        st.info("No vacancies stored yet. Open Live Discovery to get started.")


def render_sources() -> None:
    st.title("Source Management")
    st.caption("Manage and monitor supported job discovery platforms.")

    st.subheader("Implemented integrations")

    for label, source in get_sources().items():
        with st.container(border=True):
            st.subheader(label)
            st.caption(f"Adapter: {source.name}")
            st.success("Available")

    st.divider()
    st.subheader("Planned integrations")

    planned = {
        "LinkedIn": "Job alert imports",
        "StepStone": "Job alert imports",
        "Indeed": "Job alert imports",
        "Jobicy": "Remote job API",
        "Greenhouse": "Employer job board API",
        "Lever": "Employer job board API",
        "Ashby": "Employer job board API",
        "Personio": "Employer career feeds",
        "EURAXESS": "Academic opportunities",
        "Fraunhofer": "Research opportunities",
        "DFKI": "AI research opportunities",
        "Arbeitsagentur": "German employment portal",
    }

    for name, method in planned.items():
        with st.container(border=True):
            st.markdown(f"**{name}**")
            st.caption(method)
            st.write("Status: Planned")


def render_settings() -> None:
    settings = SearchSettings()

    st.title("Search Preferences")

    st.write("Location:", settings.location)
    st.write("Remote:", settings.remote)
    st.write("Sectors:", ", ".join(settings.sectors))
    st.write("Seniority:", ", ".join(settings.seniority))
    st.write("Languages:", ", ".join(settings.languages))

    st.caption("Read-only defaults in this release.")


def render() -> None:
    st.set_page_config(
        page_title="JobHunterAgents",
        page_icon=":material/work:",
        layout="wide",
    )

    st.sidebar.title("JobHunterAgents")
    st.sidebar.caption("AI Career Intelligence Platform")

    page = st.sidebar.radio(
        "Workspace",
        [
            "Overview",
            "Live Discovery",
            "Academic Jobs",
            "Industry Jobs",
            "Source Management",
            "AI Agents",
            "Shortlist",
            "Applications",
            "Analytics",
            "Settings",
        ],
    )

    st.sidebar.divider()
    st.sidebar.caption("Version 0.2.0")
    st.sidebar.caption("Development release")

    if page == "Overview":
        render_overview()

    elif page == "Live Discovery":
        render_live_jobs()

    elif page == "Source Management":
        render_sources()

    elif page == "Settings":
        render_settings()

    else:
        st.title(page)
        st.info("This module is planned but not implemented yet.")
