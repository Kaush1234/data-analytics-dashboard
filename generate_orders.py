import pandas as pd
import numpy as np

# reproducibility
np.random.seed(42)

# sample size
n = 1000  

# generate fake order data
order_id = np.arange(1, n+1)
customer_id = np.random.randint(1001, 1101, size=n)  # 100 unique customers
dates = pd.date_range(start="2023-01-01", end="2023-12-31", periods=n)
products = np.random.choice(["Laptop", "Mobile", "Headphones", "Shoes", "T-Shirt"], size=n)
categories = ["Electronics" if p in ["Laptop", "Mobile", "Headphones"] else "Fashion" for p in products]
quantity = np.random.randint(1, 5, size=n)
price = np.random.choice([500, 1000, 1500, 2000, 2500], size=n)

# create dataframe
orders = pd.DataFrame({
    "order_id": order_id,
    "customer_id": customer_id,
    "order_date": dates,
    "product": products,
    "category": categories,
    "quantity": quantity,
    "price": price
})

# total amount
orders["total"] = orders["quantity"] * orders["price"]

# save to CSV
orders.to_csv("orders.csv", index=False)

print("orders.csv created successfully with", n, "rows")
