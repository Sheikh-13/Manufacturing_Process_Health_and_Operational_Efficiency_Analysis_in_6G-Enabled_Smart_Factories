# 🏭 Manufacturing Process Health & Operational Efficiency Analysis in 6G-Enabled Smart Factories

An interactive diagnostic analytics dashboard built using Python and Streamlit that answers three questions manufacturing teams must settle **before** applying predictive maintenance or AI optimization:

- Are machines operating within healthy ranges?
- Where are efficiency losses occurring?
- Which machines or operation modes show early signs of degradation?

The dashboard analyses 100,000 one-minute records from 50 machines (Industrial IoT sensor, 6G network, production and quality data) and turns them into a centralized view of machine health, production performance, quality and efficiency.

This project combines:

- 📊 Data validation & preparation
- 🩺 Machine-level sensor health analysis
- 🏗️ Production, quality & error diagnostics
- ⚙️ Efficiency status analysis across machines and operation modes
- 🖥️ Interactive Streamlit dashboard with filters

---

## 🚀 Features

### 📌 Dashboard Modules
- **Factory Health Overview:** overall efficiency distribution and average sensor metrics
- **Machine Health Dashboard:** machine-wise sensor trends and health scorecards
- **Production & Quality Panel:** production speed vs defect rate and error frequency views
- **Efficiency Diagnostics View:** Efficiency_Status breakdown with machine and operation mode comparisons

### 🎛️ User Capabilities
- ✅ Machine selector (leave empty for all machines)
- ✅ Operation mode filter (Active, Idle, Maintenance)
- ✅ Date & time range selector
- ✅ Metric comparison toggles (choose which of the 9 metrics are compared)

---

## 🧮 Key Performance Indicators (KPIs)

| KPI | How it is calculated |
|---|---|
| **Machine Health Index** | Temperature, vibration and power are each scaled to 0–1 using the dataset's min and max (higher readings = less healthy), averaged with equal weight, and reported as `100 × (1 − average)` |
| **Average Production Speed** | Mean of `Production_Speed_units_per_hr` per machine |
| **Defect Density Score** | Mean defect rate % ÷ mean production speed × 1,000 |
| **Error Frequency Index** | Mean `Error_Rate_%` |
| **Efficiency Distribution** | Share of High / Medium / Low efficiency records |

> The brief gives only a one-line description of each KPI, so the calculations above are the definitions adopted in this project.

---

## 🔬 Data Preparation

The app prepares the data before any chart is drawn:

- Combines the separate `Date` (dd-mm-yyyy) and `Timestamp` columns into one datetime and sorts chronologically
- Standardizes `Machine_ID` (integer) and the `Operation_Mode` and `Efficiency_Status` labels
- Computes the Machine Health Index per record using the full dataset's min and max, so scores do not change when filters are applied
- Cached with `st.cache_data`, so every filter change is served instantly

---

## 🖥️ Dashboard Tabs

### 📊 Factory Health Overview
- KPI cards (records, Machine Health Index, Average Production Speed, Defect Density Score, Error Frequency Index)
- Overall efficiency distribution donut chart and table
- Average sensor metric cards for the selected metrics

### 🩺 Machine Health Dashboard
- Machine-wise sensor trends (daily averages, one line per machine)
- Health scorecards: best 10 and worst 10 machines by Machine Health Index
- Scorecard table with a progress bar for every machine

### 🏗️ Production & Quality Panel
- Production speed vs defect rate scatter (machine averages)
- Defect Density Score: best 10 and worst 10 machines
- Error Frequency Index: best 10 and worst 10 machines
- Daily mean error rate trend

### ⚙️ Efficiency Diagnostics View
- Efficiency_Status breakdown (counts and percentages)
- Machine comparison: stacked 100% bar chart and table
- Operation mode comparison: stacked 100% bar chart and table
- Heatmap of selected metrics by operation mode (% difference from the overall average)

---

## 📈 Visualizations

Interactive charts powered by Plotly:

- Efficiency Distribution Donut Chart
- Machine-wise Sensor Trend Line Charts
- Best 10 / Worst 10 Horizontal Bar Charts (Health Index, Defect Density, Error Frequency)
- Production Speed vs Defect Rate Scatter Plot
- Daily Error Rate Line Chart
- Stacked Efficiency Share Charts (by machine and by operation mode)
- Operation Mode Metric Heatmap

---

## 🗂️ Dataset

**File:** `Thales_Group_Manufacturing.csv`

| Field | Description |
|---|---|
| Date | Calendar date of the record |
| Timestamp | Time of data capture |
| Machine_ID | Unique machine identifier (1–50) |
| Operation_Mode | Active, Idle or Maintenance |
| Temperature_C | Operating temperature (°C) |
| Vibration_Hz | Vibration frequency (Hz) |
| Power_Consumption_kW | Power consumed (kW) |
| Network_Latency_ms | 6G network latency (ms) |
| Packet_Loss_% | Share of packets lost |
| Quality_Control_Defect_Rate_% | Share of defective units |
| Production_Speed_units_per_hr | Units produced per hour |
| Predictive_Maintenance_Score | AI-derived maintenance readiness score |
| Error_Rate_% | Share of operational errors |
| Efficiency_Status | Target label: High, Medium or Low |

> The dataset description calls the time column `Time`; the file's column is named `Timestamp`, and the app uses the file's name.

---

## 🛠️ Technologies Used

### Programming Language
- Python

### Libraries & Frameworks
- Streamlit
- Pandas
- Plotly

---

## 📂 Project Structure

```bash
├── app.py                              # Streamlit dashboard (main entry point)
├── requirements.txt
├── README.md
└── Thales_Group_Manufacturing.csv      # Dataset (must sit next to app.py)
```

---

## ⚙️ Installation

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/Sheikh-13/<your-repository-name>.git
cd <your-repository-name>
```

---

### 2️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 3️⃣ Run the Application

```bash
streamlit run app.py
```

> The CSV file must be in the same folder as `app.py`, and in the GitHub repository if you deploy on Streamlit Community Cloud.

---

## 📦 Requirements

```txt
streamlit>=1.50
pandas
plotly
```

---

## 📊 Analysis Workflow

```text
Raw Sensor & Production Records (CSV)
      ↓
Data Validation (nulls, duplicates, ranges, time records)
      ↓
Date + Timestamp → Datetime, Sorting, Label Standardization
      ↓
KPI Calculation (Health Index, Speed, Defect Density, Error Frequency)
      ↓
Machine-Level Sensor Health Analysis
      ↓
Production, Quality & Error Diagnostics
      ↓
Efficiency Status Analysis (machines & operation modes)
      ↓
Interactive Dashboard
```

---

## 🔍 Key Findings

- **Efficiency loss is widespread:** 77.8% of records are Low efficiency, 19.2% Medium and only 3.0% High
- **Two fields decide the efficiency label:** error rate and production speed reproduce `Efficiency_Status` for all 100,000 records (High: error ≤ 2% and speed ≥ 400; Medium: error ≤ 5% and speed ≥ 200; Low otherwise)
- **Error rate is the main loss driver:** an error rate above 5% is involved in 85.7% of Low-efficiency records
- **Sensors do not explain outcomes:** temperature, vibration, power, latency, packet loss and the maintenance score show no meaningful relationship with defects, errors or efficiency
- **Machines are nearly identical:** Machine Health Index ranges only from 49.23 to 50.73 across machines
- **Operation mode and shift make no difference** to efficiency; Idle and Maintenance records report production like Active records

---

## 📦 Project Deliverables

- 🖥️ Streamlit dashboard (live analytics)
- 📄 Research paper (EDA, insights, recommendations)
- 📝 Executive summary for government stakeholders

---

## 📸 Snapshots

<div align="center">

### **Factory Health Overview**
*KPI cards, efficiency distribution and average sensor metrics*

![Overview](snapshots/1.FactoryHealthOverview.png)

### **Machine Health Dashboard**
*Sensor trends and health scorecards*

![MachineHealth](snapshots/2.MachineHealthDashboard.png)

### **Production & Quality Panel**
*Speed vs defect rate and error frequency*

![ProductionQuality](snapshots/3.ProductionQualityPanel.png)

### **Efficiency Diagnostics View**
*Efficiency status breakdown with machine and mode comparisons*

![Efficiency](snapshots/4.EfficiencyDiagnosticsView.png)

</div>

---

## 📚 Educational Purpose

This project was developed as a data science project.

It demonstrates practical applications of:

- Data Validation & Preparation
- Exploratory Data Analysis
- KPI Design
- Operational Diagnostics for Smart Manufacturing
- Interactive Dashboard Development

---

## ⚠️ Disclaimer

This project is developed for educational and research purposes only.

The dataset appears to be simulated: every numeric field is evenly spread across its range, and the date 01-03-2025 appears twice. Healthy-range limits and KPI formulas used here are data-derived defaults, not official industrial standards, so findings should be confirmed on production data before being used for operational decisions.

---

## 👨‍💻 Author

Developed by **Sheikh Tauheed**

Data Science Project

**LinkedIn**: [Sheikh Tauheed](https://www.linkedin.com/in/sheikh-tauheed-82100026a/)

**Github**: [Sheikh-13](https://github.com/Sheikh-13)

---

## ⭐ Future Improvements

- Predictive maintenance models built on recorded failure and maintenance events
- Shift-based efficiency comparison
- Configurable, engineering-confirmed healthy-range thresholds
- Live data connector (replace the static CSV with a refreshed feed)
- Data-quality panel (sensor ranges, row counts per day, repeated timestamps)
- Deployment on cloud platforms
