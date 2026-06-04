import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Wildfire Lung Simulator", layout="wide")
st.title("🫁 Wildfire Smoke Particle Lung Deposition Simulator")
st.write("An interactive mathematical model of $PM_{2.5}$ tissue penetration based on mask filtration mechanics.")

st.sidebar.header("Simulation Parameters")
exposure_hours = st.sidebar.slider("Exposure Duration (Hours)", 1, 24, 4)
air_quality_index = st.sidebar.slider("Outdoor AQI (Air Quality Index)", 50, 500, 150)
breathing_rate = st.sidebar.selectbox("User Activity Level", ["Resting (Quiet Breathing)", "Active (Walking/Working)"])
mask_type = st.sidebar.radio("Respiratory Protection Fabric worn:", ["No Mask", "Cloth Mask", "Blue Surgical Mask", "N95 Respirator"])

aqi_to_pm25 = air_quality_index * 0.5 + 12 
q_rate = 6.0 if breathing_rate == "Resting (Quiet Breathing)" else 20.0

mask_efficiency = {
    "No Mask": 0.00,
    "Cloth Mask": 0.35,
    "Blue Surgical Mask": 0.60,
    "N95 Respirator": 0.95
}

filtered_pm25 = aqi_to_pm25 * (1.0 - mask_efficiency[mask_type])
total_air_inhaled_m3 = (q_rate * 60 * exposure_hours) / 1000.0
mass_entered_lungs_ug = filtered_pm25 * total_air_inhaled_m3
deposited_mass_ug = mass_entered_lungs_ug * 0.15 

col1, col2 = st.columns(2)
with col1:
    st.metric("Total Air Inhaled", f"{total_air_inhaled_m3:.2f} m³")
    st.metric(f"Trapped Particle Mass ({mask_type})", f"{deposited_mass_ug:.2f} µg")
    
with col2:
    time_steps = np.linspace(0, exposure_hours, 100)
    accumulated_mass = (deposited_mass_ug / exposure_hours) * time_steps
    fig, ax = plt.subplots()
    ax.plot(time_steps, accumulated_mass, color='crimson', linewidth=2)
    ax.set_xlabel("Time Exposed (Hours)")
    ax.set_ylabel("Accumulated Particulate Matter in Alveoli (µg)")
    ax.grid(True, linestyle="--", alpha=0.5)
    st.pyplot(fig)
