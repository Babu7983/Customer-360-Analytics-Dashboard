
# Customer 360° Intelligence & Retention Analytics

## Project Overview

Customer 360° Intelligence & Retention Analytics is a data analytics project designed to analyze customer purchasing behaviour, identify valuable customer segments, and understand customer retention patterns.

The project uses Python, SQL, MySQL, and Streamlit to clean, process, analyze, and visualize retail transaction data through an interactive dashboard.

## Project Objectives

- Analyze customer purchasing behaviour.
- Identify valuable customers using RFM Analysis.
- Segment customers based on Recency, Frequency, and Monetary values.
- Identify inactive and at-risk customers.
- Analyze repeat and one-time customers.
- Understand country-wise revenue and customer distribution.
- Provide business insights to support data-driven decisions.

## Dataset

**Dataset:** Online Retail Dataset

**Source:** UCI Machine Learning Repository

**Dataset Period:** December 2010 – December 2011

The dataset contains retail transaction information, including:

- InvoiceNo
- StockCode
- Description
- Quantity
- InvoiceDate
- UnitPrice
- CustomerID
- Country

## Tools & Technologies Used

- **Python:** Data cleaning and analysis
- **Pandas:** Data manipulation
- **NumPy:** Numerical operations
- **MySQL:** Database management and SQL analysis
- **SQL:** Business queries and data analysis
- **Streamlit:** Interactive dashboard development
- **Plotly:** Interactive charts and visualizations
- **VS Code:** Development environment

## Project Workflow

1. Dataset Collection
2. Data Cleaning and Preprocessing
3. Exploratory Data Analysis (EDA)
4. RFM Analysis and Customer Segmentation
5. MySQL Database Integration
6. SQL-Based Business Analysis
7. Interactive Dashboard Development
8. Dashboard Testing and Validation

## RFM Analysis

RFM Analysis was performed using three important customer metrics:

- **Recency:** How recently a customer made a purchase.
- **Frequency:** How frequently a customer purchased.
- **Monetary:** How much a customer spent.

Customers were scored and grouped into different segments to understand their purchasing behaviour and value.

## Dashboard Pages & Features

### 1. Overview
- Total Customers
- Total Orders
- Total Revenue
- Average Order Value
- Monthly Revenue Analysis
- Customer Segment Analysis
- Date Filters

### 2. Customer Segments
- Customer segmentation summary
- Customer distribution by segment
- Revenue by customer segment
- Segment-wise customer details
- Segment filter

### 3. Purchase Behaviour
- Monthly order analysis
- Monthly revenue analysis
- Top 10 products by revenue
- Top 10 products by quantity sold
- Date filters
- Product search

### 4. Retention Analysis
- Repeat and one-time customer analysis
- Repeat Customer Rate
- Inactive customer identification
- At-risk customer analysis
- Inactivity threshold filter
- Customer search

### 5. Customer Insights
- Top 10 customers by revenue
- Top 10 customers by orders
- Country-wise revenue analysis
- Country-wise customer distribution
- Customer and country filters

## Key Business Insights

The project helps businesses:

- Identify high-value customers.
- Understand customer purchasing patterns.
- Monitor repeat customer behaviour.
- Identify customers who have not purchased recently.
- Analyze revenue contribution across countries.
- Support customer retention and marketing strategies.

## Project Folder Structure

Customer_360_Analytics/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
│   └── customer_analysis.ipynb
│
├── src/
│   ├── data_cleaning.py
│   ├── rfm_analysis.py
│   └── load_to_mysql.py
│
├── sql/
│   └── customer_queries.sql
│
├── dashboard/
│   └── app.py
│
├── images/
│
├── requirements.txt
│
└── README.md

## How to Run the Project

### Step 1: Install Required Libraries

```bash
py -m pip install -r requirements.txt
```

### Step 2: Configure MySQL

- Create a MySQL database named `customer_360`.
- Create the required tables.
- Update MySQL connection credentials in the Python files.

### Step 3: Run the Dashboard

```bash
py -m streamlit run dashboard/app.py
```

The interactive dashboard will open in your browser.

## Conclusion

This project demonstrates an end-to-end data analytics workflow, including data cleaning, exploratory data analysis, RFM-based customer segmentation, SQL analysis, and interactive dashboard development.

It provides meaningful insights into customer behaviour, purchasing patterns, revenue performance, and retention opportunities.

---

**Project Name:** Customer 360° Intelligence & Retention Analytics

**Domain:** Data Analytics

**Developed Using:** Python | SQL | MySQL | Streamlit | Plotly
