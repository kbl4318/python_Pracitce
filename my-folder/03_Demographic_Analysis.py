import pandas as pd
import plotly.express as px
import streamlit as st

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

st.title("Customer Demographic Analysis")

st.caption(
    "Understand the demographic composition of applicants "
    "and compare observed default rates across broad groups."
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
# Validate required columns
# ---------------------------------------------------------

required_columns = [
    "SK_ID_CURR",
    "TARGET",
    "Age",
    "Age_Group",
    "CODE_GENDER",
    "CNT_CHILDREN",
    "CNT_FAM_MEMBERS",
    "NAME_FAMILY_STATUS",
    "NAME_EDUCATION_TYPE",
    "NAME_HOUSING_TYPE",
]

missing_columns = [
    column
    for column in required_columns
    if column not in filtered_df.columns
]

if missing_columns:
    st.error(
        "The following required columns are missing: "
        + ", ".join(missing_columns)
    )
    st.stop()


# ---------------------------------------------------------
# Prepare demographic fields
# ---------------------------------------------------------

demographic_df = filtered_df.copy()

text_columns = [
    "CODE_GENDER",
    "NAME_FAMILY_STATUS",
    "NAME_EDUCATION_TYPE",
    "NAME_HOUSING_TYPE",
]

for column in text_columns:
    demographic_df[column] = (
        demographic_df[column]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )

demographic_df["Age_Group_Label"] = (
    demographic_df["Age_Group"]
    .astype("string")
    .fillna("Unknown")
)

demographic_df["CNT_CHILDREN"] = pd.to_numeric(
    demographic_df["CNT_CHILDREN"],
    errors="coerce",
)

demographic_df["CNT_FAM_MEMBERS"] = pd.to_numeric(
    demographic_df["CNT_FAM_MEMBERS"],
    errors="coerce",
)


# ---------------------------------------------------------
# KPI calculations
# ---------------------------------------------------------

total_customers = int(
    demographic_df["SK_ID_CURR"].nunique()
)

average_age = demographic_df["Age"].mean()

average_family_size = (
    demographic_df["CNT_FAM_MEMBERS"]
    .mean()
)

customers_with_children = int(
    demographic_df.loc[
        demographic_df["CNT_CHILDREN"].gt(0),
        "SK_ID_CURR",
    ].nunique()
)

customers_without_children = int(
    demographic_df.loc[
        demographic_df["CNT_CHILDREN"].eq(0),
        "SK_ID_CURR",
    ].nunique()
)


# Calculate family-status default rate
family_status_risk = grouped_default_rate(
    demographic_df,
    "NAME_FAMILY_STATUS",
)

highest_risk_family_status = highest_risk_group(
    family_status_risk,
    "NAME_FAMILY_STATUS",
    minimum_applications=30,
)


# ---------------------------------------------------------
# KPI cards
# ---------------------------------------------------------

kpi_row_1 = st.columns(4)

kpi_row_1[0].metric(
    label="Total Customers",
    value=f"{total_customers:,}",
)

kpi_row_1[1].metric(
    label="Average Age",
    value=(
        f"{average_age:.1f} years"
        if pd.notna(average_age)
        else "N/A"
    ),
)

kpi_row_1[2].metric(
    label="Average Family Size",
    value=(
        f"{average_family_size:.1f}"
        if pd.notna(average_family_size)
        else "N/A"
    ),
)

kpi_row_1[3].metric(
    label="Highest Observed Family-Status Rate",
    value=str(highest_risk_family_status),
)


kpi_row_2 = st.columns(2)

kpi_row_2[0].metric(
    label="Customers with Children",
    value=f"{customers_with_children:,}",
)

kpi_row_2[1].metric(
    label="Customers without Children",
    value=f"{customers_without_children:,}",
)


# ---------------------------------------------------------
# Reusable chart functions for this page
# ---------------------------------------------------------

def create_count_chart(
    data: pd.DataFrame,
    column: str,
    title: str,
    x_label: str,
):
    summary = (
        data.groupby(
            column,
            dropna=False,
            observed=True,
        )
        .agg(
            Applications=(
                "SK_ID_CURR",
                "nunique",
            )
        )
        .reset_index()
    )

    summary = summary.sort_values(
        "Applications",
        ascending=False,
    )

    figure = px.bar(
        summary,
        x=column,
        y="Applications",
        text="Applications",
        title=title,
        labels={
            column: x_label,
            "Applications": "Applications",
        },
        color_discrete_sequence=[
            "#2F75B5"
        ],
    )

    figure.update_traces(
        textposition="outside",
    )

    figure.update_layout(
        showlegend=False,
        xaxis_title=x_label,
        yaxis_title="Applications",
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=20,
        ),
    )

    return figure


def create_default_rate_chart(
    data: pd.DataFrame,
    column: str,
    title: str,
    category_label: str,
    top_n=None,
):
    summary = grouped_default_rate(
        data,
        column,
    )

    if top_n is not None:
        summary = (
            summary
            .sort_values(
                "Applications",
                ascending=False,
            )
            .head(top_n)
        )

    summary = summary.sort_values(
        "Default_Rate",
        ascending=True,
    )

    figure = px.bar(
        summary,
        x="Default_Rate",
        y=column,
        orientation="h",
        text="Default_Rate",
        title=title,
        labels={
            "Default_Rate": "Default Rate (%)",
            column: category_label,
        },
        color_discrete_sequence=[
            "#D64550"
        ],
    )

    figure.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside",
    )

    figure.update_layout(
        showlegend=False,
        xaxis_title="Default Rate (%)",
        yaxis_title=category_label,
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=20,
        ),
    )

    return figure


# ---------------------------------------------------------
# Gender analysis
# ---------------------------------------------------------

st.subheader("Applications and Default Rate by Gender")

gender_count_figure = create_count_chart(
    demographic_df,
)