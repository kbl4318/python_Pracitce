import plotly.express as px
import streamlit as st

from utils.charts import (
    amount_histogram,
    risk_bar,
)
from utils.filters import apply_sidebar_filters
from utils.kpis import (
    grouped_default_rate,
    highest_risk_group,
)
from utils.page_helpers import (
    prepare_data,
    stop_if_empty,
)
from utils.styling import apply_dashboard_style


# ---------------------------------------------------------
# Page setup
# ---------------------------------------------------------

apply_dashboard_style()

st.title("Age Analysis")

st.caption(
    "Analyze applicant age distribution and compare "
    "observed default rates across age groups."
)


# ---------------------------------------------------------
# Load, prepare, and filter data
# ---------------------------------------------------------

df = prepare_data()

filtered_df = apply_sidebar_filters(
    df,
    include_financial_filters=False,
)

stop_if_empty(filtered_df)


# Remove records where age is missing
age_df = filtered_df.dropna(
    subset=["Age"]
).copy()

stop_if_empty(age_df)


# ---------------------------------------------------------
# Age summary
# ---------------------------------------------------------

age_risk = grouped_default_rate(
    age_df,
    "Age_Group",
)

average_age = age_df["Age"].mean()
youngest_age = age_df["Age"].min()
oldest_age = age_df["Age"].max()

highest_risk_age_group = highest_risk_group(
    age_risk,
    "Age_Group",
    minimum_applications=30,
)


# ---------------------------------------------------------
# KPI cards
# ---------------------------------------------------------

cards = st.columns(4)

cards[0].metric(
    label="Average Age",
    value=f"{average_age:.1f} years",
)

cards[1].metric(
    label="Youngest Applicant",
    value=f"{youngest_age:.1f} years",
)

cards[2].metric(
    label="Oldest Applicant",
    value=f"{oldest_age:.1f} years",
)

cards[3].metric(
    label="Highest Risk Age Group",
    value=str(highest_risk_age_group),
)


# ---------------------------------------------------------
# Age distribution and age-group risk
# ---------------------------------------------------------

left_column, right_column = st.columns(2)

age_distribution_figure = amount_histogram(
    age_df,
    "Age",
    "Applicant Age Distribution",
    "Age",
    bins=30,
)

left_column.plotly_chart(
    age_distribution_figure,
    use_container_width=True,
)


age_risk_figure = risk_bar(
    age_risk,
    "Age_Group",
    "Default Rate by Age Group",
)

right_column.plotly_chart(
    age_risk_figure,
    use_container_width=True,
)


# ---------------------------------------------------------
# Applications by age group
# ---------------------------------------------------------

age_group_count = (
    age_df.groupby(
        "Age_Group",
        observed=True,
    )
    .agg(
        Applications=(
            "SK_ID_CURR",
            "count",
        )
    )
    .reset_index()
)

applications_figure = px.bar(
    age_group_count,
    x="Age_Group",
    y="Applications",
    text_auto=True,
    title="Applications by Age Group",
    labels={
        "Age_Group": "Age Group",
        "Applications": "Applications",
    },
    color_discrete_sequence=[
        "#2F75B5"
    ],
)

st.plotly_chart(
    applications_figure,
    use_container_width=True,
)


# ---------------------------------------------------------
# Average income and credit by age group
# ---------------------------------------------------------

age_financial_summary = (
    age_df.groupby(
        "Age_Group",
        observed=True,
    )
    .agg(
        Average_Income=(
            "AMT_INCOME_TOTAL",
            "mean",
        ),
        Average_Credit=(
            "AMT_CREDIT",
            "mean",
        ),
    )
    .reset_index()
)

income_figure = px.bar(
    age_financial_summary,
    x="Age_Group",
    y="Average_Income",
    text_auto=".3s",
    title="Average Income by Age Group",
    labels={
        "Age_Group": "Age Group",
        "Average_Income": "Average Income",
    },
    color_discrete_sequence=[
        "#00A6A6"
    ],
)

credit_figure = px.bar(
    age_financial_summary,
    x="Age_Group",
    y="Average_Credit",
    text_auto=".3s",
    title="Average Credit by Age Group",
    labels={
        "Age_Group": "Age Group",
        "Average_Credit": "Average Credit",
    },
    color_discrete_sequence=[
        "#5B9BD5"
    ],
)

left_column, right_column = st.columns(2)

left_column.plotly_chart(
    income_figure,
    use_container_width=True,
)

right_column.plotly_chart(
    credit_figure,
    use_container_width=True,
)


# ---------------------------------------------------------
# Detailed age-group comparison table
# ---------------------------------------------------------

st.subheader("Age Group Comparison")

comparison_table = age_risk.rename(
    columns={
        "Age_Group": "Age Group",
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
    if column in comparison_table.columns:
        comparison_table[column] = (
            comparison_table[column]
            .round(2)
        )

st.dataframe(
    comparison_table,
    use_container_width=True,
    hide_index=True,
)


# ---------------------------------------------------------
# Methodology note
# ---------------------------------------------------------

with st.expander(
    "How is Age calculated?"
):
    st.markdown(
        """
        The source dataset stores applicant age as a
        negative number of days in `DAYS_BIRTH`.

        The dashboard calculates age using:

        `Age = ABS(DAYS_BIRTH) / 365.25`

        The displayed default rate is the observed rate
        within each age group:

        `Default Customers / Total Applications × 100`
        """
    )