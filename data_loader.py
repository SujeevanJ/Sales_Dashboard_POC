# data_loader.py
import streamlit as st
from data_generator import generate_synthetic_data
from real_data_fetcher import fetch_real_data

def get_data(use_real: bool = True):
    if use_real:
        with st.spinner("Fetching real data from HubSpot and Gmail..."):
            return fetch_real_data()
    else:
        return generate_synthetic_data()