# business_insights.py
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")   # use non-interactive backend so script runs headless and saves PNGs
import matplotlib.pyplot as plt
from itertools import combinations
from collections import Counter

# ---------------- setup folders ----------------
os.makedirs("outputs/plots", exist_ok=True)
os.makedirs("outputs/csv", exist_ok=True)

# ---------------- load data (robust) --------------
csv_path = "orders.csv"
if not os.path.exists(csv_path):
    raise FileNotFoundError(f"{csv_path} not found. Put orders.csv in project root.")

df = pd.read_csv(csv_path, parse_dates=["order_date"], infer_datetime_format=True)

# normalize column names to lower for resilience (but keep originals accessible)
df.columns = [c.strip() for c in df.columns]

# ---------------- ensure revenue & basic columns --------------
# handle a few naming variants
if "revenue" not in df.columns:
    if "price" in df.columns and "quantity" in df.columns:
        df["revenue"] = df["price"] * df["quantity"]
    elif "amount" in df.columns:
        df["revenue"] = df["amount"]
    elif "price" in df.columns:
        df["revenue"] = df["price"]
    else:
        df["revenue"] = 0.0  # fallback (should not happen)

# Ensure order_date is datetime
if not np.issubdtype(df["order_date"].dtype, np.datetime64):
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
if df["order_date"].isna().any():
    print("Warning: some order_date values could not be parsed to datetime.")

# ---------------- 1. Key KPIs ----------------
# Orders aggregated by order_id (one order may have multiple rows if multiple items)
order_totals = df.groupby("order_id")["revenue"].sum()
total_revenue = order_totals.sum()
total_orders = order_totals.shape[0]
unique_customers = df["customer_id"].nunique()
AOV = order_totals.mean() if total_orders else 0

# Repeat customers
cust_order_counts = df.groupby("customer_id")["order_id"].nunique()
repeat_customers = (cust_order_counts > 1).sum()
repeat_rate = repeat_customers / cust_order_counts.shape[0] if cust_order_counts.shape[0] else 0

# Avg basket size (items per order) — uses quantity if present
if "quantity" in df.columns:
    avg_basket_size = df.groupby("order_id")["quantity"].sum().mean()
else:
    avg_basket_size = df.groupby("order_id")["revenue"].size().mean()

# simple CLV/historical LTV per customer
clv = df.groupby("customer_id")["revenue"].sum()
avg_clv = clv.mean()

# Save KPI summary
kpis = {
    "total_revenue": total_revenue,
    "total_orders": total_orders,
    "unique_customers": unique_customers,
    "AOV": AOV,
    "repeat_rate": repeat_rate,
    "avg_basket_size": avg_basket_size,
    "avg_clv": avg_clv
}
kpi_df = pd.DataFrame.from_dict(kpis, orient="index", columns=["value"])
kpi_df.to_csv("outputs/csv/kpis.csv")
print("KPIs saved to outputs/csv/kpis.csv")
print(kpi_df)

# ---------------- 2. Revenue by category & orders per category ----------------
if "category" in df.columns:
    revenue_per_category = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
    orders_per_category = df["category"].value_counts()
    revenue_per_category.to_csv("outputs/csv/revenue_per_category.csv")
    orders_per_category.to_csv("outputs/csv/orders_per_category.csv")
    # save PNGs
    revenue_per_category.plot(kind="bar", figsize=(8,4))
    plt.title("Revenue per Category")
    plt.ylabel("Revenue")
    plt.tight_layout()
    plt.savefig("outputs/plots/revenue_per_category.png")
    plt.clf()

    orders_per_category.plot(kind="bar", figsize=(8,4), color="orange")
    plt.title("Orders per Category")
    plt.ylabel("Number of Orders")
    plt.tight_layout()
    plt.savefig("outputs/plots/orders_per_category.png")
    plt.clf()
    print("Category CSVs and plots saved.")
else:
    print("No 'category' column found — skipping category analysis.")

# ---------------- 3. Time-based analysis: hourly, day-of-week, monthly ----------------
df["day_of_week"] = df["order_date"].dt.day_name()
df["hour"] = df["order_date"].dt.hour
df["order_month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()

dow = df.groupby("day_of_week")["revenue"].sum().reindex(
    ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
).fillna(0)
dow.to_csv("outputs/csv/revenue_by_dow.csv")

hourly = df.groupby("hour")["revenue"].sum().fillna(0)
hourly.to_csv("outputs/csv/revenue_by_hour.csv")

monthly = df.groupby("order_month")["revenue"].sum().sort_index()
monthly.to_csv("outputs/csv/monthly_revenue.csv")
monthly_pct = monthly.pct_change().fillna(0)
monthly_pct.to_csv("outputs/csv/monthly_growth_pct.csv")

# Save plots
monthly.plot(kind="line", marker="o", figsize=(9,4))
plt.title("Monthly Revenue")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig("outputs/plots/monthly_revenue.png")
plt.clf()

dow.plot(kind="bar", figsize=(8,4))
plt.title("Revenue by Day of Week")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig("outputs/plots/revenue_by_dow.png")
plt.clf()

hourly.plot(kind="bar", figsize=(8,4))
plt.title("Revenue by Hour")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig("outputs/plots/revenue_by_hour.png")
plt.clf()

print("Time-based CSVs and plots saved.")

# ---------------- 4. Top customers & top 10% contribution ----------------
customer_revenue = df.groupby("customer_id")["revenue"].sum().sort_values(ascending=False)
customer_revenue.to_csv("outputs/csv/customer_revenue.csv")
top_n = max(1, int(0.1 * len(customer_revenue)))  # top 10%
top_customers_revenue = customer_revenue.head(top_n).sum()
top_contribution_pct = (top_customers_revenue / customer_revenue.sum()) * 100 if customer_revenue.sum() else 0

# save top customers plot
customer_revenue.head(10).plot(kind="bar", figsize=(10,4))
plt.title("Top 10 Customers by Revenue")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig("outputs/plots/top_customers.png")
plt.clf()

print(f"Top 10% customer contribution: {top_contribution_pct:.2f}%")
pd.Series({"top_10pct_contribution_pct": top_contribution_pct}).to_csv("outputs/csv/top_10pct_contribution.csv")

# ---------------- 5. Repeat customers analysis ----------------
repeat_summary = pd.DataFrame({
    "customer_id": cust_order_counts.index,
    "order_count": cust_order_counts.values
})
repeat_summary.to_csv("outputs/csv/customer_order_counts.csv")
print("Repeat customer summary saved.")

# ---------------- 6. Simple Cohort Retention (monthly cohorts) ----------------
first_purchase = df.groupby("customer_id")["order_date"].min().dt.to_period("M").dt.to_timestamp()
df = df.merge(first_purchase.rename("cohort_month"), on="customer_id", how="left")
df["active_month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()

cohort = df.groupby(["cohort_month","active_month"])["customer_id"].nunique().reset_index()
# calculate months since cohort (integer)
cohort["period_number"] = ((cohort["active_month"].dt.year - cohort["cohort_month"].dt.year) * 12 +
                           (cohort["active_month"].dt.month - cohort["cohort_month"].dt.month))
retention = cohort.pivot(index="cohort_month", columns="period_number", values="customer_id").fillna(0)
cohort_size = retention.iloc[:,0]
retention_pct = retention.div(cohort_size, axis=0).fillna(0)
retention_pct.to_csv("outputs/csv/retention_matrix.csv")

# Save heatmap (lightweight using imshow)
plt.figure(figsize=(10,6))
plt.imshow(retention_pct.values, aspect="auto", cmap="Blues", interpolation="nearest")
plt.colorbar(label="Retention rate")
yticks = [d.strftime("%Y-%m") for d in retention_pct.index]
plt.yticks(range(len(yticks)), yticks)
plt.xlabel("Months since cohort")
plt.ylabel("Cohort month")
plt.title("Customer Retention by Cohort")
plt.tight_layout()
plt.savefig("outputs/plots/retention_matrix.png")
plt.clf()

print("Cohort retention matrix saved.")

# ---------------- 7. Product affinity (lightweight pair counting) ----------------
product_col = None
for candidate in ["product", "product_name", "product_name", "item"]:
    if candidate in df.columns:
        product_col = candidate
        break

if product_col:
    order_products = df.groupby("order_id")[product_col].apply(lambda x: list(x.dropna()))
    pair_counts = Counter()
    for prods in order_products:
        # only count combos if order has >1 product
        if len(set(prods)) > 1:
            for a,b in combinations(sorted(set(prods)), 2):
                pair_counts[(a,b)] += 1
    top_pairs = pair_counts.most_common(50)
    pairs_df = pd.DataFrame([{"product_A":a,"product_B":b,"count":c} for (a,b),c in top_pairs])
    pairs_df.to_csv("outputs/csv/top_product_pairs.csv", index=False)
    print("Product affinity saved to outputs/csv/top_product_pairs.csv")
else:
    print("No product column found; skipping product affinity.")

# ---------------- 8. RFM (quartile scoring) ----------------
ref_date = df["order_date"].max() + pd.Timedelta(days=1)
rfm = df.groupby("customer_id").agg(
    Recency = ("order_date", lambda x: (ref_date - x.max()).days),
    Frequency = ("order_id", "nunique"),
    Monetary = ("revenue", "sum")
)
# Score by quartiles
r_labels = [4,3,2,1]  # low recency (recent buyer) -> high score
r_bins = pd.qcut(rfm["Recency"].rank(method="first"), q=4, labels=r_labels)
f_m_labels = [1,2,3,4]  # low->1, high->4
f_bins = pd.qcut(rfm["Frequency"].rank(method="first"), q=4, labels=f_m_labels)
m_bins = pd.qcut(rfm["Monetary"].rank(method="first"), q=4, labels=f_m_labels)
rfm["R"] = r_bins.astype(int)
rfm["F"] = f_bins.astype(int)
rfm["M"] = m_bins.astype(int)
rfm["RFM_Score"] = rfm[["R","F","M"]].sum(axis=1)
rfm.to_csv("outputs/csv/rfm_raw.csv")
print("RFM saved to outputs/csv/rfm_raw.csv")

# ---------------- 9. Auto insights (text) ----------------
top_cat = (revenue_per_category.idxmax() if "revenue_per_category" in locals() else "N/A")
top_cat_rev = (revenue_per_category.max() if "revenue_per_category" in locals() else 0)
insights = [
    f"Total revenue: {total_revenue:,.2f}",
    f"Total orders: {total_orders}",
    f"Unique customers: {unique_customers}",
    f"AOV: {AOV:,.2f}",
    f"Repeat rate: {repeat_rate:.2%}",
    f"Top category: {top_cat} (revenue {top_cat_rev:,.2f})",
    f"Top 10% customers contribution: {top_contribution_pct:.2f}%"
]
with open("outputs/csv/auto_insights.txt","w",encoding="utf-8") as f:
    f.write("\n".join(insights))
print("Auto insights saved to outputs/csv/auto_insights.txt")
print("\n".join(insights))

# Done
print("\nAll outputs written to outputs/csv and outputs/plots. Open the PNGs in VS Code explorer to view charts.")

