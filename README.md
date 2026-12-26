# AI Sales Intelligence
Pizza sales analysis, daily demand forecasting, order segmentation, recommendations and anomaly detection.

## Run
1. `pip install -r requirements.txt`
2. Put the cleaned file at `data/processed/pizza_sales_cleaned.csv`
3. Run notebooks 03 to 08 in order (keep your own 01 and 02 in `notebooks/`)
4. `streamlit run app/streamlit_app.py`

## Limitations
- No customer ID, so segmentation is of orders.
- Days without records count as zero sales.
- Forecasts beyond one day build on earlier predictions, so error can grow.
