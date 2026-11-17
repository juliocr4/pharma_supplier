import streamlit as st
from pathlib import Path

def load_css(file_path: str = "assets/styles.css"):
    css_file = Path(file_path)
    if css_file.exists():
        with open(css_file, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        st.warning(f"CSS file not found: {file_path}")