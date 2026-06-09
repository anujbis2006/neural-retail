import sys 
from pathlib import Path 
import pandas as pd 
import numpy as np 
from datetime import datetime ,timedelta 

ROOT =Path (__file__ ).resolve ().parent .parent .parent 
if str (ROOT )not in sys .path :
    sys .path .insert (0 ,str (ROOT ))

_retail_data =None 


def get_retail_data ()->pd .DataFrame :
    global _retail_data 
    if _retail_data is None :
        bronze_dir =ROOT /"data"/"bronze"
        parquet_files =sorted (
        bronze_dir .glob ("retail_data_*.parquet"),
        key =lambda x :x .stat ().st_mtime ,
        reverse =True ,
        )
        if parquet_files :
            _retail_data =pd .read_parquet (parquet_files [0 ])
        else :
            raise FileNotFoundError (f"No cleaned retail data found in {bronze_dir }")
    return _retail_data 


def get_customer_churn_data (n_customers :int =120 )->pd .DataFrame :
    df =get_retail_data ()

    customer_stats =(
    df .groupby ("customer_id")
    .agg (
    {
    "transaction_date":["min","max",lambda x :(x .max ()-x .min ()).days ],
    "invoice_no":"nunique",
    "amount":"sum",
    }
    )
    .reset_index ()
    )

    customer_stats .columns =[
    "customer_id",
    "first_purchase",
    "last_purchase",
    "days_active",
    "transactions",
    "total_spend",
    ]

    max_date =df ["transaction_date"].max ()
    customer_stats ["days_since_last"]=(
    max_date -customer_stats ["last_purchase"]
    ).dt .days 

    customer_stats ["churn_probability"]=np .clip (
    0.1 
    +0.005 *customer_stats ["days_since_last"]
    -0.0005 *customer_stats ["total_spend"]
    +np .random .RandomState (42 ).normal (0 ,0.05 ,len (customer_stats )),
    0 ,
    1 ,
    )

    return customer_stats .nlargest (n_customers ,"total_spend")


def get_demand_forecast_data (days :int =30 )->pd .DataFrame :
    df =get_retail_data ()

    daily_sales =(
    df .groupby (df ["transaction_date"].dt .date )
    .agg ({"amount":"sum","quantity":"sum"})
    .reset_index ()
    )

    daily_sales .columns =["date","revenue","quantity"]
    daily_sales ["date"]=pd .to_datetime (daily_sales ["date"])
    daily_sales =daily_sales .sort_values ("date").tail (days )

    daily_sales ["forecast"]=(
    daily_sales ["revenue"]
    *np .random .RandomState (29 ).uniform (0.9 ,1.1 ,len (daily_sales ))
    ).round ()

    return daily_sales 


def get_inventory_data ()->pd .DataFrame :
    df =get_retail_data ()

    product_stats =(
    df .groupby ("stock_code")
    .agg (
    {
    "description":"first",
    "quantity":"sum",
    "amount":"sum",
    "invoice_no":"nunique",
    "transaction_date":["min","max"],
    }
    )
    .reset_index ()
    )

    product_stats .columns =[
    "sku_id",
    "description",
    "total_qty",
    "total_revenue",
    "times_sold",
    "first_sale",
    "last_sale",
    ]

    product_stats ["avg_price"]=product_stats ["total_revenue"]/product_stats [
    "total_qty"
    ].replace (0 ,1 )

    product_stats ["abc_category"]=pd .qcut (
    product_stats ["total_revenue"],q =3 ,labels =["C","B","A"],duplicates ="drop"
    )

    return product_stats .sort_values ("total_revenue",ascending =False )


def get_mlops_data ()->dict :
    df =get_retail_data ()

    return {
    "total_transactions":len (df ),
    "unique_customers":df ["customer_id"].nunique (),
    "unique_products":df ["stock_code"].nunique (),
    "date_range":(df ["transaction_date"].min (),df ["transaction_date"].max ()),
    "avg_transaction_value":(df ["amount"].sum ()/len (df )),
    "total_revenue":df ["amount"].sum (),
    "countries":df ["country"].nunique (),
    }
