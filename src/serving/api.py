import os 

from fastapi import Depends ,FastAPI ,Header ,HTTPException 
from pydantic import BaseModel ,Field 

API_KEYS =[
key .strip ()
for key in os .getenv ("API_KEYS","dev-key-12345").split (",")
if key .strip ()
]
app =FastAPI (title ="NeuralRetail API",version ="0.1.0")


def verify_api_key (x_api_key :str =Header (...,alias ="X-API-Key")):
    if x_api_key !=API_KEY :
        raise HTTPException (status_code =401 ,detail ="Invalid API key")
    return x_api_key 


class DemandRequest (BaseModel ):
    sku_id :str 
    forecast_days :int =Field (...,gt =0 ,le =90 )


class ChurnRequest (BaseModel ):
    customer_id :str 
    recency :int 
    frequency :int 
    monetary :float 
    r_score :int 
    f_score :int 
    m_score :int 
    freq_decay :float 
    avg_order_value :float 


class InventoryRequest (BaseModel ):
    sku_id :str 
    current_stock :int 
    daily_usage :int 
    lead_time_days :int 
    holding_cost :float 
    ordering_cost :float 


@app .get ("/")
def health ():
    return {"status":"ok","service":"NeuralRetail API"}


@app .post ("/predict/demand")
def predict_demand (request :DemandRequest ,api_key :str =Depends (verify_api_key )):
    forecast =[
    round (100 +10 *i +(i %3 )*4.3 )for i in range (request .forecast_days )
    ]
    return {
    "sku_id":request .sku_id ,
    "forecast_days":request .forecast_days ,
    "forecast":forecast ,
    }


@app .post ("/predict/churn")
def predict_churn (request :ChurnRequest ,api_key :str =Depends (verify_api_key )):
    score =min (max (0.1 ,0.4 +0.02 *request .recency -0.03 *request .frequency ),0.99 )
    return {"customer_id":request .customer_id ,"churn_probability":round (score ,3 )}


@app .post ("/inventory/reorder")
def inventory_reorder (
request :InventoryRequest ,api_key :str =Depends (verify_api_key )
):
    reorder_quantity =max (
    0 ,
    int (
    (request .daily_usage *request .lead_time_days *1.2 )-request .current_stock 
    ),
    )
    return {
    "sku_id":request .sku_id ,
    "reorder_quantity":reorder_quantity ,
    "recommended_order_value":round (reorder_quantity *request .holding_cost ,2 ),
    }
