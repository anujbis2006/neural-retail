import sys 
from pathlib import Path 
import pandas as pd 
import plotly .express as px 
import streamlit as st 

ROOT =Path (__file__ ).resolve ().parents [3 ]
if str (ROOT )not in sys .path :
    sys .path .insert (0 ,str (ROOT ))

from src .dashboard .data_loader import get_demand_forecast_data 


def render ():
    st .markdown (
    """
        <div class="main-header">
            <h2 style="margin:0; color:white">📈 Demand Forecast</h2>
            <p style="margin:4px 0 0; opacity:0.85">Historical sales and demand analysis from real data.</p>
        </div>
        """,
    unsafe_allow_html =True ,
    )

    forecast_days =st .slider (
    "Days to show",min_value =7 ,max_value =90 ,value =30 ,step =7 
    )
    df =get_demand_forecast_data (forecast_days )

    st .subheader ("Revenue vs Quantity")
    fig =px .bar (
    df ,
    x ="date",
    y =["revenue","quantity"],
    barmode ="group",
    labels ={"date":"Date","value":"Amount","variable":"Metric"},
    template ="plotly_white",
    )
    fig .update_layout (height =420 ,margin =dict (t =30 ,b =10 ,l =0 ,r =0 ))
    st .plotly_chart (fig ,use_container_width =True )

    st .markdown ("---")
    st .subheader ("Daily Revenue Trend")
    fig2 =px .line (
    df ,
    x ="date",
    y ="revenue",
    template ="plotly_white",
    labels ={"date":"Date","revenue":"Revenue (£)"},
    )
    fig2 .update_layout (height =360 ,margin =dict (t =30 ,b =10 ,l =0 ,r =0 ))
    st .plotly_chart (fig2 ,use_container_width =True )

    st .markdown ("---")
    st .subheader ("Sales Table")
    display_df =df .copy ()
    display_df ["date"]=display_df ["date"].dt .strftime ("%Y-%m-%d")
    display_df ["revenue"]=display_df ["revenue"].round (2 )
    st .dataframe (display_df ,use_container_width =True ,hide_index =True )
