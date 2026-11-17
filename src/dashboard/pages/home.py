import streamlit as st

st.title("Welcome to the Dashboard")

# Using a custom CSS class defined in styles.css
st.markdown("""
    <div class="custom-card">
        <h3>Getting Started</h3>
        <p>Use the sidebar navigation to explore analytics or adjust your workspace settings.</p>
    </div>
""", unsafe_allow_html=True)

if st.button("Trigger Action"):
    st.success("Styled button clicked!")