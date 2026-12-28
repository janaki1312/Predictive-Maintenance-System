
from streamlit_autorefresh import st_autorefresh
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import requests
from sklearn.ensemble import IsolationForest

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Predictive Maintenance",
    page_icon="⚙️",
    layout="wide"
)

# Refresh dashboard every 20 seconds
st_autorefresh(
    interval=20000,
    limit=None,
    key="dashboard_refresh"
)

st.title("⚙️ Predictive Maintenance System")
st.caption("IoT-Based Machine Health Monitoring Dashboard")

# =====================================================
# 2. THINGSPEAK CONFIGURATION
# =====================================================

CHANNEL_ID = "3630503"

try:
    READ_API_KEY = st.secrets["THINGSPEAK_READ_API_KEY"]
except KeyError:
    st.error("ThingSpeak Read API Key is missing from secrets.toml.")
    st.stop()

# Fetch recent readings
url = (
    f"https://api.thingspeak.com/channels/{CHANNEL_ID}/feeds.json"
    f"?api_key={READ_API_KEY}&results=100"
)

try:
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    feeds = response.json().get("feeds", [])

except requests.exceptions.RequestException as e:
    st.error(f"Unable to connect to ThingSpeak: {e}")
    st.stop()

if not feeds:
    st.warning("No sensor readings are available yet.")
    st.stop()

# =====================================================
# 3. PROCESS SENSOR DATA
# =====================================================

sensor_data = pd.DataFrame(feeds)

sensor_data = sensor_data.rename(columns={
    "created_at": "Timestamp",
    "field1": "Temperature",
    "field2": "Vibration X",
    "field3": "Vibration Y",
    "field4": "Vibration Z",
    "field5": "Vibration Level"
})

numeric_columns = [
    "Temperature",
    "Vibration X",
    "Vibration Y",
    "Vibration Z",
    "Vibration Level"
]

for column in numeric_columns:
    sensor_data[column] = pd.to_numeric(
        sensor_data[column],
        errors="coerce"
    )

sensor_data["Timestamp"] = pd.to_datetime(
    sensor_data["Timestamp"],
    utc=True,
    errors="coerce"
)

# Temperature and vibration are required for ML predictions
sensor_data = sensor_data.dropna(
    subset=["Temperature", "Vibration Level", "Timestamp"]
).copy()

if sensor_data.empty:
    st.error("No valid temperature and vibration readings were found.")
    st.stop()

sensor_data = sensor_data.sort_values("Timestamp")

# Convert timestamps to Indian Standard Time
sensor_data["Timestamp"] = (
    sensor_data["Timestamp"].dt.tz_convert("Asia/Kolkata")
)


# =====================================================
# 4. GENERATE REALISTIC SIMULATED TRAINING DATA
# =====================================================

np.random.seed(42)

# Normal operating conditions
normal_train = pd.DataFrame({
    "temperature": np.random.normal(28, 4, 1000),
    "vibration": np.random.normal(0.55, 0.15, 1000)
})

# Synthetic test dataset
normal_test = pd.DataFrame({
    "temperature": np.random.normal(28, 4, 200),
    "vibration": np.random.normal(0.55, 0.15, 200)
})

abnormal_test = pd.DataFrame({
    "temperature": np.random.normal(55, 6, 100),
    "vibration": np.random.normal(2.1, 0.4, 100)
})

X_test = pd.concat(
    [normal_test, abnormal_test],
    ignore_index=True
)

y_test = np.array([1] * 200 + [-1] * 100)

# =====================================================
# 5. TRAIN AND EVALUATE ISOLATION FOREST
# =====================================================

model = IsolationForest(
    contamination=0.05,
    random_state=42
)

# Train only on normal operating conditions
model.fit(normal_train[["temperature", "vibration"]])

# Evaluate using separate synthetic test readings
test_predictions = model.predict(
    X_test[["temperature", "vibration"]]
)

from sklearn.metrics import classification_report

evaluation = classification_report(
    y_test,
    test_predictions,
    labels=[1, -1],
    target_names=["Normal", "Anomaly"],
    zero_division=0
)

with st.expander("📊 ML Model Evaluation"):
    st.text(evaluation)

# Prepare training data for the existing scatter graph
data = pd.concat(
    [normal_train, abnormal_test],
    ignore_index=True
)

data["prediction"] = model.predict(
    data[["temperature", "vibration"]]
)

data["status"] = data["prediction"].map({
    1: "Normal",
    -1: "Anomaly"
})

# =====================================================
# 6. PREDICT MACHINE HEALTH
# =====================================================

# Apply the trained model to actual ThingSpeak readings
sensor_data["prediction"] = model.predict(
    sensor_data[["Temperature", "Vibration Level"]].rename(
        columns={
            "Temperature": "temperature",
            "Vibration Level": "vibration"
        }
    )
)

sensor_data["Status"] = sensor_data["prediction"].map({
    1: "Normal",
    -1: "Anomaly"
})

# Latest available reading
latest = sensor_data.iloc[-1]

temperature = latest["Temperature"]
vibration = latest["Vibration Level"]

prediction = latest["prediction"]

if prediction == -1:
    machine_status = "ANOMALY DETECTED"
else:
    machine_status = "NORMAL"

# =====================================================
# 7. CURRENT MACHINE READINGS
# =====================================================

st.subheader("📊 Current Machine Readings")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Temperature",
    f"{temperature:.2f} °C"
)

col2.metric(
    "Vibration Level",
    f"{vibration:.2f} m/s²"
)

col3.metric(
    "Machine Status",
    machine_status
)

# Additional sensor readings
col4, col5, col6 = st.columns(3)

col4.metric(
    "Vibration X",
    f"{latest['Vibration X']:.2f}" if pd.notna(latest["Vibration X"]) else "N/A"
)

col5.metric(
    "Vibration Y",
    f"{latest['Vibration Y']:.2f}" if pd.notna(latest["Vibration Y"]) else "N/A"
)

col6.metric(
    "Vibration Z",
    f"{latest['Vibration Z']:.2f}" if pd.notna(latest["Vibration Z"]) else "N/A"
)

st.caption(
    f"Latest sensor update: {latest['Timestamp'].strftime('%d-%m-%Y %H:%M:%S IST')}"
)

# =====================================================
# 8. MACHINE HEALTH ALERT
# =====================================================

st.subheader("🚨 Machine Health Alert")

if prediction == -1:
    st.error(
        "Abnormal machine behaviour detected! "
        "A maintenance inspection is recommended."
    )
else:
    st.success(
        "Machine is operating within the model's normal range."
    )

# =====================================================
# 9. SENSOR TREND CHARTS
# =====================================================

st.subheader("📈 Live Sensor Trends")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:

    temperature_fig = px.line(
        sensor_data,
        x="Timestamp",
        y="Temperature",
        title="Temperature Trend",
        markers=True
    )

    temperature_fig.update_layout(
        xaxis_title="Time",
        yaxis_title="Temperature (°C)"
    )

    st.plotly_chart(
        temperature_fig,
        width="stretch"
    )

with chart_col2:

    vibration_fig = px.line(
        sensor_data,
        x="Timestamp",
        y="Vibration Level",
        title="Vibration Level Trend",
        markers=True
    )

    vibration_fig.update_layout(
        xaxis_title="Time",
        yaxis_title="Vibration Level (m/s²)"
    )

    st.plotly_chart(
        vibration_fig,
        width="stretch"
    )

# =====================================================
# 10. ML ANOMALY DETECTION GRAPH
# =====================================================

st.subheader("🤖 Machine Anomaly Detection")

fig = px.scatter(
    data,
    x="temperature",
    y="vibration",
    color="status",
    title="Synthetic Training Data: Normal vs Anomaly",
    color_discrete_map={
        "Normal": "green",
        "Anomaly": "red"
    },
    labels={
        "temperature": "Temperature (°C)",
        "vibration": "Vibration Level (m/s²)"
    }
)

# Plot actual recent sensor readings
fig.add_scatter(
    x=sensor_data["Temperature"],
    y=sensor_data["Vibration Level"],
    mode="markers",
    name="Recent Sensor Readings",
    marker=dict(
        color="orange",
        size=9,
        symbol="circle"
    )
)

# Highlight latest sensor reading
fig.add_scatter(
    x=[temperature],
    y=[vibration],
    mode="markers",
    name="Latest Reading",
    marker=dict(
        color="blue",
        size=17,
        symbol="star"
    )
)

st.plotly_chart(
    fig,
    width="stretch"
)

# =====================================================
# 11. RECENT SENSOR READINGS
# =====================================================

st.subheader("📋 Recent Sensor Readings")

display_columns = [
    "Timestamp",
    "Temperature",
    "Vibration X",
    "Vibration Y",
    "Vibration Z",
    "Vibration Level",
    "Status"
]

recent_display = sensor_data[
    display_columns
].sort_values(
    "Timestamp",
    ascending=False
).copy()

recent_display["Timestamp"] = (
    recent_display["Timestamp"].dt.strftime("%d-%m-%Y %H:%M:%S")
)

st.dataframe(
    recent_display,
    width="stretch",
    hide_index=True
)

# =====================================================
# 12. ANOMALY HISTORY
# =====================================================

st.subheader("⚠️ Recent Anomaly History")

anomaly_history = sensor_data[
    sensor_data["Status"] == "Anomaly"
].sort_values(
    "Timestamp",
    ascending=False
)

if not anomaly_history.empty:

    anomaly_display = anomaly_history[
        [
            "Timestamp",
            "Temperature",
            "Vibration Level",
            "Status"
        ]
    ].copy()

    anomaly_display["Timestamp"] = (
        anomaly_display["Timestamp"].dt.strftime("%d-%m-%Y %H:%M:%S")
    )

    st.dataframe(
        anomaly_display,
        width="stretch",
        hide_index=True
    )

else:
    st.success("No anomalies detected in the recent sensor history.")

# =====================================================
# 13. MACHINE HEALTH SUMMARY
# =====================================================

st.subheader("📌 Machine Health Summary")

normal_count = (
    sensor_data["Status"] == "Normal"
).sum()

anomaly_count = (
    sensor_data["Status"] == "Anomaly"
).sum()

total_readings = len(sensor_data)

summary_col1, summary_col2, summary_col3 = st.columns(3)

summary_col1.metric(
    "Total Readings Analyzed",
    total_readings
)

summary_col2.metric(
    "Normal Readings",
    int(normal_count)
)

summary_col3.metric(
    "Anomalies Detected",
    int(anomaly_count)
)

# =====================================================
# 14. MODEL INFORMATION
# =====================================================

with st.expander("ℹ️ About the Machine Learning Model"):

    st.write(
        """
        **Algorithm:** Isolation Forest

        **Purpose:** Detect unusual combinations of temperature
        and vibration readings.

        **Training data:** Synthetic normal and abnormal sensor
        readings generated using Python.

        **Important limitations:**
        - The model has not yet been validated against real industrial
          machine-failure data.
        - The anomaly detection results are experimental.
        - An anomaly does not necessarily mean that a machine will fail.
        - Vibration is software-simulated in this Wokwi project.
        """
    )

st.caption(
    "Predictive Maintenance System | ESP32 + DHT22 + MPU6050 + "
    "ThingSpeak + Python + Machine Learning"
)
