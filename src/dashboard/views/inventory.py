import sys 
from pathlib import Path 
import pandas as pd 
import plotly .express as px 
import streamlit as st 

ROOT =Path (__file__ ).resolve ().parents [3 ]
if str (ROOT )not in sys .path :
    sys .path .insert (0 ,str (ROOT ))

from src .dashboard .data_loader import get_inventory_data 


def render ():
    st .markdown (
    """
    <div class="main-header">
        <h2 style="margin:0; color:white">📦 Inventory Health</h2>
        <p style="margin:4px 0 0; opacity:0.85">Product performance and sales analysis from real data.</p>
    </div>
    """,
    unsafe_allow_html =True ,
    )

    df =get_inventory_data ()

    c1 ,c2 ,c3 ,c4 =st .columns (4 )
    c1 .metric ("Total Products",len (df ))
    c2 .metric ("A-Class Products",len (df [df ["abc_category"]=="A"]))
    c3 .metric ("Total Revenue",f"£{df ['total_revenue'].sum ():,.0f}")
    c4 .metric ("Top Product",f"£{df ['total_revenue'].max ():,.0f}")

    st .markdown ("---")

    st .subheader ("Top 20 Products by Revenue")
    top_products =df .nlargest (20 ,"total_revenue").copy ()
    top_products ["avg_price"]=top_products ["avg_price"].round (2 )
    top_products ["total_revenue"]=top_products ["total_revenue"].round (0 ).astype (int )
    display_cols =[
    "sku_id",
    "description",
    "abc_category",
    "total_qty",
    "times_sold",
    "avg_price",
    "total_revenue",
    ]
    st .dataframe (top_products [display_cols ],use_container_width =True ,hide_index =True )

    st .markdown ("---")

    col1 ,col2 =st .columns (2 )

    with col1 :
        st .subheader ("Revenue by ABC Category")
        abc_revenue =df .groupby ("abc_category")["total_revenue"].sum ().reset_index ()
        fig_abc =px .bar (
        abc_revenue ,
        x ="abc_category",
        y ="total_revenue",
        template ="plotly_white",
        labels ={"abc_category":"Category","total_revenue":"Revenue (£)"},
        )
        fig_abc .update_layout (height =350 ,margin =dict (t =30 ,b =10 ,l =0 ,r =0 ))
        st .plotly_chart (fig_abc ,use_container_width =True )

    with col2 :
        st .subheader ("Sales Frequency Distribution")
        fig_freq =px .histogram (
        df ,
        x ="times_sold",
        nbins =30 ,
        template ="plotly_white",
        labels ={"times_sold":"Times Sold","count":"Products"},
        )
        fig_freq .update_layout (
        height =350 ,margin =dict (t =30 ,b =10 ,l =0 ,r =0 ),showlegend =False 
        )
        st .plotly_chart (fig_freq ,use_container_width =True )

    st .markdown ("---")
    st .subheader ("Average Price Distribution")
    fig_price =px .histogram (
    df ,
    x ="avg_price",
    nbins =30 ,
    template ="plotly_white",
    labels ={"avg_price":"Average Price (£)","count":"Products"},
    )
    fig_price .update_layout (
    height =300 ,margin =dict (t =30 ,b =10 ,l =0 ,r =0 ),showlegend =False 
    )
    st .plotly_chart (fig_price ,use_container_width =True )
