
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(layout="wide", page_title="Sales Digital Twin — Sensitivity Model")

st.title("Sales Digital Twin — Incremental Bookings Simulator (Sensitivity-Based)")

df = pd.read_csv("data.csv")
segments = sorted(df["segment"].unique())
segment_choice = st.sidebar.selectbox("Select Segment", segments)

df_seg = df[df["segment"] == segment_choice].reset_index(drop=True)

baseline_bookings = df_seg["booking_k"].sum()
baseline_marketing = df_seg["marketing"].mean()
baseline_discount = df_seg["discount"].mean()
baseline_deal = df_seg["deal_size"].mean()
baseline_AMs = int(df_seg["has_AM"].sum())
baseline_SEs = 5

sens = {
    "ENT":  {"AM":0.04, "MKT":0.01,  "DISC":-0.01},
    "PS":   {"AM":0.02, "MKT":0.003, "DISC":-0.005},
    "COM":  {"AM":0.025,"MKT":0.008, "DISC":-0.012},
    "SMB":  {"AM":0.01, "MKT":0.015, "DISC":-0.01}
}

seg = segment_choice
AM_sens = sens[seg]["AM"]
MKT_sens = sens[seg]["MKT"]
DISC_sens = sens[seg]["DISC"]

st.sidebar.header("Scenario Levers")

new_AMs = st.sidebar.number_input("Total AMs", 0, 500, baseline_AMs)
new_marketing = st.sidebar.slider("Avg Marketing ($K)", 0.0, 20000.0, baseline_marketing)
new_discount = st.sidebar.slider("Avg Discount (%)", 0.0, 80.0, baseline_discount)
new_deal = st.sidebar.slider("Avg Deal Size ($K)", 1.0, 5000.0, baseline_deal)
new_SEs = st.sidebar.slider("Number of SEs", 0, 100, baseline_SEs)

AM_impact = (new_AMs - baseline_AMs) * AM_sens * baseline_bookings
MKT_impact = (((new_marketing / baseline_marketing) - 1) if baseline_marketing>0 else 0) * MKT_sens * baseline_bookings
DISC_impact = (new_discount - baseline_discount) * DISC_sens * baseline_bookings
deal_impact = (((new_deal / baseline_deal) - 1) if baseline_deal>0 else 0) * baseline_bookings
SE_impact = (new_SEs - baseline_SEs) * 0.01 * baseline_bookings

scenario = baseline_bookings + AM_impact + MKT_impact + DISC_impact + deal_impact + SE_impact
incremental = scenario - baseline_bookings

m1,m2,m3 = st.columns(3)
m1.metric("Baseline (K USD)", f"{baseline_bookings:,.0f}")
m2.metric("Scenario (K USD)", f"{scenario:,.0f}")
m3.metric("Incremental (K USD)", f"{incremental:,.0f}")

fig, ax = plt.subplots(figsize=(5,3))
ax.bar(["Baseline","Scenario","Incremental"],
       [baseline_bookings, scenario, incremental],
       color=["gray","green","blue"])
ax.set_ylabel("Bookings (K USD)")
ax.set_title(f"{segment_choice} — Bookings Impact")
st.pyplot(fig)

out = pd.DataFrame({
    "segment":[segment_choice],
    "baseline_k":[baseline_bookings],
    "scenario_k":[scenario],
    "incremental_k":[incremental]
})

st.download_button("Download Results CSV", out.to_csv(index=False).encode(), file_name="results.csv")
