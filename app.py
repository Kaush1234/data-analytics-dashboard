import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="📊 E-Commerce Analytics Dashboard", layout="wide")

st.title("📊 E-Commerce Analytics Dashboard")

# File uploads
orders_file = st.file_uploader("Upload Orders CSV", type="csv")
products_file = st.file_uploader("Upload Products CSV", type="csv")

if orders_file and products_file:
    orders = pd.read_csv(orders_file)
    products = pd.read_csv(products_file)

    st.write("✅ Files Uploaded Successfully!")

    # Merge Orders with Products to calculate Sales
    merged = orders.merge(products, on="product_id", how="left")
    merged["sales"] = merged["quantity"] * merged["price"]
    merged["order_date"] = pd.to_datetime(merged["order_date"], errors="coerce")

    # 🔹 KPIs
    total_sales = merged["sales"].sum()
    total_orders = merged["order_id"].nunique()
    avg_order_value = total_sales / total_orders if total_orders > 0 else 0
    total_customers = merged["customer_id"].nunique()
    total_qty = merged["quantity"].sum()

    customer_order_counts = merged.groupby("customer_id")["order_id"].nunique()
    repeat_customers = (customer_order_counts > 1).sum()
    repeat_customer_pct = (repeat_customers / total_customers * 100) if total_customers > 0 else 0

    avg_qty_per_order = total_qty / total_orders if total_orders > 0 else 0
    sales_per_customer = total_sales / total_customers if total_customers > 0 else 0
    top_category = merged.groupby("category")["sales"].sum().idxmax()
    top_product = merged.groupby("product_name")["sales"].sum().idxmax()

    # 🔹 Display KPIs (numbers)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Sales", f"${total_sales:,.0f}")
    col2.metric("Total Orders", total_orders)
    col3.metric("Avg. Order Value", f"${avg_order_value:,.2f}")
    col4.metric("Total Customers", total_customers)

    col5, col6, col7, col8 = st.columns(4)
    col5.metric("Total Quantity Sold", f"{total_qty:,}")
    col6.metric("Repeat Customer %", f"{repeat_customer_pct:.2f}%")
    col7.metric("Avg Qty per Order", f"{avg_qty_per_order:.2f}")
    col8.metric("Sales per Customer", f"${sales_per_customer:,.2f}")

    col9, col10 = st.columns(2)
    col9.metric("Top Category by Sales", top_category)
    col10.metric("Top Product by Sales", top_product)

    st.markdown("---")

    # 📊 KPI GRAPHS

    # 🔹 Sales Distribution by Category (Pie Chart)
    sales_by_category = merged.groupby("category")["sales"].sum().reset_index()
    fig_pie = px.pie(sales_by_category, names="category", values="sales",
                     title="📦 Sales Share by Category", hole=0.4)
    st.plotly_chart(fig_pie, use_container_width=True)

    # 🔹 Orders by Customer (Top 10)
    orders_by_customer = merged.groupby("customer_id")["order_id"].nunique().nlargest(10).reset_index()
    fig_customer_orders = px.bar(orders_by_customer, x="customer_id", y="order_id",
                                 title="👥 Top 10 Customers by Orders")
    st.plotly_chart(fig_customer_orders, use_container_width=True)

    # 🔹 Quantity Sold Distribution (Histogram)
    fig_qty = px.histogram(merged, x="quantity", nbins=20,
                           title="📊 Distribution of Quantities per Order")
    st.plotly_chart(fig_qty, use_container_width=True)

    # 🔹 Sales Over Time (already present, kept here)
    sales_over_time = merged.groupby("order_date")["sales"].sum().reset_index()
    fig_time = px.line(sales_over_time, x="order_date", y="sales",
                       title="📈 Sales Over Time")
    st.plotly_chart(fig_time, use_container_width=True)

    # 🔹 Top Products by Sales (already present, improved)
    top_products = merged.groupby("product_name")["sales"].sum().nlargest(10).reset_index()
    fig_products = px.bar(top_products, x="product_name", y="sales",
                          title="🏆 Top 10 Products by Sales")
    st.plotly_chart(fig_products, use_container_width=True)

else:
    st.info("👆 Please upload both **Orders CSV** and **Products CSV** to get started.")
