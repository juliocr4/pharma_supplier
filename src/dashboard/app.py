import streamlit as st
from utils.style_loader import load_css

# 1. Page configuration must be the first Streamlit command
st.set_page_config(
    page_title="Multi-Page Pro App",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Load global custom CSS across all pages
load_css("src/dashboard/assets/style.css")

# 3. Define pages
home_page = st.Page("pages/home.py", title="Home", icon=":material/home:", default=True)
query_page = st.Page("pages/search.py", title="Analytics", icon=":material/bar_chart:")

# 4. Initialize navigation
pg = st.navigation({
    "Main": [home_page, query_page],
})

# 5. Shared sidebar elements
with st.sidebar:
    st.caption("v1.0.0 • Built with Streamlit")

# 6. Run the selected page
pg.run()