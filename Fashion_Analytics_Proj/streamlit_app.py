# Run in VS Code terminal with: uv run streamlit run streamlit_app.py
import streamlit as st

# MUST be the first Streamlit command
st.set_page_config(
    page_title="Fashion Retail Dashboard",
    layout="wide"
)

from Components.styling import apply_styling
from Components.text import show_heading
from Components.buttons import show_filters
from Components.data_cleaning import load_and_clean_data
from Components.graphs import (
    show_payment_graph,
    show_category_graphs,
    show_reviews_analysis,
    show_customer_analysis,
    show_seasonal_trends
)

# Apply custom styling
apply_styling()


@st.cache_data
def get_data():
    return load_and_clean_data("Fashion_Retail_Sales.csv")


Retail_sales = get_data()

# Display heading
show_heading()

# Display sidebar filters
filtered_sales = show_filters(Retail_sales)

# Dashboard KPI metrics
st.subheader("Sales Overview")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Purchases", f"{len(filtered_sales):,}")

with col2:
    st.metric("Unique Items", filtered_sales["Item Purchased"].nunique())

with col3:
    avg_purchase = filtered_sales["Purchase Amount (USD)"].mean()
    st.metric("Average Purchase", f"${avg_purchase:.2f}" if not filtered_sales.empty else "$0.00")

with col4:
    avg_rating = filtered_sales["Review Rating"].mean()
    st.metric("Average Rating", f"{avg_rating:.2f} / 5" if not filtered_sales.empty else "N/A")

# Navigation tabs organized by your project sections
tab_cat, tab_rev, tab_cust, tab_season, tab_pay, tab_data = st.tabs([
    "A. Product Categories",
    "B. Reviews & Spending",
    "C. Customer IDs",
    "D. Seasonal Patterns",
    "Payment Methods",
    "Data & Category Audit"
])

with tab_cat:
    show_category_graphs(filtered_sales)

with tab_rev:
    show_reviews_analysis(filtered_sales)

with tab_cust:
    show_customer_analysis(filtered_sales)

with tab_season:
    show_seasonal_trends(filtered_sales)

with tab_pay:
    show_payment_graph(filtered_sales)

with tab_data:
    st.subheader("Item-to-Category Mapping Verification")
    missing_items = Retail_sales.loc[Retail_sales["Category"].isna(), "Item Purchased"].unique()
    if len(missing_items) == 0:
        st.success("All 50 unique items are mapped to a category (0 missing values).")
    else:
        st.warning(f"Items missing a category: {list(missing_items)}")

    mapping_df = (
        Retail_sales[["Category", "Item Purchased"]]
        .drop_duplicates()
        .sort_values(["Category", "Item Purchased"])
    )
    st.dataframe(mapping_df, use_container_width=True, hide_index=True)

    st.subheader("Filtered Sales Transactions")
    st.dataframe(filtered_sales, use_container_width=True, hide_index=True)