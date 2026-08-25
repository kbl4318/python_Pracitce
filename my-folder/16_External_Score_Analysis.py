import pandas as pd
import plotly.express as px
import streamlit as st

from utils.filters import apply_sidebar_filters
from utils.page_helpers import (
    prepare_data,
    stop_if_empty,
)
from utils.styling import apply_dashboard_style


# ---------------------------------------------------------
# Page setup
# ---------------------------------------------------------

apply_dashboard_style()

st.title("External Credit Score Analysis")

st.caption(
    "Analyze external credit-score availability, "
    "distribution, and relationship with observed outcomes."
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
# External-score columns
# ---------------------------------------------------------

score_columns = [
    "EXT_SOURCE_1",
    "EXT_SOURCE_2",
    "EXT_SOURCE_3",
]


# Confirm that all required score columns exist
missing_score_columns = [
    column
    for column in score_columns
    if column not in filtered_df.columns
]

if missing_score_columns:
    st.error(
        "The following external-score columns are missing: "
        + ", ".join(missing_score_columns)
    )
    st.stop()


# ---------------------------------------------------------
# Missing-score calculations
# ---------------------------------------------------------

# Records where at least one score is missing
records_with_any_missing_score = int(
    filtered_df[score_columns]
    .isna()
    .any(axis=1)
    .sum()
)


# Records where all three scores are missing
records_with_all_scores_missing = int(
    filtered_df[score_columns]
    .isna()
    .all(axis=1)
    .sum()
)


# Records where all three scores are available
records_with_complete_scores = int(
    filtered_df[score_columns]
    .notna()
    .all(axis=1)
    .sum()
)


# Records where at least one score is available
records_with_any_score = int(
    filtered_df[score_columns]
    .notna()
    .any(axis=1)
    .sum()
)


# ---------------------------------------------------------
# Average-score calculations
# ---------------------------------------------------------

average_score_1 = filtered_df[
    "EXT_SOURCE_1"
].mean()

average_score_2 = filtered_df[
    "EXT_SOURCE_2"
].mean()

average_score_3 = filtered_df[
    "EXT_SOURCE_3"
].mean()

average_combined_score = filtered_df[
    "Average_External_Score"
].mean()


# ---------------------------------------------------------
# KPI cards
# ---------------------------------------------------------

score_cards = st.columns(4)

score_cards[0].metric(
    label="Average EXT_SOURCE_1",
    value=(
        f"{average_score_1:.3f}"
        if pd.notna(average_score_1)
        else "N/A"
    ),
)

score_cards[1].metric(
    label="Average EXT_SOURCE_2",
    value=(
        f"{average_score_2:.3f}"
        if pd.notna(average_score_2)
        else "N/A"
    ),
)

score_cards[2].metric(
    label="Average EXT_SOURCE_3",
    value=(
        f"{average_score_3:.3f}"
        if pd.notna(average_score_3)
        else "N/A"
    ),
)

score_cards[3].metric(
    label="Average Combined Score",
    value=(
        f"{average_combined_score:.3f}"
        if pd.notna(average_combined_score)
        else "N/A"
    ),
)


missing_cards = st.columns(4)

missing_cards[0].metric(
    label="At Least One Score Available",
    value=f"{records_with_any_score:,}",
)

missing_cards[1].metric(
    label="All Three Scores Available",
    value=f"{records_with_complete_scores:,}",
)

missing_cards[2].metric(
    label="At Least One Score Missing",
    value=f"{records_with_any_missing_score:,}",
)

missing_cards[3].metric(
    label="All Three Scores Missing",
    value=f"{records_with_all_scores_missing:,}",
)


# ---------------------------------------------------------
# External-score distributions
# ---------------------------------------------------------

st.subheader("External Score Distributions")

score_1_figure = px.histogram(
    filtered_df,
    x="EXT_SOURCE_1",
    nbins=50,
    title="EXT_SOURCE_1 Distribution",
    labels={
        "EXT_SOURCE_1": "EXT_SOURCE_1",
    },
    color_discrete_sequence=[
        "#2F75B5"
    ],
)

score_2_figure = px.histogram(
    filtered_df,
    x="EXT_SOURCE_2",
    nbins=50,
    title="EXT_SOURCE_2 Distribution",
    labels={
        "EXT_SOURCE_2": "EXT_SOURCE_2",
    },
    color_discrete_sequence=[
        "#00A6A6"
    ],
)

score_3_figure = px.histogram(
    filtered_df,
    x="EXT_SOURCE_3",
    nbins=50,
    title="EXT_SOURCE_3 Distribution",
    labels={
        "EXT_SOURCE_3": "EXT_SOURCE_3",
    },
    color_discrete_sequence=[
        "#5B9BD5"
    ],
)

combined_score_figure = px.histogram(
    filtered_df,
    x="Average_External_Score",
    nbins=50,
    title="Average External Score Distribution",
    labels={
        "Average_External_Score": (
            "Average External Score"
        ),
    },
    color_discrete_sequence=[
        "#7030A0"
    ],
)


row1_col1, row1_col2 = st.columns(2)

row1_col1.plotly_chart(
    score_1_figure,
    use_container_width=True,
)

row1_col2.plotly_chart(
    score_2_figure,
    use_container_width=True,
)


row2_col1, row2_col2 = st.columns(2)

row2_col1.plotly_chart(
    score_3_figure,
    use_container_width=True,
)

row2_col2.plotly_chart(
    combined_score_figure,
    use_container_width=True,
)


# ---------------------------------------------------------
# External scores by observed outcome
# ---------------------------------------------------------

st.subheader("External Scores by Observed Outcome")

outcome_score_df = filtered_df.dropna(
    subset=[
        "Target_Label",
        "Average_External_Score",
    ]
).copy()

if not outcome_score_df.empty:
    outcome_box_figure = px.box(
        outcome_score_df,
        x="Target_Label",
        y="Average_External_Score",
        color="Target_Label",
        title="Average External Score by Outcome",
        labels={
            "Target_Label": "Observed Outcome",
            "Average_External_Score": (
                "Average External Score"
            ),
        },
        color_discrete_map={
            "Non-Default": "#2F75B5",
            "Default": "#D64550",
        },
        points=False,
    )

    st.plotly_chart(
        outcome_box_figure,
        use_container_width=True,
    )

else:
    st.info(
        "No valid external-score records are available "
        "for the selected filters."
    )


# ---------------------------------------------------------
# Score relationship scatter plots
# ---------------------------------------------------------

st.subheader("Relationships Between External Scores")

score_1_2_df = filtered_df.dropna(
    subset=[
        "EXT_SOURCE_1",
        "EXT_SOURCE_2",
        "Target_Label",
    ]
).copy()

score_2_3_df = filtered_df.dropna(
    subset=[
        "EXT_SOURCE_2",
        "EXT_SOURCE_3",
        "Target_Label",
    ]
).copy()


if len(score_1_2_df) > 10000:
    score_1_2_df = score_1_2_df.sample(
        n=10000,
        random_state=42,
    )

if len(score_2_3_df) > 10000:
    score_2_3_df = score_2_3_df.sample(
        n=10000,
        random_state=42,
    )


scatter_columns = st.columns(2)

if not score_1_2_df.empty:
    score_1_2_figure = px.scatter(
        score_1_2_df,
        x="EXT_SOURCE_1",
        y="EXT_SOURCE_2",
        color="Target_Label",
        hover_data=[
            "SK_ID_CURR",
        ],
        title="EXT_SOURCE_1 vs EXT_SOURCE_2",
        labels={
            "Target_Label": "Observed Outcome",
        },
        color_discrete_map={
            "Non-Default": "#2F75B5",
            "Default": "#D64550",
        },
        opacity=0.60,
    )

    scatter_columns[0].plotly_chart(
        score_1_2_figure,
        use_container_width=True,
    )

else:
    scatter_columns[0].info(
        "No valid EXT_SOURCE_1 and EXT_SOURCE_2 "
        "records are available."
    )

score_2_3_df = filtered_df.dropna(
    subset=[
        "EXT_SOURCE_2",
        "EXT_SOURCE_3",
        "Target_Label",
    ]
).copy()


# Limit chart records for performance
if len(score_2_3_df) > 10000:
    score_2_3_df = score_2_3_df.sample(
        n=10000,
        random_state=42,
    )


# Create two Streamlit chart columns
scatter_columns = st.columns(2)
