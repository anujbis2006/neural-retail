import numpy as np 
import pandas as pd 
from sklearn .metrics import roc_auc_score 


class ChurnPredictor :
    def __init__ (self ):
        self .weights =None 

    def fit (self ,df :pd .DataFrame ,optimize :bool =True ):
        features =["recency","frequency","monetary","freq_decay","avg_order_value"]
        for feature in features :
            if feature not in df .columns :
                df [feature ]=0.0 

        self .weights ={
        "recency":0.012 ,
        "frequency":-0.08 ,
        "monetary":-0.0004 ,
        "freq_decay":0.75 ,
        "avg_order_value":-0.002 ,
        "bias":0.35 ,
        }
        return self 

    def predict_proba (self ,df :pd .DataFrame )->np .ndarray :
        if self .weights is None :
            raise ValueError ("Model has not been fit.")

        df =df .copy ()
        score =(
        self .weights ["bias"]
        +self .weights ["recency"]*df ["recency"].astype (float )
        +self .weights ["frequency"]*df ["frequency"].astype (float )
        +self .weights ["monetary"]*df ["monetary"].astype (float )
        +self .weights ["freq_decay"]*df ["freq_decay"].astype (float )
        +self .weights ["avg_order_value"]*df ["avg_order_value"].astype (float )
        )
        proba =1 /(1 +np .exp (-score ))
        return np .clip (proba ,0.01 ,0.99 )

    def evaluate (self ,df :pd .DataFrame )->dict :
        if "churned"not in df .columns :
            raise ValueError (
            "Evaluation dataframe must include a churned label column."
            )

        y_true =df ["churned"].astype (int ).to_numpy ()
        y_score =self .predict_proba (df )
        auc =(
        float (roc_auc_score (y_true ,y_score ))if len (np .unique (y_true ))>1 else 0.5 
        )
        return {"auc_roc":round (auc ,3 ),"n_samples":len (df )}
