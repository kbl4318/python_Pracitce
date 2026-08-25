import plotly.express as px
import streamlit as st

from utils.data_loader import load_data
from utils.styling import apply_dashboard_style


apply_dashboard_style()

st.title("Missing Value Analysis")

st.caption(
    "Review missing-data volume and percentage "
    "in the original application dataset."
)


# Use the raw dataset for missing-value analysis
filtered_df = load_data()