import time 
from pathlib import Path 

import numpy as np 
import pandas as pd 

EXPECTED_COLUMNS =[
"invoice_no",
"stock_code",
"description",
"quantity",
"invoice_date",
"unit_price",
"customer_id",
"country",
]


def _create_demo_data (n_rows :int =2000 )->pd .DataFrame :
    rng =np .random .default_rng (42 )
    invoice_dates =pd .date_range ("2025-01-01",periods =180 ,freq ="D")
    invoice_choices =rng .choice (invoice_dates ,size =n_rows )
    quantities =rng .integers (1 ,10 ,size =n_rows )
    unit_prices =np .round (rng .uniform (3.5 ,45.0 ,size =n_rows ),2 )

    return pd .DataFrame (
    {
    "invoice_no":[f"INV{1000 +i }"for i in range (n_rows )],
    "stock_code":[
    f"SKU-{rng .integers (1 ,3000 ):04d}"for _ in range (n_rows )
    ],
    "description":["Demo product"for _ in range (n_rows )],
    "quantity":quantities ,
    "invoice_date":invoice_choices ,
    "unit_price":unit_prices ,
    "customer_id":[
    f"C{rng .integers (1000 ,2000 ):05d}"for _ in range (n_rows )
    ],
    "country":rng .choice (
    ["United Kingdom","Germany","France","Spain"],size =n_rows 
    ),
    }
    )


def _dq_score (df :pd .DataFrame )->float :
    total =len (df )
    missing =df .isna ().any (axis =1 ).sum ()
    duplicates =df .duplicated (
    subset =["invoice_no","stock_code","customer_id","invoice_date"]
    ).sum ()
    score =100.0 -min (100.0 ,(missing *0.6 +duplicates *1.2 )/max (1 ,total )*100 )
    return round (max (0.0 ,min (100.0 ,score )),1 )


def run_ingestion_pipeline (source_file :str )->dict :
    start =time .time ()
    project_root =Path (__file__ ).resolve ().parents [2 ]
    source_path =Path (source_file )
    if not source_path .is_absolute ():
        source_path =(project_root /source_path ).resolve ()

    if source_path .exists ():
        if source_path .suffix .lower ()==".csv":
            df =pd .read_csv (
            source_path ,parse_dates =["invoice_date"],low_memory =False 
            )
        elif source_path .suffix .lower ()in {".parquet",".pq"}:
            df =pd .read_parquet (source_path )
        else :
            raise ValueError (f"Unsupported source format: {source_path .suffix }")
    else :
        df =_create_demo_data ()

    df =df .rename (columns ={"invoice_date":"transaction_date","stock_code":"sku_id"})
    if "transaction_date"not in df .columns :
        df ["transaction_date"]=pd .to_datetime (
        df .get ("invoice_date",pd .Timestamp ("today"))
        )
    else :
        df ["transaction_date"]=pd .to_datetime (df ["transaction_date"],errors ="coerce")

    df ["customer_id"]=df ["customer_id"].astype (str )
    df ["quantity"]=(
    pd .to_numeric (df ["quantity"],errors ="coerce").fillna (0 ).astype (int )
    )
    df ["unit_price"]=pd .to_numeric (df ["unit_price"],errors ="coerce").fillna (0.0 )
    df =df .dropna (subset =["customer_id","sku_id","transaction_date"])

    bronze_dir =project_root /"data"/"bronze"
    bronze_dir .mkdir (parents =True ,exist_ok =True )
    bronze_path =bronze_dir /f"bronze_{int (time .time ())}.parquet"
    df .to_parquet (bronze_path ,index =False )

    result ={
    "rows_loaded":len (df ),
    "dq_score":_dq_score (df ),
    "bronze_path":str (bronze_path .resolve ()),
    "elapsed_seconds":time .time ()-start ,
    }
    return result 
