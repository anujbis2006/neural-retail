import numpy as np 
import pandas as pd 


def compute_rfm (df :pd .DataFrame )->pd .DataFrame :
    now =pd .Timestamp .today ()
    df =df .copy ()
    df ["transaction_date"]=pd .to_datetime (df ["transaction_date"])

    rfm =(
    df .groupby ("customer_id")
    .agg (
    recency =("transaction_date",lambda ts :(now -ts .max ()).days ),
    frequency =("invoice_no","nunique"),
    monetary =("unit_price",lambda x :(x *df .loc [x .index ,"quantity"]).sum ()),
    )
    .reset_index ()
    )

    rfm ["r_score"]=pd .qcut (
    rfm ["recency"].rank (method ="first"),5 ,labels =[5 ,4 ,3 ,2 ,1 ]
    ).astype (int )
    rfm ["f_score"]=pd .qcut (
    rfm ["frequency"].rank (method ="first"),5 ,labels =[1 ,2 ,3 ,4 ,5 ]
    ).astype (int )
    rfm ["m_score"]=pd .qcut (
    rfm ["monetary"].rank (method ="first"),5 ,labels =[1 ,2 ,3 ,4 ,5 ]
    ).astype (int )
    rfm ["rfm_score"]=rfm ["r_score"]+rfm ["f_score"]+rfm ["m_score"]
    rfm ["segment"]=pd .cut (
    rfm ["rfm_score"],
    bins =[0 ,5 ,8 ,11 ,15 ],
    labels =["At-Risk","Need Attention","Loyal","Champions"],
    include_lowest =True ,
    )
    return rfm 


def compute_demand_features (df :pd .DataFrame )->pd .DataFrame :
    df =df .copy ()
    df ["transaction_date"]=pd .to_datetime (df ["transaction_date"])
    df =df .sort_values (["sku_id","transaction_date"])

    grouped =(
    df .groupby (["sku_id",pd .Grouper (key ="transaction_date",freq ="D")])
    .agg (daily_demand =("quantity","sum"))
    .reset_index ()
    )
    grouped ["daily_demand"]=grouped ["daily_demand"].fillna (0 ).astype (int )
    grouped ["lag_1d"]=(
    grouped .groupby ("sku_id")["daily_demand"].shift (1 ).fillna (0 ).astype (int )
    )
    grouped ["lag_7d"]=(
    grouped .groupby ("sku_id")["daily_demand"].shift (7 ).fillna (0 ).astype (int )
    )
    grouped ["rolling_mean_14d"]=grouped .groupby ("sku_id")["daily_demand"].transform (
    lambda x :x .rolling (14 ,min_periods =1 ).mean ()
    )
    return grouped 


def add_weather_features (df :pd .DataFrame )->pd .DataFrame :
    df =df .copy ()
    np .random .seed (42 )
    df ["temperature_c"]=np .round (
    10 +12 *np .sin (np .arange (len (df ))/14.0 )+np .random .normal (0 ,2 ,len (df )),1 
    )
    df ["rain_mm"]=np .round (np .clip (np .random .normal (2.5 ,3.0 ,len (df )),0 ,None ),1 )
    df ["is_holiday"]=(np .random .rand (len (df ))<0.12 ).astype (int )
    return df 
