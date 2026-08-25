import pandas as pd
import streamlit as st

from utils.page_helpers import prepare_data
from utils.styling import apply_dashboard_style


apply_dashboard_style()

st.title("Customer Risk Explorer")


# Load cleaned data and calculated features
df = prepare_data()


# Ensure Customer ID is numeric
df["SK_ID_CURR"] = pd.to_numeric(
    df["SK_ID_CURR"],
    errors="coerce",
)


# Remove records with a missing Customer ID
customer_df = df.dropna(
    subset=["SK_ID_CURR"]
).copy()


if customer_df.empty:
    st.error(
        "No valid Customer IDs are available."
    )
    st.stop()


# Convert Customer ID to integer
customer_df["SK_ID_CURR"] = (
    customer_df["SK_ID_CURR"]
    .astype(int)
)


# Customer search input
customer_id = st.number_input(
    label="Customer ID",
    min_value=int(
        customer_df["SK_ID_CURR"].min()
    ),
    max_value=int(
        customer_df["SK_ID_CURR"].max()
    ),
    value=int(
        customer_df["SK_ID_CURR"].min()
    ),
    step=1,
    format="%d",
)


# Filter the selected customer
customer = customer_df[
    customer_df["SK_ID_CURR"].eq(
        int(customer_id)
    )
].copy()


# Show the result
if customer.empty:
    st.warning(
        "The selected Customer ID was not found."
    )

else:
    st.success(
        f"Customer ID {int(customer_id)} found."
    )

    st.dataframe(
        customer,
        use_container_width=True,
        hide_index=True,
    )


customer_id = st.number_input(
    label="Customer ID",
    min_value=int(df["SK_ID_CURR"].min()),
    max_value=int(df["SK_ID_CURR"].max()),
    value=int(df["SK_ID_CURR"].min()),
    step=1,
)


customer = df[
    df["SK_ID_CURR"].eq(customer_id)
].copy()