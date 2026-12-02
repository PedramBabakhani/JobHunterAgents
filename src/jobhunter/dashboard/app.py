"""Initial dashboard; no external services or fabricated job records."""

import streamlit as st

from jobhunter.settings import SearchSettings


def render() -> None:
    st.set_page_config(page_title="JobHunterAgents", page_icon="🎯", layout="wide")
    settings = SearchSettings()
    st.sidebar.title("JobHunterAgents")
    page = st.sidebar.radio(
        "Workspace",
        ["Overview", "Academic jobs", "Industry jobs", "Agents", "Applications", "Settings"],
    )
    st.sidebar.divider()
    st.sidebar.caption("v0.1.0 · Local starter")
    if page == "Overview":
        st.title("Career intelligence workspace")
        st.caption("Berlin · Remote from Germany · Academic and industry opportunities")
        st.info("Starter dashboard: live discovery and persistence are not connected yet.")
        for column, label in zip(
            st.columns(4),
            ["Discovered jobs", "Strong matches", "Applications", "Interviews"],
        ):
            column.metric(label, 0)
        st.divider()
        left, right = st.columns(2)
        with left:
            st.subheader("Academic & research")
            st.write("Universities, research institutes, doctoral and research engineering roles.")
        with right:
            st.subheader("Industry")
            st.write("AI, ML, data, software, IoT and engineering roles across seniority levels.")
    elif page == "Settings":
        st.title("Search preferences")
        st.write("Location:", settings.location)
        st.write("Remote:", settings.remote)
        st.write("Sectors:", ", ".join(settings.sectors))
        st.write("Seniority:", ", ".join(settings.seniority))
        st.write("Languages:", ", ".join(settings.languages))
        st.caption("Read-only defaults in this release.")
    else:
        st.title(page)
        st.info("This module is planned but not implemented yet.")
