from dataclasses import dataclass 


@dataclass 
class InventoryRecommendation :
    sku_id :str 
    reorder_quantity :int 
    reorder_point :int 
    safety_stock :int 
    recommended_order_value :float 


def compute_eoq (annual_demand :float ,ordering_cost :float ,holding_cost :float )->int :
    if annual_demand <=0 or holding_cost <=0 :
        return 0 
    eoq =(2 *annual_demand *ordering_cost /holding_cost )**0.5 
    return int (round (eoq ))


def compute_reorder_point (
daily_usage :float ,lead_time_days :int ,safety_stock :float 
)->int :
    return int (round (daily_usage *lead_time_days +safety_stock ))


def build_reorder_recommendation (
sku_id :str ,
current_stock :int ,
daily_usage :int ,
lead_time_days :int ,
holding_cost :float ,
ordering_cost :float ,
)->InventoryRecommendation :
    safety_stock =int (round (1.65 *daily_usage *(lead_time_days **0.5 )))
    reorder_point =compute_reorder_point (daily_usage ,lead_time_days ,safety_stock )
    reorder_quantity =max (
    0 ,reorder_point +int (round (daily_usage *2 ))-current_stock 
    )
    recommended_order_value =round (reorder_quantity *holding_cost ,2 )
    return InventoryRecommendation (
    sku_id =sku_id ,
    reorder_quantity =reorder_quantity ,
    reorder_point =reorder_point ,
    safety_stock =safety_stock ,
    recommended_order_value =recommended_order_value ,
    )
