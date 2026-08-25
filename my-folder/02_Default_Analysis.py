import streamlit as st

from utils.charts import (
    risk_bar,
    target_donut,
)
from utils.filters import apply_sidebar_filters
from utils.kpis import grouped_default_rate
from utils.page_helpers import (
    prepare_data,
    stop_if_empty,
)
from utils.styling import apply_dashboard_style


# ---------------------------------------------------------
# Page setup
# ---------------------------------------------------------

apply_dashboard_style()

st.title("Default Analysis")

st.caption(
    "Analyze TARGET distribution and default rates "
    "across major applicant segments."
)


# ---------------------------------------------------------
# Load and filter data
# ---------------------------------------------------------

df = prepare_data()

filtered_df = apply_sidebar_filters(
    df,
    include_financial_filters=False,
)

stop_if_empty(filtered_df)


# ---------------------------------------------------------
# KPI calculations
# ---------------------------------------------------------

applications = len(filtered_df)

defaults = int(
    filtered_df["TARGET"].eq(1).sum()
)

non_defaults = int(
    filtered_df["TARGET"].eq(0).sum()
)

default_rate = (
    defaults / applications * 100
    if applications > 0
    else 0
)

non_default_rate = (
    non_defaults / applications * 100
    if applications > 0
    else 0
)


# ---------------------------------------------------------
# KPI cards
# ---------------------------------------------------------

cards = st.columns(4)

cards[0].metric(
    label="Non-Default Customers",
    value=f"{non_defaults:,}",
)

cards[1].metric(
    label="Default Customers",
    value=f"{defaults:,}",
)

cards[2].metric(
    label="Default Rate",
    value=f"{default_rate:.2f}%",
)

cards[3].metric(
    label="Non-Default Rate",
    value=f"{non_default_rate:.2f}%",
)


# ---------------------------------------------------------
# Overall TARGET distribution
# ---------------------------------------------------------

st.subheader("Overall Default Distribution")

overall_figure = target_donut(
    filtered_df
)

st.plotly_chart(
    overall_figure,
    use_container_width=True,
)


# ---------------------------------------------------------
# Default rate by applicant segment
# ---------------------------------------------------------

st.subheader("Default Rate by Applicant Segment")


# Gender analysis
gender_summary = grouped_default_rate(
    filtered_df,
    "CODE_GENDER",
)

gender_figure = risk_bar(
    gender_summary,
    "CODE_GENDER",
    "Default Rate by Gender",
)


# Income type analysis
income_type_summary = grouped_default_rate(
    filtered_df,
    "NAME_INCOME_TYPE",
)

income_type_figure = risk_bar(
    income_type_summary,
    "NAME_INCOME_TYPE",
    "Default Rate by Income Type",
)


# Display gender and income type charts
row1_col1, row1_col2 = st.columns(2)

row1_col1.plotly_chart(
    gender_figure,
    use_container_width=True,
)

row1_col2.plotly_chart(
    income_type_figure,
    use_container_width=True,
)


# Education analysis
education_summary = grouped_default_rate(
    filtered_df,
    "NAME_EDUCATION_TYPE",
)

education_figure = risk_bar(
    education_summary,
    "NAME_EDUCATION_TYPE",
    "Default Rate by Education",
)


# Contract type analysis
contract_summary = grouped_default_rate(
    filtered_df,
    "NAME_CONTRACT_TYPE",
)

contract_figure = risk_bar(
    contract_summary,
    "NAME_CONTRACT_TYPE",
    "Default Rate by Contract Type",
)


# Display education and contract charts
row2_col1, row2_col2 = st.columns(2)

row2_col1.plotly_chart(
    education_figure,
    use_container_width=True,
)

row2_col2.plotly_chart(
    contract_figure,
    use_container_width=True,
)


# ---------------------------------------------------------
# Segment comparison table
# ---------------------------------------------------------

st.subheader("Segment Comparison Table")

dimension_mapping = {
    "Gender": "CODE_GENDER",
    "Income Type": "NAME_INCOME_TYPE",
    "Education": "NAME_EDUCATION_TYPE",
    "Contract Type": "NAME_CONTRACT_TYPE",
}

selected_dimension = st.selectbox(
    label="Select a comparison dimension",
    options=list(dimension_mapping.keys()),
)

selected_column = dimension_mapping[
    selected_dimension
]

comparison_table = grouped_default_rate(
    filtered_df,
    selected_column,
)


# Rename columns for business users
comparison_table = comparison_table.rename(
    columns={
        selected_column: selected_dimension,
        "Applications": "Total Applications",
        "Defaults": "Default Customers",
        "Default_Rate": "Default Rate (%)",
        "Average_Income": "Average Income",
        "Average_Credit": "Average Credit",
        "Average_Annuity": "Average Annuity",
    }
)


# Round available numerical columns
round_columns = [
    "Default Rate (%)",
    "Average Income",
    "Average Credit",
    "Average Annuity",
]

for column in round_columns:
    if column in comparison_table.columns:
        comparison_table[column] = (
            comparison_table[column]
            .round(2)
        )


# Sort by default rate
if "Default Rate (%)" in comparison_table.columns:
    comparison_table = (
        comparison_table.sort_values(
            "Default Rate (%)",
            ascending=False,
        )
    )


st.dataframe(
    comparison_table,
    use_container_width=True,
    hide_index=True,
)


# ---------------------------------------------------------
# Methodology explanation
# ---------------------------------------------------------

with st.expander(
    "How is the Default Rate calculated?"
):
    st.markdown(
        """
        **Default Rate (%)**

        Default Customers divided by Total Applications,
        multiplied by 100.

        - `TARGET = 0`: Non-default customer
        - `TARGET = 1`: Customer with payment difficulty

        Because TARGET contains zero and one, the mean
        TARGET value for a group is its observed default
        rate.
        """
    )