"""
Data cleaning and preprocessing utilities for raw datasets.
"""

import pandas as pd 
import numpy as np 
from pathlib import Path 


def clean_dataset (df :pd .DataFrame ,verbose :bool =True )->pd .DataFrame :
    """
    Clean and standardize dataset columns.

    Expected columns:
    - invoice_no / invoice_id / transaction_id
    - stock_code / sku / product_id
    - quantity / qty
    - invoice_date / transaction_date / date
    - unit_price / price
    - customer_id / cust_id
    - country / region (optional)
    - description (optional)
    """

    initial_rows =len (df )

    column_mapping ={
    "invoice_id":"invoice_no",
    "transaction_id":"invoice_no",
    "sku":"stock_code",
    "product_id":"stock_code",
    "qty":"quantity",
    "transaction_date":"invoice_date",
    "date":"invoice_date",
    "price":"unit_price",
    "cust_id":"customer_id",
    "region":"country",
    }
    df =df .rename (columns =column_mapping )

    if verbose :
        print (f"Initial rows: {initial_rows }")
        print (f"Columns after mapping: {df .columns .tolist ()}")

    df =df .dropna (subset =["customer_id","stock_code","invoice_date"])
    df ["quantity"]=(
    pd .to_numeric (df ["quantity"],errors ="coerce").fillna (0 ).astype (int )
    )
    df ["unit_price"]=pd .to_numeric (df ["unit_price"],errors ="coerce").fillna (0.0 )

    df ["invoice_date"]=pd .to_datetime (df ["invoice_date"],errors ="coerce")
    df =df .dropna (subset =["invoice_date"])

    duplicates =df .duplicated (
    subset =["invoice_no","stock_code","customer_id","invoice_date"]
    ).sum ()
    df =df .drop_duplicates (
    subset =["invoice_no","stock_code","customer_id","invoice_date"]
    )

    if "description"not in df .columns :
        df ["description"]="Product"
    df ["description"]=df ["description"].fillna ("Unknown Product")

    if "country"not in df .columns :
        df ["country"]="Unknown"
    df ["country"]=df ["country"].fillna ("Unknown")

    df =df [(df ["quantity"]>0 )&(df ["unit_price"]>0 )]

    if verbose :
        print (f"Duplicates removed: {duplicates }")
        print (f"Final rows: {len (df )}")
        print (f"Missing values:\n{df .isna ().sum ()}")

    return df 


def load_and_clean_csv (csv_path :str ,verbose :bool =True )->pd .DataFrame :
    """Load CSV and apply cleaning."""
    df =pd .read_csv (csv_path ,low_memory =False )
    return clean_dataset (df ,verbose =verbose )


def load_and_clean_parquet (parquet_path :str ,verbose :bool =True )->pd .DataFrame :
    """Load Parquet and apply cleaning."""
    df =pd .read_parquet (parquet_path )
    return clean_dataset (df ,verbose =verbose )


def save_cleaned_data (df :pd .DataFrame ,output_path :str )->None :
    """Save cleaned data to parquet."""
    Path (output_path ).parent .mkdir (parents =True ,exist_ok =True )
    df .to_parquet (output_path ,index =False )
    print (f"✅ Cleaned data saved to {output_path }")


if __name__ =="__main__":

    import sys 

    if len (sys .argv )>1 :
        input_file =sys .argv [1 ]
        df =(
        load_and_clean_csv (input_file )
        if input_file .endswith (".csv")
        else load_and_clean_parquet (input_file )
        )
        output_file =input_file .replace (".csv","_cleaned.parquet").replace (
        ".parquet","_cleaned.parquet"
        )
        save_cleaned_data (df ,output_file )
