import plotly.express as px
import streamlit as st

import plotly.express as px
import streamlit as st

from utils.filters import apply_sidebar_filters
from utils.page_helpers import (
    prepare_data,
    stop_if_empty,
)
from utils.styling import apply_dashboard_style


apply_dashboard_style()

st.title("Income vs Credit Analysis")

st.caption(
    "Analyze the relationship between applicant income, "
    "credit amount and observed default outcomes."
)


# Load cleaned data with calculated fields
df = prepare_data()


# Apply sidebar filters
filtered_df = apply_sidebar_filters(
    df,
    include_financial_filters=False,
)


# Stop if no rows remain after filtering
stop_if_empty(filtered_df)


# Remove records with missing required values
scatter_df = (
    filtered_df
    .dropna(
        subset=[
            "AMT_INCOME_TOTAL",
            "AMT_CREDIT",
            "Target_Label",
        ]
    )
    .copy()
)


# Stop if all valid scatter records were removed
stop_if_empty(scatter_df)
# Remove records with missing Income or Credit
scatter_df = filtered_df.dropna(
    subset=[
        "AMT_INCOME_TOTAL",
        "AMT_CREDIT",
        "Target_Label",
    ]
).copy()


# Select up to 10,000 records for chart performance
sample_size = min(
    10000,
    len(scatter_df),
)

if sample_size > 0:
    scatter_sample = scatter_df.sample(
        n=sample_size,
        random_state=42,
    )

    # Create Income vs Credit scatter plot
    fig = px.scatter(
        scatter_sample,
        x="AMT_INCOME_TOTAL",
        y="AMT_CREDIT",
        color="Target_Label",
        hover_data=[
            "SK_ID_CURR",
            "Credit_Income_Ratio",
        ],
        title="Income vs Credit Amount",
        labels={
            "AMT_INCOME_TOTAL": "Applicant Income",
            "AMT_CREDIT": "Credit Amount",
            "Target_Label": "Observed Outcome",
            "SK_ID_CURR": "Customer ID",
            "Credit_Income_Ratio": (
                "Credit-to-Income Ratio"
            ),
        },
        color_discrete_map={
            "Non-Default": "#2F75B5",
            "Default": "#D64550",
        },
        opacity=0.65,
    )

    # Improve layout
    fig.update_layout(
        xaxis_title="Applicant Income",
        yaxis_title="Credit Amount",
        legend_title="Observed Outcome",
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=20,
        ),
    )

    # Display the chart
    st.plotly_chart(
        fig,
        use_container_width=True,
    )

else:
    st.warning(
        "No valid Income and Credit records are "
        "available for the selected filters."
    )