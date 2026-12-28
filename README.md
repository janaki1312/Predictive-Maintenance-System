# ⚙️ Predictive Maintenance System

An IoT-based machine health monitoring system that collects temperature and vibration-related data, detects unusual operating conditions using Machine Learning, and displays real-time monitoring information through a Python dashboard.

## 🚀 Project Overview

Unexpected equipment failures can cause downtime, maintenance costs, and operational disruptions.

This project demonstrates a simulated predictive maintenance workflow using an ESP32, temperature and accelerometer sensors, ThingSpeak cloud integration, an Isolation Forest anomaly detection model, and a Streamlit dashboard.

## 🏗️ System Architecture

**Data collection → Cloud storage → Machine Learning → Dashboard and alerts**

1. ESP32 collects sensor readings.
2. DHT22 measures temperature.
3. MPU6050 provides acceleration readings.
4. A software-generated vibration signal simulates changing vibration conditions in Wokwi.
5. Sensor readings are uploaded to ThingSpeak.
6. Python retrieves the readings and applies an Isolation Forest model.
7. Streamlit displays machine readings, trends, and anomaly alerts.

## 🛠️ Technologies Used

| Component          | Technology       |
| ------------------ | ---------------- |
| Microcontroller    | ESP32            |
| Temperature sensor | DHT22            |
| Accelerometer      | MPU6050          |
| Simulation         | Wokwi            |
| Cloud platform     | ThingSpeak       |
| Programming        | C++, Python      |
| Machine Learning   | Scikit-learn     |
| ML algorithm       | Isolation Forest |
| Dashboard          | Streamlit        |
| Data visualization | Plotly           |
| Data processing    | Pandas, NumPy    |

## 🤖 Machine Learning

The project uses the Isolation Forest algorithm to identify unusual combinations of temperature and vibration readings.

- Training data: Synthetic normal operating conditions.
- Test data: Separate synthetic normal and abnormal readings.
- Contamination parameter: 0.05.
- Evaluation: Precision, recall, F1-score and accuracy.

### Synthetic test results

| Metric           | Result |
| ---------------- | -----: |
| Accuracy         |    97% |
| Normal F1-score  |   0.97 |
| Anomaly F1-score |   0.95 |
| Macro F1-score   |   0.96 |

These results represent performance on the generated synthetic test dataset, not validated industrial failure prediction.

## 📊 Dashboard Features

- Live temperature monitoring.
- Vibration-level monitoring.
- Current machine health status.
- Temperature trend visualization.
- Vibration trend visualization.
- ML-based anomaly detection.
- Recent sensor readings.
- Anomaly history.
- Automatic dashboard refresh every 20 seconds.

## 📁 Project Structure

```text
Predictive-Maintenance-System/
│
├── app.py
├── requirements.txt
├── README.md
│
├── .streamlit/
│   └── secrets.toml
│
└── screenshots/
    ├── dashboard.png
    ├── anomaly-detection.png
    └── sensor-trends.png
```

Do not upload `secrets.toml` or expose API keys on GitHub.

## ⚙️ Setup and Execution

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Predictive-Maintenance-System
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure ThingSpeak credentials

Create `.streamlit/secrets.toml`:

```toml
THINGSPEAK_READ_API_KEY = "YOUR_READ_API_KEY"
```

### 4. Run the dashboard

```bash
streamlit run app.py
```

### 5. Run the ESP32 simulation

Open the Wokwi project, start the simulation, and allow sensor readings to upload to your ThingSpeak channel.

## ⚠️ Limitations

- The project uses Wokwi simulation rather than physical hardware.
- Vibration behaviour is software-simulated.
- Machine Learning training and evaluation use synthetic datasets.
- The model has not been validated using real industrial machine-failure data.
- Anomaly detection indicates unusual sensor behaviour; it does not guarantee that a machine will fail.

## 🔮 Future Improvements

- Collect real sensor measurements using physical hardware.
- Develop vibration analysis using time-domain and frequency-domain features.
- Train and validate models using real machine-condition datasets.
- Implement predictive maintenance alerts through email or notifications.
- Improve model evaluation using real-world operating conditions.

## 👩‍💻 Author

**Janaki Nunna**

B.Tech Computer Science and Engineering

GitHub: [janaki1312](https://github.com/janaki1312)
