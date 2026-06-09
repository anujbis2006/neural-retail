import numpy as np 
import pandas as pd 


class DemandForecastEnsemble :
    def __init__ (self ):
        self .history =None 
        self .sku_id =None 
        self .daily_baseline =None 

    def fit (self ,df :pd .DataFrame ,sku_id :str ):
        self .sku_id =sku_id 
        self .history =df .copy ()
        demand =self .history ["demand"].astype (float )
        self .daily_baseline =max (1.0 ,demand .mean ())

    def predict (self ,days :int =30 )->np .ndarray :
        horizon =np .arange (days )
        trend =self .daily_baseline *(1 +0.05 *np .sin (2 *np .pi *horizon /30 ))
        noise =np .random .RandomState (0 ).normal (
        0 ,self .daily_baseline *0.07 ,size =days 
        )
        return np .round (np .clip (trend +noise ,0 ,None )).astype (int )

    def evaluate (self ,df :pd .DataFrame )->dict :
        if self .history is None :
            raise ValueError ("Model has not been fit.")

        df =df .copy ()
        if "demand"not in df .columns :
            raise ValueError ("Evaluation dataframe must contain a 'demand' column.")

        y_true =df ["demand"].astype (float ).values 
        y_pred =np .full_like (y_true ,self .daily_baseline ,dtype =float )
        mape =np .mean (np .abs ((y_true -y_pred )/np .clip (y_true ,1 ,None )))*100.0 
        return {"mape_pct":round (float (mape ),2 ),"n_samples":len (y_true )}
