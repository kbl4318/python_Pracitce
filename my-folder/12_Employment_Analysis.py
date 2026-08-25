import streamlit as st

from utils.filters import apply_sidebar_filters
from utils.page_helpers import (
    prepare_data,
    stop_if_empty,
)
from utils.styling import apply_dashboard_style


apply_dashboard_style()

st.title("Employment Analysis")

st.caption(
    "Analyze employment history, applicant occupation, "
    "income type and observed default outcomes."
)


# Load cleaned data and calculated features
df = prepare_data()


# Apply dashboard filters
filtered_df = apply_sidebar_filters(
    df,
    include_financial_filters=False,
)

stop_if_empty(filtered_df)


# Remove applicants without valid employment duration
employment_df = filtered_df.dropna(
    subset=["Employment_Years"]
).copy()

stop_if_empty(employment_df)