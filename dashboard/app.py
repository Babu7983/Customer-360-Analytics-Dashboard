
import streamlit as st
import pandas as pd
import plotly.express as px
import mysql.connector

# Page Configuration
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
# Dashboard Styling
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

# Sidebar Navigation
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

# MySQL Connection
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root123",
        database="customer_360"
    )

try:
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # =================================
    # PAGE 1: OVERVIEW
    # =================================

    if page == "Overview":

        st.subheader("Business Overview")

        # Date Filter

        st.subheader("Filter by Date")

        cursor.execute("""
            SELECT
                MIN(DATE(InvoiceDate)) AS Min_Date,
                MAX(DATE(InvoiceDate)) AS Max_Date
            FROM online_retail
        """)

        date_range = cursor.fetchone()

        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Start Date",
                value=date_range["Min_Date"],
                min_value=date_range["Min_Date"],
                max_value=date_range["Max_Date"]
            )

        with col2:
            end_date = st.date_input(
                "End Date",
                value=date_range["Max_Date"],
                min_value=date_range["Min_Date"],
                max_value=date_range["Max_Date"]
            )

        if start_date > end_date:
            st.error("Start Date cannot be greater than End Date")
            st.stop()
            

        cursor.execute("""
            SELECT
                COUNT(DISTINCT CustomerID) AS Total_Customers,
                COUNT(DISTINCT InvoiceNo) AS Total_Orders,
                ROUND(SUM(Revenue), 2) AS Total_Revenue,
                ROUND(
                    SUM(Revenue) / COUNT(DISTINCT InvoiceNo), 2
                ) AS Average_Order_Value
            FROM online_retail
            WHERE DATE(InvoiceDate) BETWEEN %s AND %s
        """, (start_date, end_date))

        kpi = cursor.fetchone()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
          st.metric(
            label="👥 Total Customers",
            value=f"{kpi['Total_Customers']:,}"
        )

        with col2:
          st.metric(
            label="🛒 Total Orders",
            value=f"{kpi['Total_Orders']:,}"
        )

        with col3:
            st.metric(
              label="💰 Total Revenue",
              value=f"₹{kpi['Total_Revenue']:,.2f}"
       )

        with col4:
            st.metric(
                label="📊 Average Order Value",
                value=f"₹{kpi['Average_Order_Value']:,.2f}"
            )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Monthly Revenue Analysis")

            cursor.execute("""
                SELECT
                    DATE_FORMAT(InvoiceDate, '%Y-%m') AS Month,
                    ROUND(SUM(Revenue), 2) AS Revenue
                FROM online_retail
                WHERE DATE(InvoiceDate) BETWEEN %s AND %s
                GROUP BY DATE_FORMAT(InvoiceDate, '%Y-%m')
                ORDER BY Month
            """, (start_date, end_date))

            monthly_data = pd.DataFrame(cursor.fetchall())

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

            cursor.execute("""
                SELECT
                    Segment,
                    COUNT(CustomerID) AS Total_Customers
                FROM customer_rfm
                GROUP BY Segment
                ORDER BY Total_Customers DESC
            """)

            segment_data = pd.DataFrame(cursor.fetchall())

            fig2 = px.pie(
                segment_data,
                names="Segment",
                values="Total_Customers",
                hole=0.4,
                title="Customers by Segment"
            )

            st.plotly_chart(fig2, use_container_width=True)
    

     # =================================
     # OVERVIEW DATA TABLES
     # =================================

        st.divider()

        st.subheader("Detailed Business Analysis")

        col1, col2 = st.columns(2)

        # Monthly Revenue Details
        with col1:
            st.write("Monthly Revenue Details")

            st.dataframe(
                monthly_data,
                use_container_width=True,
                hide_index=True
            )

        # Customer Segment Details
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

        # Fetch Segment Data
        cursor.execute("""
            SELECT
                Segment,
                COUNT(CustomerID) AS Total_Customers,
                ROUND(SUM(Monetary), 2) AS Total_Revenue,
                ROUND(AVG(Monetary), 2) AS Average_Spending
            FROM customer_rfm
            GROUP BY Segment
            ORDER BY Total_Customers DESC
        """)

        all_segment_data = pd.DataFrame(cursor.fetchall())

        # =================================
        # SEGMENT FILTER
        # =================================

        st.subheader("Filter by Customer Segment")

        segment_options = ["All Segments"] + all_segment_data["Segment"].tolist()

        selected_segment = st.selectbox(
            "Select Segment",
            segment_options
        )

        if selected_segment == "All Segments":
            segment_data = all_segment_data.copy()
        else:
            segment_data = all_segment_data[
                all_segment_data["Segment"] == selected_segment
            ].copy()

        # =================================
        # SEGMENT KPIs
        # =================================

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

        # =================================
        # SEGMENT CHARTS
        # =================================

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

            st.plotly_chart(
                fig1,
                use_container_width=True
            )

        with col2:

            st.subheader("Revenue by Segment")

            fig2 = px.pie(
                segment_data,
                names="Segment",
                values="Total_Revenue",
                hole=0.4,
                title="Revenue Contribution by Segment"
            )

            st.plotly_chart(
                fig2,
                use_container_width=True
            )

        st.divider()

        # =================================
        # SEGMENT PERFORMANCE TABLE
        # =================================

        st.subheader("Segment Performance Summary")

        st.dataframe(
            segment_data,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # =================================
        # CUSTOMER DETAILS
        # =================================

        st.subheader("Customer Details")

        if selected_segment == "All Segments":

            cursor.execute("""
                SELECT
                    CustomerID,
                    Recency,
                    Frequency,
                    Monetary,
                    RFM_Score,
                    Segment
                FROM customer_rfm
                ORDER BY Monetary DESC
                LIMIT 100
            """)

        else:

            cursor.execute("""
                SELECT
                    CustomerID,
                    Recency,
                    Frequency,
                    Monetary,
                    RFM_Score,
                    Segment
                FROM customer_rfm
                WHERE Segment = %s
                ORDER BY Monetary DESC
                LIMIT 100
            """, (selected_segment,))

        customer_details = pd.DataFrame(cursor.fetchall())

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

        # =================================
        # DATE FILTER
        # =================================

        st.subheader("Filter by Date")

        cursor.execute("""
            SELECT
                MIN(DATE(InvoiceDate)) AS Min_Date,
                MAX(DATE(InvoiceDate)) AS Max_Date
            FROM online_retail
        """)

        date_range = cursor.fetchone()

        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Start Date",
                value=date_range["Min_Date"],
                min_value=date_range["Min_Date"],
                max_value=date_range["Max_Date"],
                key="purchase_start_date"
            )

        with col2:
            end_date = st.date_input(
                "End Date",
                value=date_range["Max_Date"],
                min_value=date_range["Min_Date"],
                max_value=date_range["Max_Date"],
                key="purchase_end_date"
            )

        if start_date > end_date:
            st.error("Start Date cannot be greater than End Date")
            st.stop()

        st.divider()

        # =================================
        # PURCHASE KPIs
        # =================================

        cursor.execute("""
            SELECT
                COUNT(DISTINCT InvoiceNo) AS Total_Orders,
                ROUND(SUM(Revenue), 2) AS Total_Revenue,
                COUNT(DISTINCT StockCode) AS Total_Products,
                SUM(Quantity) AS Total_Quantity
            FROM online_retail
            WHERE DATE(InvoiceDate) BETWEEN %s AND %s
        """, (start_date, end_date))

        purchase_kpi = cursor.fetchone()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "🛒 Total Orders",
                f"{purchase_kpi['Total_Orders']:,}"
            )

        with col2:
            st.metric(
                "💰 Total Revenue",
                f"₹{purchase_kpi['Total_Revenue']:,.2f}"
            )

        with col3:
            st.metric(
                "📦 Total Products",
                f"{purchase_kpi['Total_Products']:,}"
            )

        with col4:
            st.metric(
                "🔢 Total Quantity Sold",
                f"{purchase_kpi['Total_Quantity']:,}"
            )

        st.divider()

        # =================================
        # MONTHLY ORDERS AND REVENUE
        # =================================

        cursor.execute("""
            SELECT
                DATE_FORMAT(InvoiceDate, '%Y-%m') AS Month,
                COUNT(DISTINCT InvoiceNo) AS Total_Orders,
                ROUND(SUM(Revenue), 2) AS Total_Revenue
            FROM online_retail
            WHERE DATE(InvoiceDate) BETWEEN %s AND %s
            GROUP BY DATE_FORMAT(InvoiceDate, '%Y-%m')
            ORDER BY Month
        """, (start_date, end_date))

        monthly_data = pd.DataFrame(cursor.fetchall())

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

            st.plotly_chart(
                fig1,
                use_container_width=True
            )

        with col2:

            fig2 = px.line(
                monthly_data,
                x="Month",
                y="Total_Revenue",
                markers=True,
                title="Monthly Revenue"
            )

            st.plotly_chart(
                fig2,
                use_container_width=True
            )

        st.divider()

        # =================================
        # PRODUCT SEARCH
        # =================================

        st.subheader("Product Search")

        product_search = st.text_input(
            "Search Product by Name",
            placeholder="Enter product name..."
        )

        # =================================
        # TOP 10 PRODUCTS BY REVENUE
        # =================================

        st.subheader("Top 10 Products by Revenue")

        cursor.execute("""
            SELECT
                StockCode,
                Description,
                ROUND(SUM(Revenue), 2) AS Total_Revenue
            FROM online_retail
            WHERE DATE(InvoiceDate) BETWEEN %s AND %s
              AND Description IS NOT NULL
              AND Quantity > 0
              AND UnitPrice > 0
            GROUP BY StockCode, Description
            ORDER BY Total_Revenue DESC
            LIMIT 10
        """, (start_date, end_date))

        top_revenue = pd.DataFrame(cursor.fetchall())

        if product_search:
            top_revenue = top_revenue[
                top_revenue["Description"].str.contains(
                    product_search,
                    case=False,
                    na=False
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

            st.plotly_chart(
                fig3,
                use_container_width=True
            )

            st.dataframe(
                top_revenue,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No matching products found.")

        st.divider()

        # =================================
        # TOP 10 PRODUCTS BY QUANTITY
        # =================================

        st.subheader("Top 10 Products by Quantity Sold")

        cursor.execute("""
            SELECT
                StockCode,
                Description,
                SUM(Quantity) AS Total_Quantity
            FROM online_retail
            WHERE DATE(InvoiceDate) BETWEEN %s AND %s
              AND Description IS NOT NULL
              AND Quantity > 0
              AND UnitPrice > 0
            GROUP BY StockCode, Description
            ORDER BY Total_Quantity DESC
            LIMIT 10
        """, (start_date, end_date))

        top_quantity = pd.DataFrame(cursor.fetchall())

        if product_search:
            top_quantity = top_quantity[
                top_quantity["Description"].str.contains(
                    product_search,
                    case=False,
                    na=False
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

            st.plotly_chart(
                fig4,
                use_container_width=True
            )

            st.dataframe(
                top_quantity,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No matching products found.")

        st.divider()

        # =================================
        # MONTHLY PERFORMANCE TABLE
        # =================================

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

        # =================================
        # RETENTION FILTERS
        # =================================

        st.subheader("Retention Filters")

        cursor.execute("""
            SELECT DISTINCT Segment
            FROM customer_rfm
            ORDER BY Segment
        """)

        available_segments = [
            row["Segment"] for row in cursor.fetchall()
        ]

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

        # =================================
        # REPEAT VS ONE-TIME CUSTOMERS
        # =================================

        cursor.execute("""
            SELECT
                CASE
                    WHEN Frequency > 1 THEN 'Repeat Customers'
                    ELSE 'One-Time Customers'
                END AS Customer_Type,
                COUNT(CustomerID) AS Total_Customers
            FROM customer_rfm
            WHERE (%s = 'All Segments' OR Segment = %s)
            GROUP BY Customer_Type
        """, (selected_segment, selected_segment))

        retention_data = pd.DataFrame(cursor.fetchall())

        # =================================
        # RETENTION KPIs
        # =================================

        cursor.execute("""
            SELECT
                COUNT(*) AS Total_Customers,

                COALESCE(
                    SUM(CASE WHEN Frequency > 1 THEN 1 ELSE 0 END),
                    0
                ) AS Repeat_Customers,

                COALESCE(
                    SUM(CASE WHEN Frequency = 1 THEN 1 ELSE 0 END),
                    0
                ) AS One_Time_Customers,

                COALESCE(
                    SUM(CASE WHEN Recency >= %s THEN 1 ELSE 0 END),
                    0
                ) AS Inactive_Customers

            FROM customer_rfm
            WHERE (%s = 'All Segments' OR Segment = %s)
        """, (
            inactive_days,
            selected_segment,
            selected_segment
        ))

        retention_kpi = cursor.fetchone()

        total_customers = retention_kpi["Total_Customers"]
        repeat_customers = retention_kpi["Repeat_Customers"]

        repeat_rate = (
            (repeat_customers / total_customers) * 100
            if total_customers > 0 else 0
        )

        # =================================
        # KPI CARDS
        # =================================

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
                f"{retention_kpi['Inactive_Customers']:,}"
            )

        st.divider()

        # =================================
        # RETENTION CHART
        # =================================

        st.subheader("Repeat vs One-Time Customers")

        if not retention_data.empty:

            fig1 = px.pie(
                retention_data,
                names="Customer_Type",
                values="Total_Customers",
                hole=0.4,
                title="Customer Purchase Frequency"
            )

            st.plotly_chart(
                fig1,
                use_container_width=True
            )

        else:
            st.info("No customer data available for this segment.")

        st.divider()

        # =================================
        # INACTIVE CUSTOMER ANALYSIS
        # =================================

        st.subheader(
            f"Inactive Customers ({inactive_days}+ Days)"
        )

        cursor.execute("""
            SELECT
                CustomerID,
                LastPurchaseDate,
                Recency,
                Frequency,
                Monetary,
                Segment
            FROM customer_rfm
            WHERE Recency >= %s
              AND (%s = 'All Segments' OR Segment = %s)
              AND CAST(CustomerID AS CHAR) LIKE %s
            ORDER BY Recency DESC
            LIMIT 100
        """, (
            inactive_days,
            selected_segment,
            selected_segment,
            f"%{customer_search}%"
        ))

        inactive_data = pd.DataFrame(cursor.fetchall())

        st.write("Top 100 Inactive Customers")

        st.dataframe(
            inactive_data,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # =================================
        # AT-RISK CUSTOMER ANALYSIS
        # =================================

        st.subheader("At-Risk Customers")

        cursor.execute("""
            SELECT
                CustomerID,
                LastPurchaseDate,
                Recency,
                Frequency,
                Monetary,
                Segment
            FROM customer_rfm
            WHERE Segment IN (
                'At Risk',
                'Lost Customers',
                'Needs Attention'
            )
              AND (%s = 'All Segments' OR Segment = %s)
              AND CAST(CustomerID AS CHAR) LIKE %s
            ORDER BY Recency DESC
            LIMIT 100
        """, (
            selected_segment,
            selected_segment,
            f"%{customer_search}%"
        ))

        at_risk_data = pd.DataFrame(cursor.fetchall())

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

        # =================================
        # CUSTOMER FILTERS
        # =================================

        st.subheader("Customer Filters")

        cursor.execute("""
            SELECT DISTINCT Segment
            FROM customer_rfm
            ORDER BY Segment
        """)

        segment_options = [
            row["Segment"] for row in cursor.fetchall()
        ]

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

        # =================================
        # CUSTOMER KPIs
        # =================================

        cursor.execute("""
            SELECT
                COUNT(*) AS Total_Customers,
                COALESCE(SUM(Frequency), 0) AS Total_Orders,
                ROUND(COALESCE(SUM(Monetary), 0), 2) AS Total_Revenue
            FROM customer_rfm
            WHERE (%s = 'All Segments' OR Segment = %s)
              AND CAST(CustomerID AS CHAR) LIKE %s
        """, (
            selected_segment,
            selected_segment,
            f"%{customer_search}%"
        ))

        customer_kpi = cursor.fetchone()

        cursor.execute("""
            SELECT COUNT(DISTINCT Country) AS Total_Countries
            FROM online_retail
            WHERE CustomerID IN (
                SELECT CustomerID
                FROM customer_rfm
                WHERE (%s = 'All Segments' OR Segment = %s)
                  AND CAST(CustomerID AS CHAR) LIKE %s
            )
        """, (
            selected_segment,
            selected_segment,
            f"%{customer_search}%"
        ))

        country_kpi = cursor.fetchone()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "👥 Total Customers",
                f"{customer_kpi['Total_Customers']:,}"
            )

        with col2:
            st.metric(
                "🌍 Total Countries",
                f"{country_kpi['Total_Countries']:,}"
            )

        with col3:
            st.metric(
                "🛒 Total Orders",
                f"{customer_kpi['Total_Orders']:,}"
            )

        with col4:
            st.metric(
                "💰 Total Revenue",
                f"₹{customer_kpi['Total_Revenue']:,.2f}"
            )

        st.divider()

        # =================================
        # TOP 10 CUSTOMERS
        # =================================

        st.subheader("Top 10 Valuable Customers")

        cursor.execute("""
            SELECT
                CustomerID,
                Frequency AS Total_Orders,
                ROUND(Monetary, 2) AS Total_Revenue,
                Recency,
                Segment
            FROM customer_rfm
            WHERE (%s = 'All Segments' OR Segment = %s)
              AND CAST(CustomerID AS CHAR) LIKE %s
            ORDER BY Monetary DESC
            LIMIT 10
        """, (
            selected_segment,
            selected_segment,
            f"%{customer_search}%"
        ))

        top_customers = pd.DataFrame(cursor.fetchall())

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

                st.plotly_chart(
                    fig1,
                    use_container_width=True
                )

            with col2:

                fig2 = px.bar(
                    top_customers,
                    x="CustomerID",
                    y="Total_Orders",
                    title="Top Customers by Orders",
                    hover_data=["Segment", "Total_Revenue"],
                    text_auto=True
                )

                st.plotly_chart(
                    fig2,
                    use_container_width=True
                )

            st.subheader("Top Customer Details")

            st.dataframe(
                top_customers,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No matching customer found.")

        st.divider()

        # =================================
        # COUNTRY FILTER
        # =================================

        st.subheader("Country-wise Performance")

        cursor.execute("""
            SELECT DISTINCT Country
            FROM online_retail
            WHERE Country IS NOT NULL
            ORDER BY Country
        """)

        country_options = [
            row["Country"] for row in cursor.fetchall()
        ]

        selected_country = st.selectbox(
            "Select Country",
            ["All Countries"] + country_options
        )

        # =================================
        # COUNTRY PERFORMANCE QUERY
        # =================================

        cursor.execute("""
            SELECT
                Country,
                COUNT(DISTINCT CustomerID) AS Total_Customers,
                COUNT(DISTINCT InvoiceNo) AS Total_Orders,
                ROUND(SUM(Revenue), 2) AS Total_Revenue
            FROM online_retail
            WHERE Country IS NOT NULL
              AND (%s = 'All Countries' OR Country = %s)
              AND CustomerID IN (
                  SELECT CustomerID
                  FROM customer_rfm
                  WHERE (%s = 'All Segments' OR Segment = %s)
                    AND CAST(CustomerID AS CHAR) LIKE %s
              )
            GROUP BY Country
            ORDER BY Total_Revenue DESC
            LIMIT 15
        """, (
            selected_country,
            selected_country,
            selected_segment,
            selected_segment,
            f"%{customer_search}%"
        ))

        country_data = pd.DataFrame(cursor.fetchall())

        # =================================
        # COUNTRY REVENUE CHART
        # =================================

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

            st.plotly_chart(
                fig3,
                use_container_width=True
            )

            st.divider()

            # =================================
            # COUNTRY CUSTOMER DISTRIBUTION
            # =================================

            st.subheader("Country-wise Customer Distribution")

            fig4 = px.bar(
                country_data,
                x="Country",
                y="Total_Customers",
                title="Customers by Country",
                text_auto=True
            )

            st.plotly_chart(
                fig4,
                use_container_width=True
            )

            st.divider()

            # =================================
            # COUNTRY DETAILS TABLE
            # =================================

            st.subheader("Country Performance Details")

            st.dataframe(
                country_data,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No country data available for selected filters.")


    cursor.close()
    conn.close()

except Exception as e:
    st.error(f"Database Error: {e}")
