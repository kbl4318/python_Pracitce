import streamlit as st

from utils.page_helpers import prepare_data
from utils.styling import apply_dashboard_style


st.set_page_config(
    page_title="Home Credit Risk Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_dashboard_style()

st.title("Home Credit Default Risk Analytics")

st.markdown(
    """
    Analyze applicant characteristics, credit exposure,
    affordability indicators, external credit scores,
    data quality and observed repayment outcomes.
    """
)

df = prepare_data()

applications = len(df)
defaults = int(
    df["TARGET"].eq(1).sum()
)
non_defaults = int(
    df["TARGET"].eq(0).sum()
)

default_rate = (
    defaults / applications * 100
    if applications
    else 0
)

cards = st.columns(4)

cards[0].metric(
    "Applications",
    f"{applications:,}"
)

cards[1].metric(
    "Default Customers",
    f"{defaults:,}"
)

cards[2].metric(
    "Non-Default Customers",
    f"{non_defaults:,}"
)

cards[3].metric(
    "Observed Default Rate",
    f"{default_rate:.2f}%"
)

st.info(
    "Select a dashboard page from the sidebar. "
    "Start with Executive Overview."
)

st.subheader("Dataset Preview")

st.dataframe(
    df.head(50),
    use_container_width=True,
    hide_index=True,
)