import streamlit as st
from resume_builder import show_resume_builder

st.set_page_config(
    page_title="Build Resume | CareerLens AI",
    page_icon="📄",
    layout="wide"
)

show_resume_builder()