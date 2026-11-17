
import streamlit as st
import pandas as pd

def show_filters(Retail_sales):

    st.sidebar.header("Explore the Data")

    # Payment Method button
    payment_options = sorted(Retail_sales["Payment Method"].dropna().unique())

    selected_payment = st.sidebar.multiselect(
        "Select Payment Method",
        payment_options,
        default=payment_options
    )

    # Fashion Item button
    item_options = sorted(Retail_sales["Item Purchased"].dropna().unique())

    selected_items = st.sidebar.multiselect(
        "Select Fashion Items",
        item_options,
        default=[]
    )

    # Customer ID search
    customer_search = st.sidebar.text_input(
        "Search Customer ID"
    )

    # Date range button
    Retail_sales["Date Purchase"] = pd.to_datetime(
        Retail_sales["Date Purchase"],
        format="%d-%m-%Y"
    )

    min_date = Retail_sales["Date Purchase"].min().date()
    max_date = Retail_sales["Date Purchase"].max().date()

    selected_dates = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date)
    )

    # Review rating button
    min_rating = int(Retail_sales["Review Rating"].min())
    max_rating = int(Retail_sales["Review Rating"].max())

    selected_rating = st.sidebar.slider(
        "Select Review Rating",
        min_rating,
        max_rating,
        (min_rating, max_rating)
    )

    # Apply filters
    filtered_sales = Retail_sales.copy()

    filtered_sales = filtered_sales[
        filtered_sales["Payment Method"].isin(selected_payment)
    ]

    if selected_items:
        filtered_sales = filtered_sales[
            filtered_sales["Item Purchased"].isin(selected_items)
        ]

    if customer_search:
        filtered_sales = filtered_sales[
            filtered_sales["Customer Reference ID"].astype(str).str.contains(
                customer_search, case=False, na=False
            )
        ]

    if len(selected_dates) == 2:
        start_date, end_date = selected_dates

        filtered_sales = filtered_sales[
            (filtered_sales["Date Purchase"].dt.date >= start_date) &
            (filtered_sales["Date Purchase"].dt.date <= end_date)
        ]

    filtered_sales = filtered_sales[
        (filtered_sales["Review Rating"] >= selected_rating[0]) &
        (filtered_sales["Review Rating"] <= selected_rating[1])
    ]

    return filtered_sales
