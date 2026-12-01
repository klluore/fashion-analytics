import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

PRIMARY_COLOR = "#91570F"
ACCENT_COLOR = "#62788C"
SECONDARY_COLOR = "#B58EB4"
HIGHLIGHT_COLOR = "#55C877"


def _style_ax(ax, title: str, xlabel: str, ylabel: str):
    ax.set_title(title, fontsize=12, fontweight="bold", color=PRIMARY_COLOR, pad=10)
    ax.set_xlabel(xlabel, fontsize=10, color=PRIMARY_COLOR)
    ax.set_ylabel(ylabel, fontsize=10, color=PRIMARY_COLOR)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.3)


# Define the chart function for the Payment Methods tab
def show_payment_graph(filtered_sales: pd.DataFrame):
    # Display a section subheader in Streamlit
    st.subheader("Payment Method Trends")
    # Stop early and show a friendly message if the user's filters returned 0 rows
    if filtered_sales.empty:
        st.info("No data available for the current filter selection.")
        return

    # Count how many transactions used each payment method (Cash vs. Credit Card)
    purchase_type = filtered_sales["Payment Method"].value_counts()
    # Create a blank matplotlib figure and axis with width 7 and height 4
    fig, ax = plt.subplots(figsize=(7, 4))
    # Draw vertical bars for each payment method
    bars = ax.bar(purchase_type.index, purchase_type.values, color=[PRIMARY_COLOR, ACCENT_COLOR])
    # Apply our consistent chart styling
    _style_ax(ax, "Number of Sales by Payment Method", "Payment Method", "Number of Sales")
    # Print the exact count number directly on top of each bar
    ax.bar_label(bars, padding=3)
    # Adjust padding so labels don't get cut off
    fig.tight_layout()
    # Render the matplotlib figure inside Streamlit
    st.pyplot(fig)
    # Close the figure in memory so the app stays fast
    plt.close(fig)


# SECTION A: Define the three side-by-side category charts
def show_category_graphs(filtered_sales: pd.DataFrame):
    # Display the section subheader
    st.subheader("Product Category Performance")
    # Stop early if no rows match the current sidebar filters
    if filtered_sales.empty:
        st.info("No data available for the current filter selection.")
        return

    # Group data by Category and calculate total purchases, average rating, and median spend
    cat_summary = (
        filtered_sales.groupby("Category", as_index=True)
        .agg(
            purchases=("Item Purchased", "count"),
            avg_rating=("Review Rating", "mean"),
            median_amount=("Purchase Amount (USD)", "median")
        )
        # Sort categories from highest purchase count to lowest
        .sort_values("purchases", ascending=False)
    )

    # Split the page into 3 equal-width columns for our 3 category charts
    col1, col2, col3 = st.columns(3)

    # Chart A1 (Left column): Number of purchases by category
    with col1:
        # Create a figure and axis
        fig, ax = plt.subplots(figsize=(5.5, 4.5))
        # Sort ascending so the largest bar sits at the top of the horizontal bar chart
        s = cat_summary["purchases"].sort_values()
        # Draw horizontal bars
        bars = ax.barh(s.index, s.values, color=PRIMARY_COLOR)
        # Set title and axis labels
        _style_ax(ax, "Purchases by Category", "Number of Purchases", "")
        # Turn on vertical gridlines and turn off horizontal gridlines for horizontal bars
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        ax.grid(axis="y", visible=False)
        # Display the exact count next to each bar
        ax.bar_label(bars, padding=3, fontsize=9)
        # Extend the x-axis by 15% so the number labels fit comfortably inside the chart
        ax.set_xlim(0, s.max() * 1.15)
        # Fit everything neatly and render in Streamlit
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # Chart A2 (Middle column): Average customer rating by category
    with col2:
        # Create a figure and axis
        fig, ax = plt.subplots(figsize=(5.5, 4.5))
        # Drop any NaN ratings and sort ascending
        s = cat_summary["avg_rating"].dropna().sort_values()
        # Draw horizontal bars in our accent brown color
        bars = ax.barh(s.index, s.values, color=ACCENT_COLOR)
        # Set title and axis labels
        _style_ax(ax, "Avg Customer Rating by Category", "Average Rating (1-5)", "")
        # Configure gridlines for horizontal bars
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        ax.grid(axis="y", visible=False)
        # Format the bar labels to 2 decimal places (e.g., 3.09)
        ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=9)
        # Set x-axis limit to 5.4 since ratings go up to 5.0
        ax.set_xlim(0, 5.4)
        # Fit neatly, render, and close figure
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # Chart A3 (Right column): Median purchase amount by category
    with col3:
        # Create a figure and axis
        fig, ax = plt.subplots(figsize=(5.5, 4.5))
        # Drop any NaN amounts and sort ascending
        s = cat_summary["median_amount"].dropna().sort_values()
        # Draw horizontal bars in our warm terracotta highlight color
        bars = ax.barh(s.index, s.values, color=HIGHLIGHT_COLOR)
        # Set title and axis labels
        _style_ax(ax, "Median Purchase Amount by Category", "Median Spend (USD)", "")
        # Configure gridlines for horizontal bars
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        ax.grid(axis="y", visible=False)
        # Format bar labels as dollar amounts (e.g., $118.00)
        ax.bar_label(bars, fmt="$%.2f", padding=3, fontsize=9)
        # Add 18% extra space on the right so dollar labels don't touch the edge
        ax.set_xlim(0, s.max() * 1.18)
        # Fit neatly, render, and close figure
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # Create a collapsible box where users can inspect the exact summary table numbers
    with st.expander("View Category Summary Table & Item Classification"):
        # Rename columns for readability, format numbers as ratings/dollars, and show full width
        st.dataframe(
            cat_summary.rename(columns={
                "purchases": "Total Purchases",
                "avg_rating": "Avg Review Rating",
                "median_amount": "Median Purchase (USD)"
            }).style.format({
                "Avg Review Rating": "{:.2f}",
                "Median Purchase (USD)": "${:.2f}"
            }),
            use_container_width=True
        )


# SECTION B: Define the Item Ratings bar chart and Purchase Amount vs. Review Rating scatterplot
def show_reviews_analysis(filtered_sales: pd.DataFrame):
    # Display section subheader
    st.subheader("Reviews vs. Item Types & Purchase Amount")
    # Stop early if no data matches the filters
    if filtered_sales.empty:
        st.info("No data available for the current filter selection.")
        return

    # Create 2 side-by-side columns
    col1, col2 = st.columns(2)

    # Chart B1 (Left column): Average customer rating for each item in a chosen category
    with col1:
        # Get sorted list of categories currently present in filtered_sales
        available_cats = sorted(filtered_sales["Category"].dropna().unique())
        # Add a dropdown menu letting the user pick one category or view all 50 items
        chosen_cat = st.selectbox(
            "Choose a Category to Compare Item Ratings:",
            ["All Categories"] + available_cats
        )

        # Keep all rows if 'All Categories' is picked, otherwise filter to just the chosen category
        subset = (
            filtered_sales if chosen_cat == "All Categories"
            else filtered_sales[filtered_sales["Category"] == chosen_cat]
        )

        # Drop missing ratings, group by item, calculate average rating, and sort lowest to highest
        item_ratings = (
            subset.dropna(subset=["Review Rating"])
            .groupby("Item Purchased")["Review Rating"]
            .mean()
            .sort_values()
        )

        # Show a warning if none of the items in that selection have ratings
        if item_ratings.empty:
            st.warning("No rated items found in this selection.")
        else:
            # Dynamically adjust figure height so 50 items don't get squished when viewing All Categories
            fig_height = max(4.5, len(item_ratings) * 0.28)
            # Create the figure and axis
            fig, ax = plt.subplots(figsize=(6.5, fig_height))
            # Draw horizontal bars for each item's average rating
            bars = ax.barh(item_ratings.index, item_ratings.values, color=PRIMARY_COLOR)
            # Apply styling and dynamic title showing which category is selected
            _style_ax(
                ax,
                f"Average Rating by Item ({chosen_cat})",
                "Average Customer Rating (1-5)",
                "Item Purchased"
            )
            # Configure gridlines for horizontal bars
            ax.grid(axis="x", linestyle="--", alpha=0.3)
            ax.grid(axis="y", visible=False)
            # Add 2-decimal rating labels to each bar
            ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=8)
            # Set x-axis range up to 5.4
            ax.set_xlim(0, 5.4)
            # Fit neatly, render, and close figure
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

    # Chart B2 (Right column): Purchase Amount vs. Review Rating Scatterplot
    with col2:
        # Keep ONLY rows where BOTH Purchase Amount and Review Rating are present (no NaNs)
        valid_pairs = filtered_sales.dropna(subset=["Purchase Amount (USD)", "Review Rating"])
        # Display how many complete records are being plotted
        st.markdown(f"**Complete Records Plotted:** `{len(valid_pairs):,}` rows with both price and rating")

        # Require at least 2 points before computing correlation or plotting
        if len(valid_pairs) < 2:
            st.warning("Not enough complete records to plot Purchase Amount vs. Review Rating.")
        else:
            # Calculate the Pearson correlation coefficient (r) between price and rating
            corr = valid_pairs["Purchase Amount (USD)"].corr(valid_pairs["Review Rating"])
            # Create the figure and axis
            fig, ax = plt.subplots(figsize=(6.5, 5))
            # Plot each transaction as a semi-transparent dot (alpha=0.35 shows overlapping clusters)
            ax.scatter(
                valid_pairs["Purchase Amount (USD)"],
                valid_pairs["Review Rating"],
                alpha=0.35,
                color=HIGHLIGHT_COLOR,
                edgecolors="none",
                s=22
            )
            # Add title (including the correlation value r) and axis labels
            _style_ax(
                ax,
                f"Purchase Amount vs. Review Rating (r = {corr:.3f})",
                "Purchase Amount (USD)",
                "Review Rating (1-5)"
            )
            # Set y-axis padding around the 1.0 to 5.0 rating scale
            ax.set_ylim(0.8, 5.3)
            # Fit neatly, render, and close figure
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

            # Add an analytical note reminding viewers that correlation does not prove causation
            st.caption(
                "Note: Only records with both Purchase Amount and Review Rating are shown. "
                "A near-zero correlation indicates higher spending does not automatically cause higher or lower ratings."
            )


# SECTION C: Define the Customer ID leaderboard, frequency distribution, and duplicate check
def show_customer_analysis(filtered_sales: pd.DataFrame):
    # Display section subheader
    st.subheader("Customer Reference ID & Duplicate Record Analysis")
    # Stop early if no rows match the filters
    if filtered_sales.empty:
        st.info("No data available for the current filter selection.")
        return

    # Group by Customer Reference ID to summarize each shopper's activity
    cust_df = (
        filtered_sales.groupby("Customer Reference ID", as_index=False)
        .agg(
            Transactions=("Item Purchased", "count"),
            Total_Spend=("Purchase Amount (USD)", "sum"),
            Avg_Spend=("Purchase Amount (USD)", "mean"),
            Avg_Rating=("Review Rating", "mean"),
            Unique_Items=("Item Purchased", "nunique")
        )
    )

    # Count how many rows are 100% identical across all columns (0 in this dataset)
    exact_dups = int(filtered_sales.duplicated().sum())
    # Count how many times the same customer bought multiple items on the exact same date
    same_day_repeat = int(
        filtered_sales.duplicated(subset=["Customer Reference ID", "Date Purchase"]).sum()
    )

    # Create 4 KPI metric cards across the top of this tab
    m1, m2, m3, m4 = st.columns(4)
    # Metric 1: Total filtered transactions
    m1.metric("Total Transactions", f"{len(filtered_sales):,}")
    # Metric 2: Number of unique Customer IDs
    m2.metric("Distinct Customer IDs", f"{cust_df['Customer Reference ID'].nunique():,}")
    # Metric 3: Exact duplicate row count
    m3.metric("Exact Duplicate Rows", f"{exact_dups}")
    # Metric 4: Same-day multi-item purchase count
    m4.metric("Same-Day Multi-Item Orders", f"{same_day_repeat}")

    # Explain why repeated Customer IDs are normal repeat customers rather than data errors
    st.caption(
        "Repeated Customer Reference IDs represent repeat shoppers rather than data errors. "
        "Exact duplicate checks verify whether identical rows exist across all columns."
    )

    # Add a slider letting users choose whether to show the Top 5, 10, 15, 20, or 25 customers
    top_n = st.slider("Number of Top Customers to Display", min_value=5, max_value=25, value=10)

    # Split into 2 columns for the two Top-N bar charts
    c1, c2 = st.columns(2)

    # Chart C1 (Left column): Customers with the most purchases
    with c1:
        # Sort by transaction count descending, take top_n, and reverse order so #1 sits at the top
        top_freq = cust_df.sort_values("Transactions", ascending=False).head(top_n).iloc[::-1]
        # Create figure and axis
        fig, ax = plt.subplots(figsize=(6, 4.5))
        # Draw horizontal bars converting Customer IDs to strings so matplotlib treats them as labels
        bars = ax.barh(top_freq["Customer Reference ID"].astype(str), top_freq["Transactions"], color=PRIMARY_COLOR)
        # Apply styling
        _style_ax(ax, f"Top {top_n} Customers by Purchase Count", "Number of Transactions", "Customer ID")
        # Configure gridlines for horizontal bars
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        ax.grid(axis="y", visible=False)
        # Add transaction counts next to each bar
        ax.bar_label(bars, padding=3, fontsize=9)
        # Extend x-axis slightly for label spacing
        ax.set_xlim(0, top_freq["Transactions"].max() * 1.15)
        # Fit neatly, render, and close figure
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # Chart C2 (Right column): Customers who spent the most money in total
    with c2:
        # Sort by Total_Spend descending, take top_n, and reverse order for horizontal bar plotting
        top_spend = cust_df.sort_values("Total_Spend", ascending=False).head(top_n).iloc[::-1]
        # Create figure and axis
        fig, ax = plt.subplots(figsize=(6, 4.5))
        # Draw horizontal bars
        bars = ax.barh(top_spend["Customer Reference ID"].astype(str), top_spend["Total_Spend"], color=HIGHLIGHT_COLOR)
        # Apply styling
        _style_ax(ax, f"Top {top_n} Customers by Total Spend", "Total Spend (USD)", "Customer ID")
        # Configure gridlines for horizontal bars
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        ax.grid(axis="y", visible=False)
        # Format bar labels as whole-dollar amounts (e.g., $5652)
        ax.bar_label(bars, fmt="$%.0f", padding=3, fontsize=9)
        # Extend x-axis by 18% for dollar label spacing
        ax.set_xlim(0, top_spend["Total_Spend"].max() * 1.18)
        # Fit neatly, render, and close figure
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # Chart C3 (Full width below): Distribution showing how many transactions each customer made
    fig, ax = plt.subplots(figsize=(10, 3.5))
    # Count how many customers made X purchases (e.g., how many made 18 purchases, 20 purchases, etc.)
    freq_dist = cust_df["Transactions"].value_counts().sort_index()
    # Plot vertical bars
    bars = ax.bar(freq_dist.index.astype(str), freq_dist.values, color=ACCENT_COLOR)
    # Apply styling
    _style_ax(
        ax,
        "How Many Transactions Each Customer Made (Frequency Distribution)",
        "Transactions per Customer",
        "Number of Customers"
    )
    # Label the top of each bar with the customer count
    ax.bar_label(bars, padding=2, fontsize=8)
    # Fit neatly, render, and close figure
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    # Add a collapsible full table showing every customer's transactions, total spend, average spend, and rating
    with st.expander("View Full Customer Leaderboard (Total & Average Spend)"):
        st.dataframe(
            cust_df.sort_values("Transactions", ascending=False).style.format({
                "Total_Spend": "${:,.2f}",
                "Avg_Spend": "${:,.2f}",
                "Avg_Rating": "{:.2f}"
            }),
            use_container_width=True
        )


# SECTION D: Define monthly line chart, seasonal bar chart, and season-by-category breakdown
def show_seasonal_trends(filtered_sales: pd.DataFrame):
    # Display section subheader
    st.subheader("Observed Monthly & Seasonal Purchase Patterns")
    # Drop any rows with invalid dates before building time-based charts
    valid_dates = filtered_sales.dropna(subset=["Date Purchase"])
    # Stop early if no valid dates remain
    if valid_dates.empty:
        st.info("No valid dates available for the current filter selection.")
        return

    # Create 2 columns (making the monthly line chart 1.4x wider than the seasonal bar chart)
    col1, col2 = st.columns([1.4, 1])

    # Chart D1 (Left column): Line graph of purchases per month
    with col1:
        # Count purchases per 'YYYY-MM' month and sort chronologically
        monthly_counts = valid_dates.groupby("Year_Month").size().sort_index()
        # Create figure and axis
        fig, ax = plt.subplots(figsize=(7.5, 4.5))
        # Draw a connected line with circular markers at each month
        ax.plot(
            monthly_counts.index,
            monthly_counts.values,
            marker="o",
            linewidth=2.2,
            color=PRIMARY_COLOR
        )
        # Loop through each (month, count) pair to place the exact count number just above each dot
        for x, y in zip(monthly_counts.index, monthly_counts.values):
            ax.annotate(str(y), (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8)

        # Apply styling
        _style_ax(ax, "Observed Purchases per Month", "Month (YYYY-MM)", "Number of Purchases")
        # Rotate month labels 45 degrees so they don't overlap
        plt.xticks(rotation=45, ha="right")
        # Add 18% headroom above the highest point so annotations fit inside the plot
        ax.set_ylim(0, monthly_counts.max() * 1.18)
        # Fit neatly, render, and close figure
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # Chart D2 (Right column): Overall comparison between the 4 seasons
    with col2:
        # Define chronological season order instead of alphabetical order
        season_order = ["Winter", "Spring", "Summer", "Fall"]
        # Count purchases per season and enforce our Winter -> Spring -> Summer -> Fall order
        season_counts = (
            valid_dates["Season"]
            .value_counts()
            .reindex(season_order, fill_value=0)
        )
        # Create figure and axis
        fig, ax = plt.subplots(figsize=(5.5, 4.5))
        # Draw vertical bars with a distinct shade for each season
        bars = ax.bar(
            season_counts.index,
            season_counts.values,
            color=[ACCENT_COLOR, SECONDARY_COLOR, HIGHLIGHT_COLOR, PRIMARY_COLOR]
        )
        # Apply styling
        _style_ax(ax, "Observed Purchases by Season", "Season", "Number of Purchases")
        # Add purchase counts on top of each bar
        ax.bar_label(bars, padding=3)
        # Extend y-axis by 15% for label spacing
        ax.set_ylim(0, season_counts.max() * 1.15)
        # Fit neatly, render, and close figure
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # Draw a subtle horizontal divider line before the seasonal category breakdown
    st.divider()

    # D3: Seasonal breakdown by Product Category
    st.markdown("#### Product Category Breakdown Across Seasons")
    view_mode = st.radio(
        "Display metric:",
        ["Purchase Counts (Grouped Bar)", "Category Share % (Stacked Bar)"],
        horizontal=True
    )

    season_order = ["Winter", "Spring", "Summer", "Fall"]
    cat_season_ct = pd.crosstab(valid_dates["Season"], valid_dates["Category"]).reindex(season_order, fill_value=0)

    palette = ["#792965", "#C1B288", "#C87D55", "#6B8E78", "#5B7C99", "#B59B8E", "#9E5A63"]

    fig, ax = plt.subplots(figsize=(10, 4.8))
    if view_mode == "Purchase Counts (Grouped Bar)":
        cat_season_ct.plot(kind="bar", ax=ax, color=palette[:len(cat_season_ct.columns)], width=0.82)
        _style_ax(ax, "Observed Purchases by Season and Product Category", "Season", "Number of Purchases")
        ax.set_ylim(0, cat_season_ct.values.max() * 1.18)
    else:
        row_totals = cat_season_ct.sum(axis=1).replace(0, 1)
        cat_season_pct = cat_season_ct.div(row_totals, axis=0) * 100
        cat_season_pct.plot(kind="bar", stacked=True, ax=ax, color=palette[:len(cat_season_pct.columns)], width=0.62)
        _style_ax(ax, "Category Share (%) Within Each Season", "Season", "Percentage of Season Purchases (%)")
        ax.set_ylim(0, 105)

    plt.xticks(rotation=0)
    ax.legend(title="Category", bbox_to_anchor=(1.01, 1), loc="upper left", frameon=False)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    with st.expander("View Season vs. Category Cross-Tabulation"):
        st.dataframe(cat_season_ct, use_container_width=True)

    st.caption(
        "Dataset note: Records span October 2, 2022 through October 1, 2023 (roughly one year, with only 5 records in Oct 2023), "
        "so these charts reflect observed single-year patterns rather than multi-year seasonal trends."
    )
