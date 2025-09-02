import pandas as pd
df = pd.read_csv("orders.csv")
print("first 5 rows:")
print(df.head())
print("\nDataset info:")
print(df.info())
print("\nSummary Statistics:")
print(df.describe())
print("\nOrders per category:")
print(df['category'].value_counts())

print("Column names:", df.columns.tolist())
print(df.head())
# Create a revenue column if not already present
df["revenue"] = df["price"] * df["quantity"]

# Now group by category
print("\nRevenue per category:")
print(df.groupby("category")["revenue"].sum())
# order per category
print("\nNumber of orders per category: ")
print(df["category"].value_counts())
#Daily Sales Trend
df["order_date"] = pd.to_datetime(df["order_date"]) 
print("\nDaily revenue trend:")
print(df.groupby(df["order_date"].dt.date)["price"].sum())
#Top Customers
print("\ntop 5 customers by revenue:")
print(df.groupby("customer_id")["price"].sum().sort_values(ascending=False).head())

# visualize the data by the help of matplotlib & seaborn
# revenue per category(bar chart)
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt

# Revenue per category
revenue_per_category = df.groupby("category")["price"].sum()
revenue_per_category.plot(kind="bar", figsize=(8,5))
plt.title("Revenue per Category")
plt.xlabel("Category")
plt.ylabel("Revenue")
plt.show()   # <-- add parentheses

# Number of orders per category (bar chart)
orders_per_category = df["category"].value_counts()
orders_per_category.plot(kind="bar", color="orange", figsize=(8,5))
plt.title("Number of Orders per Category")
plt.xlabel("Category")
plt.ylabel("Number of Orders")
plt.show()   # <-- add parentheses

# Revenue trend over time (line chart)
revenue_over_time = df.groupby("order_date")["price"].sum()
revenue_over_time.plot(kind="line", figsize=(10,5))
plt.title("Revenue Over Time")
plt.xlabel("Order Date")
plt.ylabel("Revenue")
plt.show()   # <-- add parentheses

avg_order_value = df.groupby("order_date")["price"].mean()
avg_order_value.plot(kind="line", figsize=(10,5), color="red")
plt.title("Average Order Value Over Time")
plt.xlabel("Order Date")
plt.ylabel("Avg Order Value")
plt.show()
avg_order_value = df.groupby("order_date")["price"].mean()
avg_order_value.plot(kind="line", figsize=(10,5), color="red")
plt.title("Average Order Value Over Time")
plt.xlabel("Order Date")
plt.ylabel("Avg Order Value")
plt.show()

 # --- Top 5 customers by revenue ---
top_customers = df.groupby("customer_id")["price"].sum().sort_values(ascending=False).head(5)
print("Top 5 customers by revenue:")
print(top_customers)

# --- Save summary data into CSV files ---
revenue_per_category.to_csv("revenue_per_category.csv")
orders_per_category.to_csv("orders_per_category.csv")
top_customers.to_csv("top_customers.csv")

