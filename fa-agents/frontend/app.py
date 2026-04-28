"""FA Agents Streamlit Web Interface."""

import streamlit as st

from components.task_form import render_task_form
from components.status_view import render_status_view
from components.report_view import render_report_view

st.set_page_config(
    page_title="FA Agents 投研平台",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main > div {
        padding-top: 2rem;
    }
    .stButton > button {
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

st.sidebar.title("📊 FA Agents")
st.sidebar.markdown("AI 驱动的投研分析平台")
st.sidebar.divider()

# Navigation
pages = {
    "发起投研": render_task_form,
    "任务状态": render_status_view,
    "查看报告": render_report_view,
}

# Check for navigation override from session state
nav_page = st.session_state.get("nav_page")
if nav_page in pages:
    default_index = list(pages.keys()).index(nav_page)
    del st.session_state["nav_page"]
else:
    default_index = 0

page = st.sidebar.radio("导航", list(pages.keys()), index=default_index)
st.sidebar.divider()
st.sidebar.caption("v1.0 | FA Agents")

# Render selected page
pages[page]()
