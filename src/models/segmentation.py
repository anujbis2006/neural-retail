import numpy as np 
import pandas as pd 
from sklearn .cluster import KMeans 
from sklearn .mixture import GaussianMixture 
from sklearn .metrics import silhouette_score 


class CustomerSegmentation :
    def __init__ (self ,method :str ="kmeans",n_clusters :int =4 ):
        self .method =method 
        self .n_clusters =n_clusters 
        self .labels_ =None 
        self .silhouette =None 

    def fit (self ,df :pd .DataFrame ):
        features =["recency","frequency","monetary","r_score","f_score","m_score"]
        working =df .copy ()
        for feature in features :
            if feature not in working .columns :
                working [feature ]=0.0 
        X =working [features ].fillna (0 ).astype (float ).to_numpy ()

        if self .method =="gmm":
            model =GaussianMixture (n_components =self .n_clusters ,random_state =42 )
            self .labels_ =model .fit_predict (X )
        else :
            model =KMeans (n_clusters =self .n_clusters ,random_state =42 ,n_init =10 )
            self .labels_ =model .fit_predict (X )

        if len (set (self .labels_ ))>1 :
            self .silhouette =float (silhouette_score (X ,self .labels_ ))
        else :
            self .silhouette =0.0 

        self .n_clusters =len (set (self .labels_ ))
        return {"n_clusters":self .n_clusters ,"silhouette":round (self .silhouette ,3 )}

    def predict (self ,df :pd .DataFrame )->np .ndarray :
        if self .labels_ is None :
            raise ValueError ("Segmentation model has not been fit.")
        return self .labels_ 
