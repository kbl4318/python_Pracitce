import plotly.express as px
import streamlit as st

from utils.filters import apply_sidebar_filters
from utils.page_helpers import (
    prepare_data,
    stop_if_empty,
)
from utils.styling import apply_dashboard_style


apply_dashboard_style()

st.title("Gender Analysis")

st.caption(
    "Compare application volume and observed "
    "default rates across gender categories."
)

df = prepare_data()

filtered_df = apply_sidebar_filters(
    df,
    include_financial_filters=False,
)

stop_if_empty(filtered_df)