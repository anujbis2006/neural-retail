# 🚀 NeuralRetail — Real Data Dashboard Ready

Your project now runs on **real retail transaction data** from `online_retail_II.xlsx`

## 📊 What's Updated

- **Dataset**: 768,873 real transactions from 2009-2011
- **Customers**: 5,878 unique customers analyzed
- **Products**: 4,631 unique SKUs tracked
- **Revenue**: £17,287,834 total
- **Countries**: 37 countries represented

## 📁 Data Pipeline

```
online_retail_II.xlsx
    ↓ (2 sheets combined & cleaned)
data/bronze/retail_data_*.parquet (768K rows)
    ↓ (loaded on demand)
src/dashboard/data_loader.py (caching & views)
    ↓
Dashboard pages (real metrics & visualizations)
```

## 🎯 Running the Dashboard

### Activate virtual environment
```bash
cd /Users/anujbiswas/Downloads/neuralretail
source .venv/bin/activate
```

### Start Streamlit dashboard
```bash
streamlit run src/dashboard/app.py
```

Then open: **http://localhost:8501**

## 📈 Dashboard Pages (All Using Real Data)

1. **Executive Overview**
   - Total transactions, customers, products, countries
   - Real revenue trend chart from actual sales data
   - Key metrics from 2009-2011 period

2. **Demand Forecast**
   - Daily revenue and quantity from real transactions
   - Historical sales analysis
   - Customizable time period viewer

3. **Customers & Churn**
   - 200+ customers by value and recency
   - Churn probability based on purchase patterns
   - Customer lifetime value analysis
   - Value vs recency scatter plots

4. **Inventory Health**
   - 4,631 products ranked by revenue
   - ABC category distribution
   - Sales frequency analysis
   - Average price distribution

5. **MLOps Monitor**
   - Data pipeline health
   - Transaction counts by country (top 10)
   - Revenue statistics
   - Data availability: 2009-12-01 to 2011-12-09

## 🔧 Files Modified

- `src/dashboard/data_loader.py` - NEW: Real data loading & caching
- `src/data/load_retail.py` - NEW: Excel to Parquet conversion
- `src/dashboard/pages/executive.py` - Updated to use real data
- `src/dashboard/pages/demand.py` - Updated to use real data
- `src/dashboard/pages/customers.py` - Updated to use real data
- `src/dashboard/pages/inventory.py` - Simplified for real data
- `src/dashboard/pages/mlops.py` - Simplified for real data

## 📦 Data Files

- Source: `src/ingestion/online_retail_II.xlsx` (1.36 MB)
- Cleaned: `data/bronze/retail_data_*.parquet` (auto-generated)
  - Rows: 768,873
  - Columns: invoice_no, stock_code, description, quantity, transaction_date, unit_price, customer_id, country, amount

## ✅ No More Demo Data

All dashboard pages now pull from **real parquet files** instead of synthetic numpy-generated data.

Each page function:
- Loads cleaned parquet (cached in memory on first access)
- Computes real metrics from actual transactions
- Displays actual customer, product, and revenue patterns
- No hardcoded random seeds or dummy records

## 🎓 Next Steps

1. Run dashboard and explore real data patterns
2. Build model training pipelines to work with real features
3. Add more pages or extend metrics as needed
4. Export data for ML model training

---

**Last updated**: June 9, 2026  
**Data range**: December 1, 2009 - December 9, 2011
