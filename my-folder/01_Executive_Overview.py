import streamlit as st

from utils.charts import (
    amount_histogram,
    risk_bar,
    target_donut,
)
from utils.filters import apply_sidebar_filters
from utils.kpis import (
    calculate_main_kpis,
    format_amount,
    grouped_default_rate,
)
from utils.page_helpers import (
    display_dataframe_download,
    prepare_data,
    stop_if_empty,
)
from utils.styling import apply_dashboard_style


apply_dashboard_style()

st.title("Executive Overview")
st.caption(
    "Overall view of applicant volume, "
    "credit exposure and observed default outcomes."
)

df = prepare_data()

filtered_df = apply_sidebar_filters(
    df,
    include_financial_filters=True
)

stop_if_empty(filtered_df)

kpis = calculate_main_kpis(filtered_df)

row1 = st.columns(4)

row1[0].metric(
    "Applications",
    f"{kpis['applications']:,}"
)

row1[1].metric(
    "Default Customers",
    f"{kpis['defaults']:,}"
)

row1[2].metric(
    "Non-Default Customers",
    f"{kpis['non_defaults']:,}"
)

row1[3].metric(
    "Default Rate",
    f"{kpis['default_rate']:.2f}%"
)

row2 = st.columns(4)

row2[0].metric(
    "Total Credit",
    format_amount(kpis["total_credit"])
)

row2[1].metric(
    "Average Credit",
    format_amount(kpis["average_credit"])
)

row2[2].metric(
    "Average Income",
    format_amount(kpis["average_income"])
)

row2[3].metric(
    "Average Annuity",
    format_amount(kpis["average_annuity"])
)

left, right = st.columns(2)

with left:
    st.plotly_chart(
        target_donut(filtered_df),
        use_container_width=True
    )

with right:
    gender_summary = grouped_default_rate(
        filtered_df,
        "CODE_GENDER"
    )

    st.plotly_chart(
        risk_bar(
            gender_summary,
            "CODE_GENDER",
            "Default Rate by Gender"
        ),
        use_container_width=True
    )

left, right = st.columns(2)

with left:
    st.plotly_chart(
        amount_histogram(
            filtered_df,
            "AMT_INCOME_TOTAL",
            "Income Distribution",
            "Income"
        ),
        use_container_width=True
    )

with right:
    st.plotly_chart(
        amount_histogram(
            filtered_df,
            "AMT_CREDIT",
            "Credit Amount Distribution",
            "Credit Amount"
        ),
        use_container_width=True
    )

detail_columns = [
    "SK_ID_CURR",
    "Target_Label",
    "Age",
    "CODE_GENDER",
    "NAME_INCOME_TYPE",
    "NAME_EDUCATION_TYPE",
    "AMT_INCOME_TOTAL",
    "AMT_CREDIT",
    "AMT_ANNUITY",
    "Credit_Income_Ratio",
    "Average_External_Score",
]

available_columns = [
    column
    for column in detail_columns
    if column in filtered_df.columns
]

st.subheader("Applicant Details")

display_dataframe_download(
    filtered_df[available_columns],
    "executive_overview_applicants.csv",
    "Download Filtered Applicants"
)