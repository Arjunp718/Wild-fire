import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pydeck as pdk

# 1. Page Configuration
st.set_page_config(page_title="3D Wildfire Lung Simulator", layout="wide")
st.title("🫁 Interactive 3D Wildfire Smoke Lung Deposition Simulator")
st.write("A mathematical simulation modeling the spatial deposition of $PM_{2.5}$ particles throughout the respiratory geometry.")

# 2. Interactive Parameters Sidebar
st.sidebar.header("Exposure Variables")
exposure_hours = st.sidebar.slider("Exposure Duration (Hours)", 1, 24, 8)
air_quality_index = st.sidebar.slider("Outdoor AQI Level", 50, 500, 250)
breathing_rate = st.sidebar.selectbox("User Activity Level", ["Resting (Quiet Breathing)", "Active (Walking/Working)"])
mask_type = st.sidebar.radio("Respiratory Protection Fabric:", ["No Mask", "Cloth Mask", "Blue Surgical Mask", "N95 Respirator"])

# 3. Mathematical Calculations
aqi_to_pm25 = air_quality_index * 0.5 + 12 
q_rate = 6.0 if breathing_rate == "Resting (Quiet Breathing)" else 20.0

mask_efficiency = {"No Mask": 0.00, "Cloth Mask": 0.35, "Blue Surgical Mask": 0.60, "N95 Respirator": 0.95}
filtered_pm25 = aqi_to_pm25 * (1.0 - mask_efficiency[mask_type])
total_air_inhaled_m3 = (q_rate * 60 * exposure_hours) / 1000.0
total_deposited_ug = filtered_pm25 * total_air_inhaled_m3 * 0.15 

# 4. Generate 3D Mathematical Coordinate Points for Lung Anatomy
np.random.seed(42)
num_points = 2000

# Generate coordinates forming a human lung silhouette structure
z = np.random.uniform(-2, 2, num_points)
theta = np.random.uniform(0, 2 * np.pi, num_points)
r = np.sqrt(np.random.uniform(0, 1, num_points)) * (2 - np.abs(z)/2)
x = r * np.cos(theta)
y = r * np.sin(theta)

# Separate into left and right lung lobes spatially
x = np.where(x > 0, x + 0.5, x - 0.5)

# Calculate damage thresholds to shift colors dynamically
# Higher particle deposition transforms points from Pink to dark Ash-Grey
damage_factor = min(total_deposited_ug / 500.0, 1.0) 

colors = []
regions = []
for zi in z:
    if zi > 0.8:
        # Upper Airway Network (Trachea and Main Bronchi)
        regions.append("Trachea / Main Bronchi")
        r_val = int(220 - (damage_factor * 120))
        g_val = int(120 - (damage_factor * 70))
        b_val = int(120 - (damage_factor * 70))
    else:
        # Deep Lower Lung Tissue (Alveolar Region where PM2.5 settles permanently)
        regions.append("Alveolar Lobe Tissue")
        r_val = int(255 - (damage_factor * 170))
        g_val = int(150 - (damage_factor * 100))
        b_val = int(180 - (damage_factor * 130))
    colors.append([r_val, g_val, b_val, 200])

# Structure data matrices for the 3D map engine
chart_data = [{"x": x[i], "y": y[i], "z": z[i], "color": colors[i], "Region": regions[i]} for i in range(num_points)]

# 5. UI Layout Generation
col1, col2 = st.columns(2)

with col1:
    st.subheader("Anatomical 3D Deposition Mapping")
    st.write("Use **Right-Click + Drag** to rotate the lung model vertically, and **Scroll** to zoom into tissues.")
    
    # Configure 3D Spatial Point Cloud Viewport
    view_state = pdk.ViewState(latitude=0, longitude=0, zoom=11, pitch=45, bearing=0)
    layer = pdk.Layer(
        "PointCloudLayer",
        chart_data,
        get_position="[x * 100, y * 100, z * 100]",
        get_color="color",
        get_radius=15,
        pickable=True
    )
    
    st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view_state, tooltip={"text": "Anatomy: {Region}"}))

with col2:
    st.subheader("Quantitative Health Metrics")
    st.metric("Total Toxic Particulate Mass Retained", f"{total_deposited_ug:.2f} µg")
    
    # Impact Explanations
    st.markdown("### Regional Anatomical Impact Breakdown")
    if total_deposited_ug < 50:
        st.success("🟢 **Low Tissue Infiltration:** Minimal cellular stress observed. Macro-phages clear foreign matter effectively.")
    elif total_deposited_ug < 250:
        st.warning("🟡 **Moderate Bronchial Inflammation:** Particulates are settling into lower alveolar pathways. Secondary responses trigger coughing.")
    else:
        st.error("🔴 **Severe Alveolar Tissue Saturation:** High concentration of soot particles trapping in gaseous exchange zones. Oxygen saturation risks depletion.")

    # Timeline Graph Component
    time_steps = np.linspace(0, exposure_hours, 100)
    accumulated_mass = (total_deposited_ug / exposure_hours) * time_steps
    fig, ax = plt.subplots()
    ax.plot(time_steps, accumulated_mass, color='crimson', linewidth=2)
    ax.set_xlabel("Time Exposed (Hours)")
    ax.set_ylabel("Accumulated Particulate Matter (µg)")
    ax.grid(True, linestyle="--", alpha=0.5)
    st.pyplot(fig)
