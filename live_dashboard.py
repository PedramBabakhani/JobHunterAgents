"""Standalone live discovery dashboard."""

import streamlit as st

from jobhunter.dashboard.live_jobs import render_live_jobs

st.set_page_config(
    page_title="JobHunterAgents",
    page_icon="target",
    layout="wide",
)

render_live_jobs()
