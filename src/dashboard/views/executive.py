import sys 
from pathlib import Path 
import pandas as pd 
import plotly .express as px 
import streamlit as st 

ROOT =Path (__file__ ).resolve ().parents [3 ]
if str (ROOT )not in sys .path :
    sys .path .insert (0 ,str (ROOT ))

from src .dashboard .data_loader import get_mlops_data ,get_retail_data 


def render ():
    st .markdown (
    """
        <div class="main-header">
            <h2 style="margin:0; color:white">📊 Executive Overview</h2>
            <p style="margin:4px 0 0; opacity:0.85">Real-time business intelligence and key metrics.</p>
        </div>
        """,
    unsafe_allow_html =True ,
    )

    stats =get_mlops_data ()

    col1 ,col2 ,col3 ,col4 =st .columns (4 )
    with col1 :
        st .metric ("Total Transactions",f"{stats ['total_transactions']:,}")
    with col2 :
        st .metric ("Customers",f"{stats ['unique_customers']:,}")
    with col3 :
        st .metric ("Products",f"{stats ['unique_products']:,}")
    with col4 :
        st .metric ("Countries",stats ["countries"])

    st .markdown ("---")

    col1 ,col2 =st .columns (2 )
    with col1 :
        st .metric ("Total Revenue",f"£{stats ['total_revenue']:,.0f}")
    with col2 :
        st .metric ("Avg Transaction",f"£{stats ['avg_transaction_value']:.2f}")

    st .markdown ("---")

    df =get_retail_data ()
    daily =(
    df .groupby (df ["transaction_date"].dt .to_period ("D"))
    .agg ({"amount":"sum"})
    .reset_index ()
    )
    daily ["transaction_date"]=daily ["transaction_date"].dt .to_timestamp ()

    st .subheader ("Revenue Trend")
    fig =px .area (
    daily ,
    x ="transaction_date",
    y ="amount",
    template ="plotly_white",
    labels ={"amount":"Revenue (£)","transaction_date":"Date"},
    )
    fig .update_layout (height =400 ,margin =dict (t =30 ,b =10 ,l =0 ,r =0 ))
    st .plotly_chart (fig ,use_container_width =True )

    st .markdown ("---")
    st .subheader ("Data Period")
    min_date =df ["transaction_date"].min ()
    max_date =df ["transaction_date"].max ()
    st .write (f"{min_date .strftime ('%Y-%m-%d')} to {max_date .strftime ('%Y-%m-%d')}")
