# E‑Commerce Sales & Inventory Analytics Dashboard (Starter)

Lightweight, laptop‑friendly **data analytics project** built with **Python + Streamlit + Pandas**.

## Features
- Sales analytics (daily trends, top products, KPIs)
- Customer analytics (**RFM segmentation**)
- Inventory analytics (**stock left**, **sales velocity**, **days to stockout**, **reorder suggestions**)
- Works on small machines; no heavy libraries required.

## Project Structure
```
ecom_analytics_starter/
├─ app.py
├─ data/
│  ├─ orders.csv
│  └─ products.csv
├─ requirements.txt
└─ README.md
```

## Quickstart

1) **Create a virtual environment** (recommended)
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

2) **Install dependencies**
```bash
pip install -r requirements.txt
```

3) **Run the app**
```bash
streamlit run app.py
```

4) **Open in browser**
Streamlit will print a local URL (usually http://localhost:8501).

## Using Your Own Data
- Replace files in `data/` with your datasets **using the same columns** as the sample CSVs.
- `orders.csv` columns: `order_id, order_date, customer_id, product_id, product_name, category, quantity, unit_price`
- `products.csv` columns: `product_id, product_name, category, unit_price, initial_stock, reorder_level`

## Deployment (Free)
- **Streamlit Community Cloud**: Push this folder to a GitHub repo, then deploy from the repo.
- Or **Hugging Face Spaces** (Streamlit).

## Notes
- Synthetic sample data covers ~180 days, ~240 customers, ~48 products.
- RFM is scored by quartiles (simple & robust). Inventory velocity uses the last 30 days by default.