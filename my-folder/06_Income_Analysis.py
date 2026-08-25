import streamlit as st

from utils.charts import risk_bar
from utils.filters import apply_sidebar_filters
from utils.kpis import grouped_default_rate
from utils.page_helpers import (
    prepare_data,
    stop_if_empty,
)
from utils.styling import apply_dashboard_style


apply_dashboard_style()

st.title("Income Analysis")

st.caption(
    "Analyze applicant income distribution and "
    "observed default rates by income group."
)


# Load and prepare data
df = prepare_data()

filtered_df = apply_sidebar_filters(
    df,
    include_financial_filters=False,
)

stop_if_empty(filtered_df)


# Remove records where Income Group is missing
income_df = filtered_df.dropna(
    subset=["Income_Group"]
).copy()

stop_if_empty(income_df)


# Calculate default rate by income group
income_group_risk = grouped_default_rate(
    income_df,
    "Income_Group",
)


# Create default-rate chart
income_risk_figure = risk_bar(
    income_group_risk,
    "Income_Group",
    "Default Rate by Income Group",
)


# Display chart
st.plotly_chart(
    income_risk_figure,
    use_container_width=True,
)


# Display summary table
income_group_table = income_group_risk.rename(
    columns={
        "Income_Group": "Income Group",
        "Applications": "Total Applications",
        "Defaults": "Default Customers",
        "Default_Rate": "Default Rate (%)",
        "Average_Income": "Average Income",
        "Average_Credit": "Average Credit",
        "Average_Annuity": "Average Annuity",
    }
)

round_columns = [
    "Default Rate (%)",
    "Average Income",
    "Average Credit",
    "Average Annuity",
]

for column in round_columns:
    if column in income_group_table.columns:
        income_group_table[column] = (
            income_group_table[column]
            .round(2)
        )

st.dataframe(
    income_group_table,
    use_container_width=True,
)