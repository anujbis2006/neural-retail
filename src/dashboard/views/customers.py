import sys 
from pathlib import Path 
import pandas as pd 
import plotly .express as px 
import streamlit as st 

ROOT =Path (__file__ ).resolve ().parents [3 ]
if str (ROOT )not in sys .path :
    sys .path .insert (0 ,str (ROOT ))

from src .dashboard .data_loader import get_customer_churn_data 


def render ():
    st .markdown (
    """
        <div class="main-header">
            <h2 style="margin:0; color:white">👥 Customers & Churn</h2>
            <p style="margin:4px 0 0; opacity:0.85">Customer segmentation and risk analysis from real data.</p>
        </div>
        """,
    unsafe_allow_html =True ,
    )

    df =get_customer_churn_data (n_customers =200 )
    st .subheader ("Churn Probability Distribution")
    fig =px .histogram (
    df ,
    x ="churn_probability",
    nbins =20 ,
    labels ={"churn_probability":"Churn Probability"},
    template ="plotly_white",
    )
    fig .update_layout (height =360 ,margin =dict (t =30 ,b =10 ,l =0 ,r =0 ))
    st .plotly_chart (fig ,use_container_width =True )

    st .markdown ("---")
    st .subheader ("High-Risk Customers")
    high_risk =df .nlargest (20 ,"churn_probability").copy ()
    high_risk ["churn_probability"]=(high_risk ["churn_probability"]*100 ).round (1 )
    high_risk ["days_since_last"]=high_risk ["days_since_last"].astype (int )
    high_risk ["total_spend"]=high_risk ["total_spend"].round (2 )
    display_cols =[
    "customer_id",
    "transactions",
    "total_spend",
    "days_since_last",
    "churn_probability",
    ]
    st .dataframe (high_risk [display_cols ],use_container_width =True ,hide_index =True )

    st .markdown ("---")
    st .subheader ("Customer Value vs Recency")
    col1 ,col2 ,col3 =st .columns (3 )

    with col1 :
        fig_scatter =px .scatter (
        df ,
        x ="days_since_last",
        y ="total_spend",
        size ="transactions",
        color ="churn_probability",
        labels ={
        "days_since_last":"Days Since Last Purchase",
        "total_spend":"Total Spend (£)",
        "transactions":"Transactions",
        },
        template ="plotly_white",
        )
        fig_scatter .update_layout (height =300 ,margin =dict (t =30 ,b =10 ,l =0 ,r =0 ))
        st .plotly_chart (fig_scatter ,use_container_width =True )

    with col2 :
        fig_freq =px .histogram (
        df ,
        x ="transactions",
        nbins =20 ,
        template ="plotly_white",
        title ="Purchase Frequency",
        )
        fig_freq .update_layout (
        height =300 ,margin =dict (t =30 ,b =10 ,l =0 ,r =0 ),showlegend =False 
        )
        st .plotly_chart (fig_freq ,use_container_width =True )

    with col3 :
        fig_spend =px .histogram (
        df ,
        x ="total_spend",
        nbins =20 ,
        template ="plotly_white",
        title ="Customer Lifetime Value",
        )
        fig_spend .update_layout (
        height =300 ,margin =dict (t =30 ,b =10 ,l =0 ,r =0 ),showlegend =False 
        )
        st .plotly_chart (fig_spend ,use_container_width =True )
