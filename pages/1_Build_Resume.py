import streamlit as st
from resume_builder import show_resume_builder

st.set_page_config(
    page_title="Build Resume | CareerLens AI",
    page_icon=":material/edit_document:",
    layout="wide"
)

from core.ui_components import inject_css, sidebar_branding

inject_css()
sidebar_branding()

show_resume_builder()