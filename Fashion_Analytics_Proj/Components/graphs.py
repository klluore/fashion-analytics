import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

PRIMARY_COLOR = "#513B35"
ACCENT_COLOR = "#8C6D62"
SECONDARY_COLOR = "#B59B8E"
HIGHLIGHT_COLOR = "#C87D55"


def _style_ax(ax, title: str, xlabel: str, ylabel: str):
    ax.set_title(title, fontsize=12, fontweight="bold", color=PRIMARY_COLOR, pad=10)
    ax.set_xlabel(xlabel, fontsize=10, color=PRIMARY_COLOR)
    ax.set_ylabel(ylabel, fontsize=10, color=PRIMARY_COLOR)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.3)


# Existing: Payment Methods
def show_payment_graph(filtered_sales: pd.DataFrame):
    st.subheader("Payment Method Trends")
    if filtered_sales.empty:
        st.info("No data available for the current filter selection.")
        return

    purchase_type = filtered_sales["Payment Method"].value_counts()
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(purchase_type.index, purchase_type.values, color=[PRIMARY_COLOR, ACCENT_COLOR])
    _style_ax(ax, "Number of Sales by Payment Method", "Payment Method", "Number of Sales")
    ax.bar_label(bars, padding=3)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


# SECTION A: Product Categories
def show_category_graphs(filtered_sales: pd.DataFrame):
    st.subheader("Product Category Performance")
    if filtered_sales.empty:
        st.info("No data available for the current filter selection.")
        return

    cat_summary = (
        filtered_sales.groupby("Category", as_index=True)
        .agg(
            purchases=("Item Purchased", "count"),
            avg_rating=("Review Rating", "mean"),
            median_amount=("Purchase Amount (USD)", "median")
        )
        .sort_values("purchases", ascending=False)
    )

    col1, col2, col3 = st.columns(3)

    # A1: Number of purchases by category
    with col1:
        fig, ax = plt.subplots(figsize=(5.5, 4.5))
        s = cat_summary["purchases"].sort_values()
        bars = ax.barh(s.index, s.values, color=PRIMARY_COLOR)
        _style_ax(ax, "Purchases by Category", "Number of Purchases", "")
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        ax.grid(axis="y", visible=False)
        ax.bar_label(bars, padding=3, fontsize=9)
        ax.set_xlim(0, s.max() * 1.15)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # A2: Average customer rating by category
    with col2:
        fig, ax = plt.subplots(figsize=(5.5, 4.5))
        s = cat_summary["avg_rating"].dropna().sort_values()
        bars = ax.barh(s.index, s.values, color=ACCENT_COLOR)
        _style_ax(ax, "Avg Customer Rating by Category", "Average Rating (1-5)", "")
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        ax.grid(axis="y", visible=False)
        ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=9)
        ax.set_xlim(0, 5.4)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # A3: Median purchase amount by category
    with col3:
        fig, ax = plt.subplots(figsize=(5.5, 4.5))
        s = cat_summary["median_amount"].dropna().sort_values()
        bars = ax.barh(s.index, s.values, color=HIGHLIGHT_COLOR)
        _style_ax(ax, "Median Purchase Amount by Category", "Median Spend (USD)", "")
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        ax.grid(axis="y", visible=False)
        ax.bar_label(bars, fmt="$%.2f", padding=3, fontsize=9)
        ax.set_xlim(0, s.max() * 1.18)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with st.expander("View Category Summary Table & Item Classification"):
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


# SECTION B: Reviews vs. Items/Categories & Purchase Amount vs. Review Rating
def show_reviews_analysis(filtered_sales: pd.DataFrame):
    st.subheader("Reviews vs. Item Types & Purchase Amount")
    if filtered_sales.empty:
        st.info("No data available for the current filter selection.")
        return

    col1, col2 = st.columns(2)

    # B1: Average customer rating per item within a chosen category
    with col1:
        available_cats = sorted(filtered_sales["Category"].dropna().unique())
        chosen_cat = st.selectbox(
            "Choose a Category to Compare Item Ratings:",
            ["All Categories"] + available_cats
        )

        subset = (
            filtered_sales if chosen_cat == "All Categories"
            else filtered_sales[filtered_sales["Category"] == chosen_cat]
        )

        item_ratings = (
            subset.dropna(subset=["Review Rating"])
            .groupby("Item Purchased")["Review Rating"]
            .mean()
            .sort_values()
        )

        if item_ratings.empty:
            st.warning("No rated items found in this selection.")
        else:
            fig_height = max(4.5, len(item_ratings) * 0.28)
            fig, ax = plt.subplots(figsize=(6.5, fig_height))
            bars = ax.barh(item_ratings.index, item_ratings.values, color=PRIMARY_COLOR)
            _style_ax(
                ax,
                f"Average Rating by Item ({chosen_cat})",
                "Average Customer Rating (1-5)",
                "Item Purchased"
            )
            ax.grid(axis="x", linestyle="--", alpha=0.3)
            ax.grid(axis="y", visible=False)
            ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=8)
            ax.set_xlim(0, 5.4)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

    # B2: Purchase Amount vs. Review Rating Scatterplot
    with col2:
        valid_pairs = filtered_sales.dropna(subset=["Purchase Amount (USD)", "Review Rating"])
        st.markdown(f"**Complete Records Plotted:** `{len(valid_pairs):,}` rows with both price and rating")

        if len(valid_pairs) < 2:
            st.warning("Not enough complete records to plot Purchase Amount vs. Review Rating.")
        else:
            corr = valid_pairs["Purchase Amount (USD)"].corr(valid_pairs["Review Rating"])
            fig, ax = plt.subplots(figsize=(6.5, 5))
            ax.scatter(
                valid_pairs["Purchase Amount (USD)"],
                valid_pairs["Review Rating"],
                alpha=0.35,
                color=HIGHLIGHT_COLOR,
                edgecolors="none",
                s=22
            )
            _style_ax(
                ax,
                f"Purchase Amount vs. Review Rating (r = {corr:.3f})",
                "Purchase Amount (USD)",
                "Review Rating (1-5)"
            )
            ax.set_ylim(0.8, 5.3)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

            st.caption(
                "Note: Only records with both Purchase Amount and Review Rating are shown. "
                "A near-zero correlation indicates higher spending does not automatically cause higher or lower ratings."
            )


# SECTION C: Customer ID Analysis & Duplicate Check
def show_customer_analysis(filtered_sales: pd.DataFrame):
    st.subheader("Customer Reference ID & Duplicate Record Analysis")
    if filtered_sales.empty:
        st.info("No data available for the current filter selection.")
        return

    # Aggregate metrics per Customer Reference ID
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

    # KPI metrics for customer behavior and duplicates
    exact_dups = int(filtered_sales.duplicated().sum())
    same_day_repeat = int(
        filtered_sales.duplicated(subset=["Customer Reference ID", "Date Purchase"]).sum()
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Transactions", f"{len(filtered_sales):,}")
    m2.metric("Distinct Customer IDs", f"{cust_df['Customer Reference ID'].nunique():,}")
    m3.metric("Exact Duplicate Rows", f"{exact_dups}")
    m4.metric("Same-Day Multi-Item Orders", f"{same_day_repeat}")

    st.caption(
        "Repeated Customer Reference IDs represent repeat shoppers rather than data errors. "
        "Exact duplicate checks verify whether identical rows exist across all columns."
    )

    top_n = st.slider("Number of Top Customers to Display", min_value=5, max_value=25, value=10)

    c1, c2 = st.columns(2)

    # C1: Which customers made the most purchases
    with c1:
        top_freq = cust_df.sort_values("Transactions", ascending=False).head(top_n).iloc[::-1]
        fig, ax = plt.subplots(figsize=(6, 4.5))
        bars = ax.barh(top_freq["Customer Reference ID"].astype(str), top_freq["Transactions"], color=PRIMARY_COLOR)
        _style_ax(ax, f"Top {top_n} Customers by Purchase Count", "Number of Transactions", "Customer ID")
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        ax.grid(axis="y", visible=False)
        ax.bar_label(bars, padding=3, fontsize=9)
        ax.set_xlim(0, top_freq["Transactions"].max() * 1.15)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # C2: How much customers spent in total
    with c2:
        top_spend = cust_df.sort_values("Total_Spend", ascending=False).head(top_n).iloc[::-1]
        fig, ax = plt.subplots(figsize=(6, 4.5))
        bars = ax.barh(top_spend["Customer Reference ID"].astype(str), top_spend["Total_Spend"], color=HIGHLIGHT_COLOR)
        _style_ax(ax, f"Top {top_n} Customers by Total Spend", "Total Spend (USD)", "Customer ID")
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        ax.grid(axis="y", visible=False)
        ax.bar_label(bars, fmt="$%.0f", padding=3, fontsize=9)
        ax.set_xlim(0, top_spend["Total_Spend"].max() * 1.18)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # C3: Distribution of transactions per customer
    fig, ax = plt.subplots(figsize=(10, 3.5))
    freq_dist = cust_df["Transactions"].value_counts().sort_index()
    bars = ax.bar(freq_dist.index.astype(str), freq_dist.values, color=ACCENT_COLOR)
    _style_ax(
        ax,
        "How Many Transactions Each Customer Made (Frequency Distribution)",
        "Transactions per Customer",
        "Number of Customers"
    )
    ax.bar_label(bars, padding=2, fontsize=8)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    with st.expander("View Full Customer Leaderboard (Total & Average Spend)"):
        st.dataframe(
            cust_df.sort_values("Transactions", ascending=False).style.format({
                "Total_Spend": "${:,.2f}",
                "Avg_Spend": "${:,.2f}",
                "Avg_Rating": "{:.2f}"
            }),
            use_container_width=True
        )


# SECTION D: Observed Monthly & Seasonal Patterns
def show_seasonal_trends(filtered_sales: pd.DataFrame):
    st.subheader("Observed Monthly & Seasonal Purchase Patterns")
    valid_dates = filtered_sales.dropna(subset=["Date Purchase"])
    if valid_dates.empty:
        st.info("No valid dates available for the current filter selection.")
        return

    col1, col2 = st.columns([1.4, 1])

    # D1: Line graph of purchases per month
    with col1:
        monthly_counts = valid_dates.groupby("Year_Month").size().sort_index()
        fig, ax = plt.subplots(figsize=(7.5, 4.5))
        ax.plot(
            monthly_counts.index,
            monthly_counts.values,
            marker="o",
            linewidth=2.2,
            color=PRIMARY_COLOR
        )
        for x, y in zip(monthly_counts.index, monthly_counts.values):
            ax.annotate(str(y), (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8)

        _style_ax(ax, "Observed Purchases per Month", "Month (YYYY-MM)", "Number of Purchases")
        plt.xticks(rotation=45, ha="right")
        ax.set_ylim(0, monthly_counts.max() * 1.18)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # D2: Overall comparison between seasons
    with col2:
        season_order = ["Winter", "Spring", "Summer", "Fall"]
        season_counts = (
            valid_dates["Season"]
            .value_counts()
            .reindex(season_order, fill_value=0)
        )
        fig, ax = plt.subplots(figsize=(5.5, 4.5))
        bars = ax.bar(
            season_counts.index,
            season_counts.values,
            color=[ACCENT_COLOR, SECONDARY_COLOR, HIGHLIGHT_COLOR, PRIMARY_COLOR]
        )
        _style_ax(ax, "Observed Purchases by Season", "Season", "Number of Purchases")
        ax.bar_label(bars, padding=3)
        ax.set_ylim(0, season_counts.max() * 1.15)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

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

    palette = ["#513B35", "#8C6D62", "#C87D55", "#6B8E78", "#5B7C99", "#B59B8E", "#9E5A63"]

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
    )