import streamlit as st
import pandas as pd


def show_filters(Retail_sales: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Explore the Data")

    # Category filter
    category_options = sorted(Retail_sales["Category"].dropna().unique())
    selected_categories = st.sidebar.multiselect(
        "Select Product Category",
        category_options,
        default=category_options
    )

    # Payment Method filter
    payment_options = sorted(Retail_sales["Payment Method"].dropna().unique())
    selected_payment = st.sidebar.multiselect(
        "Select Payment Method",
        payment_options,
        default=payment_options
    )

    # Fashion Item filter
    item_options = sorted(Retail_sales["Item Purchased"].dropna().unique())
    selected_items = st.sidebar.multiselect(
        "Select Specific Items (Optional)",
        item_options,
        default=[]
    )

    # Customer ID search
    customer_search = st.sidebar.text_input("Search Customer Reference ID")

    # Date range filter
    valid_dates = Retail_sales["Date Purchase"].dropna()
    min_date = valid_dates.min().date()
    max_date = valid_dates.max().date()

    selected_dates = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    # Review rating filter (also lets user keep or exclude unrated rows)
    include_unrated = st.sidebar.checkbox("Include rows with missing ratings", value=True)
    min_rating = float(Retail_sales["Review Rating"].min())
    max_rating = float(Retail_sales["Review Rating"].max())

    selected_rating = st.sidebar.slider(
        "Select Review Rating Range",
        min_value=min_rating,
        max_value=max_rating,
        value=(min_rating, max_rating),
        step=0.1
    )

    # Apply filters
    filtered_sales = Retail_sales.copy()

    filtered_sales = filtered_sales[
        filtered_sales["Category"].isin(selected_categories) &
        filtered_sales["Payment Method"].isin(selected_payment)
    ]

    if selected_items:
        filtered_sales = filtered_sales[
            filtered_sales["Item Purchased"].isin(selected_items)
        ]

    if customer_search.strip():
        filtered_sales = filtered_sales[
            filtered_sales["Customer Reference ID"].astype(str).str.contains(
                customer_search.strip(), case=False, na=False
            )
        ]

    if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
        start_date, end_date = selected_dates
        filtered_sales = filtered_sales[
            (filtered_sales["Date Purchase"].dt.date >= start_date) &
            (filtered_sales["Date Purchase"].dt.date <= end_date)
        ]

    rating_mask = (
        (filtered_sales["Review Rating"] >= selected_rating[0]) &
        (filtered_sales["Review Rating"] <= selected_rating[1])
    )
    if include_unrated:
        filtered_sales = filtered_sales[rating_mask | filtered_sales["Review Rating"].isna()]
    else:
        filtered_sales = filtered_sales[rating_mask]

    return filtered_sales