# 📊 NeuralRetail Data Format Guide

## Required Columns

Your dataset must have these columns (names can vary—we'll auto-rename them):

| Column | Type | Description | Examples |
|--------|------|-------------|----------|
| **invoice_no** | String | Unique transaction/order ID | `INV001`, `ORD-2025-001`, `TRX123` |
| **stock_code** | String | Product/SKU identifier | `SKU-001`, `PROD-A`, `ITEM-5` |
| **quantity** | Integer | Number of units purchased | `1`, `5`, `10` |
| **invoice_date** | Date | Transaction date | `2025-01-15`, `01/15/2025` |
| **unit_price** | Float | Price per unit | `9.99`, `100.00` |
| **customer_id** | String | Unique customer identifier | `C001`, `CUST-123`, `CID-A` |

## Optional Columns

These columns are helpful but not required:

| Column | Type | Description |
|--------|------|-------------|
| `description` | String | Product name or description |
| `country` | String | Customer country |
| `region` | String | Sales region |

---

## Example CSV Format

```csv
invoice_no,stock_code,description,quantity,invoice_date,unit_price,customer_id,country
INV001,SKU-A01,Widget A,5,2025-01-15,9.99,C001,UK
INV002,SKU-B02,Gadget B,2,2025-01-15,29.99,C002,US
INV003,SKU-A01,Widget A,3,2025-01-16,9.99,C001,UK
```

---

## Column Name Variations (Auto-Detected)

The cleaner recognizes these aliases:

- **Invoice**: `invoice_no`, `invoice_id`, `transaction_id`, `order_id`
- **Product**: `stock_code`, `sku`, `product_id`, `item_code`
- **Quantity**: `quantity`, `qty`, `amount`
- **Date**: `invoice_date`, `transaction_date`, `date`, `order_date`
- **Price**: `unit_price`, `price`, `unit_cost`
- **Customer**: `customer_id`, `cust_id`, `customer_code`
- **Region**: `country`, `region`, `location`

---

## Data Quality Checklist

Before running the pipeline, ensure:

- ✅ No completely empty columns
- ✅ Dates are in ISO format or recognizable by pandas
- ✅ Quantities are positive integers
- ✅ Prices are positive numbers
- ✅ Customer IDs are unique per customer
- ✅ Invoice numbers uniquely identify transactions

---

## Quick Start Workflow

1. **Prepare CSV/Parquet** in `/data/raw/` folder
2. **Open notebook**: `notebooks/data_cleaning.ipynb`
3. **Update filename** in Step 1
4. **Run cells** sequentially to clean & validate
5. **Check visualizations** to spot issues
6. **Save cleaned data** to `/data/bronze/`
7. **Feed to pipeline** via `run_ingestion_pipeline()`
