import streamlit as st
import pandas as pd
import numpy as np

st.title("Search")

chart_data = pd.DataFrame(np.random.randn(20, 3), columns=["Sales", "Traffic", "Conversions"])
st.line_chart(chart_data)