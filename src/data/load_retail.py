import pandas as pd 
import numpy as np 
from pathlib import Path 
import time 


def load_and_clean_retail_data (excel_path :str )->pd .DataFrame :
    sheet1 =pd .read_excel (excel_path ,sheet_name ="Year 2009-2010")
    sheet2 =pd .read_excel (excel_path ,sheet_name ="Year 2010-2011")

    df =pd .concat ([sheet1 ,sheet2 ],ignore_index =True )

    df =df .rename (
    columns ={
    "Invoice":"invoice_no",
    "StockCode":"stock_code",
    "Description":"description",
    "Quantity":"quantity",
    "InvoiceDate":"transaction_date",
    "Price":"unit_price",
    "Customer ID":"customer_id",
    "Country":"country",
    }
    )

    df =df .dropna (subset =["customer_id","stock_code","transaction_date"])

    df ["customer_id"]=df ["customer_id"].astype (int ).astype (str )
    df ["stock_code"]=df ["stock_code"].astype (str )
    df ["invoice_no"]=df ["invoice_no"].astype (str )
    df ["description"]=df ["description"].fillna ("Unknown Product")

    df =df [(df ["quantity"]>0 )&(df ["unit_price"]>0 )]

    df =df .drop_duplicates (
    subset =["invoice_no","stock_code","customer_id","transaction_date"]
    )

    df ["amount"]=df ["quantity"]*df ["unit_price"]

    return df 


def save_retail_data (df :pd .DataFrame )->str :
    root_dir =Path (__file__ ).resolve ().parent .parent 
    output_dir =root_dir /"data"/"bronze"
    output_dir .mkdir (parents =True ,exist_ok =True )
    output_path =output_dir /f"retail_data_{int (time .time ())}.parquet"
    df .to_parquet (output_path ,index =False )
    return str (output_path )


if __name__ =="__main__":
    df =load_and_clean_retail_data ("src/ingestion/online_retail_II.xlsx")
    path =save_retail_data (df )
    print (f"Cleaned {len (df ):,} rows")
    print (f"Saved to {path }")
    print (f'Unique customers: {df ["customer_id"].nunique ():,}')
    print (f'Unique products: {df ["stock_code"].nunique ():,}')
    print (
    f'Date range: {df ["transaction_date"].min ()} to {df ["transaction_date"].max ()}'
    )
