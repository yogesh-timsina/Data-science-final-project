import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

import joblib
import pandas as pd
import streamlit as st
from src.utils import ROOT, load_data, daily_sales, forecast

st.set_page_config(page_title="Pizza Sales Dashboard", page_icon="🍕", layout="wide")
data = st.cache_data(load_data)()

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
dates = st.sidebar.date_input("Date range", (data.order_date.min(), data.order_date.max()))
cats = st.sidebar.multiselect("Category", sorted(data.pizza_category.unique()))
sizes = st.sidebar.multiselect("Size", sorted(data.pizza_size.unique()))

df = data
if len(dates) == 2:
    df = df[df.order_date.dt.date.between(*dates)]
if cats:
    df = df[df.pizza_category.isin(cats)]
if sizes:
    df = df[df.pizza_size.isin(sizes)]

st.title("🍕 Pizza Sales Dashboard")
if df.empty:
    st.warning("No sales match these filters.")
    st.stop()

# ---------- Key numbers ----------
orders = df.order_id.nunique()
revenue = df.total_price.sum()
cards = {"Revenue": f"{revenue:,.0f}", "Orders": f"{orders:,}",
         "Pizzas sold": f"{df.quantity.sum():,}", "Avg order value": f"{revenue / orders:,.2f}"}
for col, (label, value) in zip(st.columns(4), cards.items()):
    with col.container(border=True):
        st.metric(label, value)

overview, products, predict, together = st.tabs(
    ["📈 Overview", "🍕 Products", "🔮 Forecast", "🛒 Bought together"])

with overview:
    st.subheader("Monthly revenue")
    st.bar_chart(df.groupby(df.order_date.dt.strftime("%Y-%m")).total_price.sum())
    left, right = st.columns(2)
    left.subheader("Pizzas by hour")
    left.bar_chart(df.groupby("hour").quantity.sum())
    right.subheader("Revenue by category")
    right.bar_chart(df.groupby("pizza_category").total_price.sum())

with products:
    menu = df.groupby("pizza_name").agg(Pizzas=("quantity", "sum"), Revenue=("total_price", "sum"))
    left, right = st.columns(2)
    left.subheader("Top 10 by revenue")
    left.bar_chart(menu.Revenue.nlargest(10), horizontal=True)
    right.subheader("Bottom 10 by revenue")
    right.bar_chart(menu.Revenue.nsmallest(10), horizontal=True)
    st.dataframe(menu.sort_values("Revenue", ascending=False))
    st.download_button("Download table (CSV)", menu.to_csv(), "pizza_summary.csv")

with predict:
    path = ROOT / "models" / "sales_model.joblib"
    days = st.slider("Days to forecast", 1, 14, 7)
    st.caption("Uses all sales data. Sidebar filters do not apply here.")
    if not path.exists():
        st.info("No model yet. Create it first, then refresh this page.")
    else:
        try:
            result = forecast(joblib.load(path), daily_sales(data), days).round()
            st.line_chart(result)
            st.dataframe(pd.DataFrame({"Date": result.index.date, "Pizzas": result.values}),
                         hide_index=True)
        except Exception as e:
            st.error(f"Could not run the model: {e}")

with together:
    pizza = st.selectbox("When a customer orders", sorted(data.pizza_name.unique()))
    ids = data.loc[data.pizza_name == pizza, "order_id"]
    others = data[data.order_id.isin(ids) & (data.pizza_name != pizza)]
    share = others.groupby("pizza_name").order_id.nunique().nlargest(5) / ids.nunique() * 100
    st.write("Share of those orders that also include:")
    st.bar_chart(share.rename("% of orders"), horizontal=True)
