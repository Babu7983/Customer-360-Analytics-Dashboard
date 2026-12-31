import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =================================
# PAGE CONFIGURATION
# =================================
st.set_page_config(
    page_title="Customer 360 Analytics",
    page_icon="📊",
    layout="wide"
)

# Professional Chart Theme
px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = [
    "#1F4E79",
    "#3498DB",
    "#2ECC71",
    "#F39C12",
    "#9B59B6",
    "#E74C3C"
]

# =================================
# DASHBOARD STYLING
# =================================
st.markdown("""
<style>
.main-header {
    font-size: 30px;
    font-weight: bold;
    color: #1F4E79;
}
[data-testid="stSidebar"] {
    background-color: #F0F4F8;
}
[data-testid="stSidebar"] h1 {
    color: #1F4E79;
}
</style>
""", unsafe_allow_html=True)

# =================================
# SIDEBAR NAVIGATION
# =================================
st.sidebar.title("Customer 360 Analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Customer Segments",
        "Purchase Behaviour",
        "Retention Analysis",
        "Customer Insights"
    ]
)

# Dashboard Title
st.title("📊 Customer 360° Analytics Dashboard")


# =================================
# LOAD CSV DATA
# =================================
@st.cache_data
def load_data():
    # Project structure:
    # Customer-360-Analytics-Dashboard/
    #   data/
    #       customer_rfm.csv
    #       online_retail.csv
    #   dashboard/
    #       app.py

    project_root = Path(__file__).resolve().parent.parent
    data_folder = project_root / "data"

    rfm_file = data_folder / "customer_rfm.csv"
    retail_file = data_folder / "online_retail.csv"

    if not rfm_file.exists():
        raise FileNotFoundError(
            f"File not found: {rfm_file}. "
            "Please keep customer_rfm.csv inside the data folder."
        )

    if not retail_file.exists():
        raise FileNotFoundError(
            f"File not found: {retail_file}. "
            "Please keep online_retail.csv inside the data folder."
        )

    customer_rfm = pd.read_csv(rfm_file)

    # The uploaded online_retail.csv has an incomplete final record.
    # Python engine + on_bad_lines='skip' safely skips malformed rows.
    online_retail = pd.read_csv(
        retail_file,
        engine="python",
        on_bad_lines="skip"
    )

    # Convert numeric columns safely
    rfm_numeric = [
        "CustomerID", "Frequency", "Monetary", "Recency",
        "R_Score", "F_Score", "M_Score", "RFM_Score"
    ]
    for col in rfm_numeric:
        if col in customer_rfm.columns:
            customer_rfm[col] = pd.to_numeric(
                customer_rfm[col], errors="coerce"
            )

    retail_numeric = [
        "Quantity", "UnitPrice", "CustomerID", "Revenue",
        "IsCancellation", "IsReturnOrNegative"
    ]
    for col in retail_numeric:
        if col in online_retail.columns:
            online_retail[col] = pd.to_numeric(
                online_retail[col], errors="coerce"
            )

    # Convert dates
    customer_rfm["LastPurchaseDate"] = pd.to_datetime(
        customer_rfm["LastPurchaseDate"], errors="coerce"
    )
    online_retail["InvoiceDate"] = pd.to_datetime(
        online_retail["InvoiceDate"], errors="coerce"
    )

    # Clean essential columns
    customer_rfm = customer_rfm.dropna(
        subset=["CustomerID", "Segment"]
    ).copy()

    online_retail = online_retail.dropna(
        subset=["InvoiceDate"]
    ).copy()

    # Customer IDs are kept numeric for matching between the two files.
    customer_rfm["CustomerID"] = customer_rfm["CustomerID"].astype("int64")
    online_retail = online_retail.dropna(subset=["CustomerID"]).copy()
    online_retail["CustomerID"] = online_retail["CustomerID"].astype("int64")

    return customer_rfm, online_retail


try:
    customer_rfm, online_retail = load_data()

    # Required columns check
    required_rfm = [
        "CustomerID", "LastPurchaseDate", "Frequency",
        "Monetary", "Recency", "RFM_Score", "Segment"
    ]
    required_retail = [
        "InvoiceNo", "StockCode", "Description", "Quantity",
        "InvoiceDate", "UnitPrice", "CustomerID", "Country", "Revenue"
    ]

    missing_rfm = [c for c in required_rfm if c not in customer_rfm.columns]
    missing_retail = [c for c in required_retail if c not in online_retail.columns]

    if missing_rfm:
        st.error(f"Missing columns in customer_rfm.csv: {', '.join(missing_rfm)}")
        st.stop()

    if missing_retail:
        st.error(f"Missing columns in online_retail.csv: {', '.join(missing_retail)}")
        st.stop()

    if online_retail.empty:
        st.error("No valid rows were found in online_retail.csv.")
        st.stop()

    # A date-only column is used for date filters, as in the original SQL.
    online_retail["Invoice_Date"] = online_retail["InvoiceDate"].dt.date

    # The uploaded online_retail.csv ends with an incomplete CSV record.
    # Let the user know malformed records were skipped by the CSV reader.
    st.sidebar.caption(
        "Data source: CSV files"
    )

    # =================================
    # PAGE 1: OVERVIEW
    # =================================
    if page == "Overview":

        st.subheader("Business Overview")
        st.subheader("Filter by Date")

        min_date = online_retail["Invoice_Date"].min()
        max_date = online_retail["Invoice_Date"].max()

        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Start Date",
                value=min_date,
                min_value=min_date,
                max_value=max_date
            )

        with col2:
            end_date = st.date_input(
                "End Date",
                value=max_date,
                min_value=min_date,
                max_value=max_date
            )

        if start_date > end_date:
            st.error("Start Date cannot be greater than End Date")
            st.stop()

        date_filtered = online_retail[
            (online_retail["Invoice_Date"] >= start_date) &
            (online_retail["Invoice_Date"] <= end_date)
        ].copy()

        total_customers = date_filtered["CustomerID"].nunique()
        total_orders = date_filtered["InvoiceNo"].nunique()
        total_revenue = date_filtered["Revenue"].sum()
        average_order_value = (
            total_revenue / total_orders if total_orders > 0 else 0
        )

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                label="👥 Total Customers",
                value=f"{total_customers:,}"
            )

        with col2:
            st.metric(
                label="🛒 Total Orders",
                value=f"{total_orders:,}"
            )

        with col3:
            st.metric(
                label="💰 Total Revenue",
                value=f"₹{total_revenue:,.2f}"
            )

        with col4:
            st.metric(
                label="📊 Average Order Value",
                value=f"₹{average_order_value:,.2f}"
            )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Monthly Revenue Analysis")

            monthly_data = (
                date_filtered
                .assign(Month=date_filtered["InvoiceDate"].dt.strftime("%Y-%m"))
                .groupby("Month", as_index=False)["Revenue"]
                .sum()
                .rename(columns={"Revenue": "Revenue"})
                .sort_values("Month")
            )
            monthly_data["Revenue"] = monthly_data["Revenue"].round(2)

            fig1 = px.line(
                monthly_data,
                x="Month",
                y="Revenue",
                markers=True,
                title="Monthly Revenue Trend"
            )
            st.plotly_chart(fig1, use_container_width=True)

        with col2:
            st.subheader("Customer Segment Analysis")

            segment_data = (
                customer_rfm
                .groupby("Segment", as_index=False)
                .agg(Total_Customers=("CustomerID", "count"))
                .sort_values("Total_Customers", ascending=False)
            )

            fig2 = px.pie(
                segment_data,
                names="Segment",
                values="Total_Customers",
                hole=0.4,
                title="Customers by Segment"
            )
            st.plotly_chart(fig2, use_container_width=True)

        # OVERVIEW DATA TABLES
        st.divider()
        st.subheader("Detailed Business Analysis")

        col1, col2 = st.columns(2)

        with col1:
            st.write("Monthly Revenue Details")
            st.dataframe(
                monthly_data,
                use_container_width=True,
                hide_index=True
            )

        with col2:
            st.write("Customer Segment Details")
            st.dataframe(
                segment_data,
                use_container_width=True,
                hide_index=True
            )

    # =================================
    # PAGE 2: CUSTOMER SEGMENTS
    # =================================
    elif page == "Customer Segments":

        st.header("👥 Customer Segmentation Analysis")
        st.write("Customer segmentation based on RFM Analysis")

        all_segment_data = (
            customer_rfm
            .groupby("Segment", as_index=False)
            .agg(
                Total_Customers=("CustomerID", "count"),
                Total_Revenue=("Monetary", "sum"),
                Average_Spending=("Monetary", "mean")
            )
            .sort_values("Total_Customers", ascending=False)
        )
        all_segment_data["Total_Revenue"] = all_segment_data["Total_Revenue"].round(2)
        all_segment_data["Average_Spending"] = all_segment_data["Average_Spending"].round(2)

        # SEGMENT FILTER
        st.subheader("Filter by Customer Segment")

        segment_options = ["All Segments"] + all_segment_data["Segment"].tolist()

        selected_segment = st.selectbox(
            "Select Segment",
            segment_options
        )

        if selected_segment == "All Segments":
            segment_data = all_segment_data.copy()
            filtered_rfm = customer_rfm.copy()
        else:
            segment_data = all_segment_data[
                all_segment_data["Segment"] == selected_segment
            ].copy()
            filtered_rfm = customer_rfm[
                customer_rfm["Segment"] == selected_segment
            ].copy()

        # SEGMENT KPIs
        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "📊 Total Segments",
                segment_data["Segment"].nunique()
            )

        with col2:
            st.metric(
                "👥 Total Customers",
                f"{segment_data['Total_Customers'].sum():,}"
            )

        st.divider()

        # SEGMENT CHARTS
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Customers by Segment")
            fig1 = px.bar(
                segment_data,
                x="Segment",
                y="Total_Customers",
                color="Segment",
                title="Customer Count by Segment",
                text_auto=True
            )
            st.plotly_chart(fig1, use_container_width=True)

        with col2:
            st.subheader("Revenue by Segment")
            fig2 = px.pie(
                segment_data,
                names="Segment",
                values="Total_Revenue",
                hole=0.4,
                title="Revenue Contribution by Segment"
            )
            st.plotly_chart(fig2, use_container_width=True)

        st.divider()

        # SEGMENT PERFORMANCE TABLE
        st.subheader("Segment Performance Summary")
        st.dataframe(
            segment_data,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # CUSTOMER DETAILS
        st.subheader("Customer Details")

        customer_details = (
            filtered_rfm[
                ["CustomerID", "Recency", "Frequency", "Monetary", "RFM_Score", "Segment"]
            ]
            .sort_values("Monetary", ascending=False)
            .head(100)
            .copy()
        )

        st.write("Top 100 Customers by Monetary Value")
        st.dataframe(
            customer_details,
            use_container_width=True,
            hide_index=True
        )

    # =================================
    # PAGE 3: PURCHASE BEHAVIOUR
    # =================================
    elif page == "Purchase Behaviour":

        st.header("🛒 Purchase Behaviour Analysis")
        st.write("Analysis of monthly sales and product performance")

        # DATE FILTER
        st.subheader("Filter by Date")

        min_date = online_retail["Invoice_Date"].min()
        max_date = online_retail["Invoice_Date"].max()

        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Start Date",
                value=min_date,
                min_value=min_date,
                max_value=max_date,
                key="purchase_start_date"
            )

        with col2:
            end_date = st.date_input(
                "End Date",
                value=max_date,
                min_value=min_date,
                max_value=max_date,
                key="purchase_end_date"
            )

        if start_date > end_date:
            st.error("Start Date cannot be greater than End Date")
            st.stop()

        st.divider()

        purchase_filtered = online_retail[
            (online_retail["Invoice_Date"] >= start_date) &
            (online_retail["Invoice_Date"] <= end_date)
        ].copy()

        # PURCHASE KPIs
        purchase_total_orders = purchase_filtered["InvoiceNo"].nunique()
        purchase_total_revenue = purchase_filtered["Revenue"].sum()
        purchase_total_products = purchase_filtered["StockCode"].nunique()
        purchase_total_quantity = purchase_filtered["Quantity"].sum()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "🛒 Total Orders",
                f"{purchase_total_orders:,}"
            )

        with col2:
            st.metric(
                "💰 Total Revenue",
                f"₹{purchase_total_revenue:,.2f}"
            )

        with col3:
            st.metric(
                "📦 Total Products",
                f"{purchase_total_products:,}"
            )

        with col4:
            st.metric(
                "🔢 Total Quantity Sold",
                f"{purchase_total_quantity:,.0f}"
            )

        st.divider()

        # MONTHLY ORDERS AND REVENUE
        monthly_data = (
            purchase_filtered
            .assign(Month=purchase_filtered["InvoiceDate"].dt.strftime("%Y-%m"))
            .groupby("Month", as_index=False)
            .agg(
                Total_Orders=("InvoiceNo", "nunique"),
                Total_Revenue=("Revenue", "sum")
            )
            .sort_values("Month")
        )
        monthly_data["Total_Revenue"] = monthly_data["Total_Revenue"].round(2)

        st.subheader("Monthly Purchase Performance")

        col1, col2 = st.columns(2)

        with col1:
            fig1 = px.bar(
                monthly_data,
                x="Month",
                y="Total_Orders",
                title="Monthly Orders",
                text_auto=True
            )
            st.plotly_chart(fig1, use_container_width=True)

        with col2:
            fig2 = px.line(
                monthly_data,
                x="Month",
                y="Total_Revenue",
                markers=True,
                title="Monthly Revenue"
            )
            st.plotly_chart(fig2, use_container_width=True)

        st.divider()

        # PRODUCT SEARCH
        st.subheader("Product Search")
        product_search = st.text_input(
            "Search Product by Name",
            placeholder="Enter product name..."
        )

        # TOP 10 PRODUCTS BY REVENUE
        st.subheader("Top 10 Products by Revenue")

        product_filtered = purchase_filtered[
            purchase_filtered["Description"].notna() &
            (purchase_filtered["Quantity"] > 0) &
            (purchase_filtered["UnitPrice"] > 0)
        ].copy()

        top_revenue = (
            product_filtered
            .groupby(["StockCode", "Description"], as_index=False)
            .agg(Total_Revenue=("Revenue", "sum"))
            .sort_values("Total_Revenue", ascending=False)
            .head(10)
        )
        top_revenue["Total_Revenue"] = top_revenue["Total_Revenue"].round(2)

        if product_search:
            top_revenue = top_revenue[
                top_revenue["Description"].str.contains(
                    product_search,
                    case=False,
                    na=False,
                    regex=False
                )
            ]

        if not top_revenue.empty:
            fig3 = px.bar(
                top_revenue,
                x="Total_Revenue",
                y="Description",
                orientation="h",
                title="Top 10 Products by Revenue",
                text_auto=".2s"
            )
            fig3.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )
            st.plotly_chart(fig3, use_container_width=True)

            st.dataframe(
                top_revenue,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No matching products found.")

        st.divider()

        # TOP 10 PRODUCTS BY QUANTITY
        st.subheader("Top 10 Products by Quantity Sold")

        top_quantity = (
            product_filtered
            .groupby(["StockCode", "Description"], as_index=False)
            .agg(Total_Quantity=("Quantity", "sum"))
            .sort_values("Total_Quantity", ascending=False)
            .head(10)
        )

        if product_search:
            top_quantity = top_quantity[
                top_quantity["Description"].str.contains(
                    product_search,
                    case=False,
                    na=False,
                    regex=False
                )
            ]

        if not top_quantity.empty:
            fig4 = px.bar(
                top_quantity,
                x="Total_Quantity",
                y="Description",
                orientation="h",
                title="Top 10 Products by Quantity",
                text_auto=True
            )
            fig4.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )
            st.plotly_chart(fig4, use_container_width=True)

            st.dataframe(
                top_quantity,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No matching products found.")

        st.divider()

        # MONTHLY PERFORMANCE TABLE
        st.subheader("Monthly Performance Details")
        st.dataframe(
            monthly_data,
            use_container_width=True,
            hide_index=True
        )

    # =================================
    # PAGE 4: RETENTION ANALYSIS
    # =================================
    elif page == "Retention Analysis":

        st.header("🔄 Customer Retention Analysis")
        st.write("Understanding repeat purchases and inactive customers")

        # RETENTION FILTERS
        st.subheader("Retention Filters")

        available_segments = sorted(
            customer_rfm["Segment"].dropna().unique().tolist()
        )

        col1, col2 = st.columns(2)

        with col1:
            selected_segment = st.selectbox(
                "Select Customer Segment",
                ["All Segments"] + available_segments,
                key="retention_segment"
            )

        with col2:
            inactive_days = st.slider(
                "Inactive Customer Threshold (Days)",
                min_value=30,
                max_value=365,
                value=90,
                step=30
            )

        customer_search = st.text_input(
            "Search Customer ID",
            placeholder="Enter Customer ID...",
            key="retention_customer_search"
        )

        st.divider()

        if selected_segment == "All Segments":
            retention_customers = customer_rfm.copy()
        else:
            retention_customers = customer_rfm[
                customer_rfm["Segment"] == selected_segment
            ].copy()

        # REPEAT VS ONE-TIME CUSTOMERS
        retention_customers["Customer_Type"] = (
            retention_customers["Frequency"]
            .gt(1)
            .map({
                True: "Repeat Customers",
                False: "One-Time Customers"
            })
        )

        retention_data = (
            retention_customers
            .groupby("Customer_Type", as_index=False)
            .agg(Total_Customers=("CustomerID", "count"))
        )

        # RETENTION KPIs
        total_customers = len(retention_customers)
        repeat_customers = int((retention_customers["Frequency"] > 1).sum())
        one_time_customers = int((retention_customers["Frequency"] == 1).sum())
        inactive_customers = int(
            (retention_customers["Recency"] >= inactive_days).sum()
        )

        repeat_rate = (
            (repeat_customers / total_customers) * 100
            if total_customers > 0 else 0
        )

        # KPI CARDS
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "👥 Total Customers",
                f"{total_customers:,}"
            )

        with col2:
            st.metric(
                "🔁 Repeat Customers",
                f"{repeat_customers:,}"
            )

        with col3:
            st.metric(
                "📊 Repeat Customer Rate",
                f"{repeat_rate:.2f}%"
            )

        with col4:
            st.metric(
                f"⚠️ Inactive ({inactive_days}+ Days)",
                f"{inactive_customers:,}"
            )

        st.divider()

        # RETENTION CHART
        st.subheader("Repeat vs One-Time Customers")

        if not retention_data.empty:
            fig1 = px.pie(
                retention_data,
                names="Customer_Type",
                values="Total_Customers",
                hole=0.4,
                title="Customer Purchase Frequency"
            )
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.info("No customer data available for this segment.")

        st.divider()

        # INACTIVE CUSTOMER ANALYSIS
        st.subheader(
            f"Inactive Customers ({inactive_days}+ Days)"
        )

        inactive_data = retention_customers[
            retention_customers["Recency"] >= inactive_days
        ].copy()

        if customer_search:
            inactive_data = inactive_data[
                inactive_data["CustomerID"].astype(str).str.contains(
                    customer_search, case=False, na=False, regex=False
                )
            ]

        inactive_data = (
            inactive_data[
                [
                    "CustomerID", "LastPurchaseDate", "Recency",
                    "Frequency", "Monetary", "Segment"
                ]
            ]
            .sort_values("Recency", ascending=False)
            .head(100)
        )

        st.write("Top 100 Inactive Customers")
        st.dataframe(
            inactive_data,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # AT-RISK CUSTOMER ANALYSIS
        st.subheader("At-Risk Customers")

        at_risk_data = retention_customers[
            retention_customers["Segment"].isin(
                ["At Risk", "Lost Customers", "Needs Attention"]
            )
        ].copy()

        if customer_search:
            at_risk_data = at_risk_data[
                at_risk_data["CustomerID"].astype(str).str.contains(
                    customer_search, case=False, na=False, regex=False
                )
            ]

        at_risk_data = (
            at_risk_data[
                [
                    "CustomerID", "LastPurchaseDate", "Recency",
                    "Frequency", "Monetary", "Segment"
                ]
            ]
            .sort_values("Recency", ascending=False)
            .head(100)
        )

        st.write("Top 100 At-Risk Customers")
        st.dataframe(
            at_risk_data,
            use_container_width=True,
            hide_index=True
        )

    # =================================
    # PAGE 5: CUSTOMER INSIGHTS
    # =================================
    elif page == "Customer Insights":

        st.header("💡 Customer Insights")
        st.write("Understanding valuable customers and country performance")

        # CUSTOMER FILTERS
        st.subheader("Customer Filters")

        segment_options = sorted(
            customer_rfm["Segment"].dropna().unique().tolist()
        )

        col1, col2 = st.columns(2)

        with col1:
            selected_segment = st.selectbox(
                "Select Customer Segment",
                ["All Segments"] + segment_options,
                key="insights_segment"
            )

        with col2:
            customer_search = st.text_input(
                "Search Customer ID",
                placeholder="Enter Customer ID...",
                key="insights_customer_search"
            )

        st.divider()

        # Filter RFM customers by segment and customer ID search
        if selected_segment == "All Segments":
            insights_customers = customer_rfm.copy()
        else:
            insights_customers = customer_rfm[
                customer_rfm["Segment"] == selected_segment
            ].copy()

        if customer_search:
            insights_customers = insights_customers[
                insights_customers["CustomerID"].astype(str).str.contains(
                    customer_search, case=False, na=False, regex=False
                )
            ]

        selected_customer_ids = insights_customers["CustomerID"].dropna().unique()

        # CUSTOMER KPIs
        customer_total_customers = len(insights_customers)
        customer_total_orders = insights_customers["Frequency"].sum()
        customer_total_revenue = insights_customers["Monetary"].sum()

        country_filtered_customers = online_retail[
            online_retail["CustomerID"].isin(selected_customer_ids) &
            online_retail["Country"].notna()
        ]

        total_countries = country_filtered_customers["Country"].nunique()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "👥 Total Customers",
                f"{customer_total_customers:,}"
            )

        with col2:
            st.metric(
                "🌍 Total Countries",
                f"{total_countries:,}"
            )

        with col3:
            st.metric(
                "🛒 Total Orders",
                f"{customer_total_orders:,.0f}"
            )

        with col4:
            st.metric(
                "💰 Total Revenue",
                f"₹{customer_total_revenue:,.2f}"
            )

        st.divider()

        # TOP 10 CUSTOMERS
        st.subheader("Top 10 Valuable Customers")

        top_customers = (
            insights_customers[
                ["CustomerID", "Frequency", "Monetary", "Recency", "Segment"]
            ]
            .rename(
                columns={
                    "Frequency": "Total_Orders",
                    "Monetary": "Total_Revenue"
                }
            )
            .sort_values("Total_Revenue", ascending=False)
            .head(10)
            .copy()
        )
        top_customers["Total_Revenue"] = top_customers["Total_Revenue"].round(2)

        if not top_customers.empty:

            col1, col2 = st.columns(2)

            with col1:
                fig1 = px.bar(
                    top_customers,
                    x="CustomerID",
                    y="Total_Revenue",
                    title="Top Customers by Revenue",
                    hover_data=["Segment", "Total_Orders"],
                    text_auto=".2s"
                )
                st.plotly_chart(fig1, use_container_width=True)

            with col2:
                fig2 = px.bar(
                    top_customers,
                    x="CustomerID",
                    y="Total_Orders",
                    title="Top Customers by Orders",
                    hover_data=["Segment", "Total_Revenue"],
                    text_auto=True
                )
                st.plotly_chart(fig2, use_container_width=True)

            st.subheader("Top Customer Details")
            st.dataframe(
                top_customers,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No matching customer found.")

        st.divider()

        # COUNTRY FILTER
        st.subheader("Country-wise Performance")

        country_options = sorted(
            online_retail["Country"].dropna().unique().tolist()
        )

        selected_country = st.selectbox(
            "Select Country",
            ["All Countries"] + country_options
        )

        # COUNTRY PERFORMANCE
        country_source = online_retail[
            online_retail["CustomerID"].isin(selected_customer_ids) &
            online_retail["Country"].notna()
        ].copy()

        if selected_country != "All Countries":
            country_source = country_source[
                country_source["Country"] == selected_country
            ]

        country_data = (
            country_source
            .groupby("Country", as_index=False)
            .agg(
                Total_Customers=("CustomerID", "nunique"),
                Total_Orders=("InvoiceNo", "nunique"),
                Total_Revenue=("Revenue", "sum")
            )
            .sort_values("Total_Revenue", ascending=False)
            .head(15)
        )
        country_data["Total_Revenue"] = country_data["Total_Revenue"].round(2)

        # COUNTRY REVENUE CHART
        if not country_data.empty:

            st.subheader("Country-wise Revenue Analysis")

            fig3 = px.bar(
                country_data,
                x="Country",
                y="Total_Revenue",
                title="Country-wise Revenue",
                hover_data=["Total_Customers", "Total_Orders"],
                text_auto=".2s"
            )
            st.plotly_chart(fig3, use_container_width=True)

            st.divider()

            # COUNTRY CUSTOMER DISTRIBUTION
            st.subheader("Country-wise Customer Distribution")

            fig4 = px.bar(
                country_data,
                x="Country",
                y="Total_Customers",
                title="Customers by Country",
                text_auto=True
            )
            st.plotly_chart(fig4, use_container_width=True)

            st.divider()

            # COUNTRY DETAILS TABLE
            st.subheader("Country Performance Details")
            st.dataframe(
                country_data,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No country data available for selected filters.")

except Exception as e:
    st.error(f"Data Loading / Dashboard Error: {e}")
