# run site in browser with C/P: uv run streamlit run streamlit_app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from Components.styling import apply_styling
from Components.text import show_heading
from Components.buttons import show_filters
from Components.graphs import show_payment_graph, show_clothing_graph

# Page setup
st.set_page_config(
    page_title="Fashion Retail Dashboard",
    layout="wide"
)

# Apply styling
apply_styling()

# Load data
Retail_sales = pd.read_csv("Fashion_Retail_Sales.csv")

# Convert date column
Retail_sales["Date Purchase"] = pd.to_datetime(
    Retail_sales["Date Purchase"],
    format="%d-%m-%Y"
)

# Display heading
show_heading()

# Display sidebar filters
filtered_sales = show_filters(Retail_sales)

# Dashboard metrics
st.subheader("Sales Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Purchases", len(filtered_sales))

with col2:
    st.metric(
        "Unique Items",
        filtered_sales["Item Purchased"].nunique()
    )

with col3:
    st.metric(
        "Average Purchase",
        f"${filtered_sales['Purchase Amount (USD)'].mean():.2f}"
        if not filtered_sales.empty else "$0.00"
    )

# Navigation tabs
overview, payments, fashion, transactions = st.tabs([
    "Overview",
    "Payment Methods",
    "Fashion Items",
    "Transactions"
])

with overview:
    st.write("Explore your fashion retail sales data using the sidebar filters.")

with payments:
    show_payment_graph(filtered_sales)

with fashion:
    show_clothing_graph(filtered_sales)

with transactions:
    st.subheader("Filtered Sales Transactions")
    st.dataframe(filtered_sales, use_container_width=True)

from Components.data_cleaning import add_categories

Retail_sales = add_categories(Retail_sales)

st.write("Items and their assigned categories:")

st.dataframe(
    Retail_sales[['Item Purchased', 'Category']].drop_duplicates()
)

st.write("Items missing a category:")

st.write(
    Retail_sales.loc[
        Retail_sales['Category'].isna(), 'Item Purchased'
    ].unique()
)

print(sorted(Retail_sales['Item Purchased'].dropna().unique()))