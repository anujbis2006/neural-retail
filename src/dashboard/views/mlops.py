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
        <h2 style="margin:0; color:white">⚙️ MLOps Monitor</h2>
        <p style="margin:4px 0 0; opacity:0.85">Data pipeline health and system metrics.</p>
    </div>
    """,
    unsafe_allow_html =True ,
    )

    stats =get_mlops_data ()
    df =get_retail_data ()

    c1 ,c2 ,c3 ,c4 =st .columns (4 )
    c1 .metric ("Data Points",f"{stats ['total_transactions']:,}")
    c2 .metric ("Unique Customers",f"{stats ['unique_customers']:,}")
    c3 .metric ("Unique Products",f"{stats ['unique_products']:,}")
    c4 .metric ("Countries Served",stats ["countries"])

    st .markdown ("---")

    col1 ,col2 =st .columns (2 )

    with col1 :
        st .subheader ("Transactions by Country")
        country_counts =df ["country"].value_counts ().head (10 ).reset_index ()
        country_counts .columns =["country","count"]
        fig_country =px .bar (
        country_counts ,
        x ="country",
        y ="count",
        template ="plotly_white",
        labels ={"country":"Country","count":"Transactions"},
        )
        fig_country .update_layout (height =350 ,margin =dict (t =30 ,b =10 ,l =0 ,r =0 ))
        st .plotly_chart (fig_country ,use_container_width =True )

    with col2 :
        st .subheader ("Revenue Statistics")
        st .metric ("Total Revenue",f"£{stats ['total_revenue']:,.0f}")
        st .metric (
        "Average Transaction Value",f"£{stats ['avg_transaction_value']:.2f}"
        )
        st .metric (
        "Revenue per Customer",
        f"£{stats ['total_revenue']/stats ['unique_customers']:.2f}",
        )

    st .markdown ("---")
    st .subheader ("Data Availability")
    min_date =df ["transaction_date"].min ()
    max_date =df ["transaction_date"].max ()
    days_range =(max_date -min_date ).days 

    col1 ,col2 ,col3 =st .columns (3 )
    col1 .metric ("Data Start Date",min_date .strftime ("%Y-%m-%d"))
    col2 .metric ("Data End Date",max_date .strftime ("%Y-%m-%d"))
    col3 .metric ("Data Range",f"{days_range } days")

    st .markdown ("---")
    st .subheader ("System Status")
    st .info ("✅ Real data pipeline active - Dataset loaded from online_retail_II.xlsx")
