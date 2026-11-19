import streamlit as st
from sqlalchemy import inspect
import pandas as pd
from src.app.services import search_items


@st.fragment
def product_search():
    query = st.text_input("Buscar Referencia", type="search", live=True)

    matches = search_items(query = query, limit = 10)
    matches = [
        {c.key : getattr(obj, c.key)
        for c in inspect(obj).mapper.column_attrs
         }
        for obj in matches]

    if matches:
        df = st.dataframe(
            matches,
            hide_index = True,
            on_select = "rerun",
            selection_mode="single-row"
            )

        selected = df.selection.rows
        if selected:
            print(selected)
            st.write(matches[selected[0]])


product_search()