import sys 
from pathlib import Path 

ROOT =Path (__file__ ).resolve ().parents [2 ]
if str (ROOT )not in sys .path :
    sys .path .insert (0 ,str (ROOT ))

import streamlit as st 
from src .dashboard .views import inventory ,mlops ,executive ,demand ,customers 

PAGES ={
"Executive Overview":executive ,
"Demand Forecast":demand ,
"Customers & Churn":customers ,
"Inventory Health":inventory ,
"MLOps Monitor":mlops ,
}


def render_page ():
    st .set_page_config (
    page_title ="NeuralRetail AI Dashboard",
    layout ="wide",
    initial_sidebar_state ="expanded",
    )

    with st .sidebar :
        st .title ("NeuralRetail")
        st .markdown ("## Navigation")
        page_name =st .radio ("Choose a page",list (PAGES .keys ()),index =0 )
        st .markdown ("---")
        st .markdown ("Built for AI retail analytics with demo data.")

    page =PAGES [page_name ]
    page .render ()


if __name__ =="__main__":
    render_page ()
