# 🏥 Inventory Heatmap & Stock-Out Alert System
### AI for Good Hackathon Submission ❄️

> **A Snowflake-native application to prevent critical medicine stock-outs in hospitals and NGOs.**

---

## 📖 Project Overview
In resource-constrained environments like rural hospitals and disaster relief camps, supply chain data is often fragmented across paper logs and Excel sheets. This lack of visibility leads to **stock-outs of life-saving medicines** (like insulin or antibiotics) or **waste due to expiration**.

This project solves the "Last-Mile Visibility Gap" by centralizing inventory logs into **Snowflake**. We use **Dynamic Tables** to continuously calculate stock health and a **Streamlit Dashboard** to visualize "Red Zones" (critical stock) in real-time.

## 🚀 Key Features
* **📍 Real-Time Heatmap:** Instantly visualizes stock health across multiple locations using color-coded alerts (Red = Critical, Green = Safe).
* **⚠️ Predictive Alerts:** Automatically detects items that will run out within the lead time period.
* **📥 Field Data Upload:** Allows field staff to upload offline daily logs (CSV) directly to Snowflake via the dashboard.
* **🔄 Automated Data Pipeline:** Uses Snowflake Dynamic Tables to auto-refresh metrics every minute without manual intervention.
* **📦 Smart Reorder Calculation:** Suggests optimal reorder quantities based on average daily usage and lead time.

## 🛠️ Technology Stack
This project is built 100% inside Snowflake .

* **Database:** Snowflake (Storage for logs and dimension tables).
* **Data Pipeline:** Snowflake **Dynamic Tables** (Auto-refreshing business logic).
* **Scheduling:** Snowflake **Tasks** (Simulating live data ingestion).
* **Frontend:** **Streamlit in Snowflake** (Interactive Dashboard).
* **Data Engineering:** **Snowpark Python** (For handling CSV uploads and dataframe transformations).

## 📂 Repository Structure
```text
├── README.md             # Project documentation
├── setup.sql             # SQL script to create Tables, Views, Tasks, and Dynamic Tables
└── streamlit_app.py      # Python code for the Streamlit Dashboard
```

## ⚙️ How to Run This Project

### Step 1: Snowflake Backend Setup
1.  Login to your **Snowflake** account.
2.  Open a new **SQL Worksheet**.
3.  Copy the contents of `setup.sql` from this repository.
4.  Run all commands to set up the **Database**, **Schema**, **Dynamic Tables**, and **Mock Data Task**.

### Step 2: Streamlit Dashboard
1.  In Snowflake, navigate to **Streamlit** (on the left sidebar).
2.  Click **+ Streamlit App**.
3.  Name it: `Inventory Stock Alert`.
4.  Select Warehouse: `COMPUTE_WH` and Location: `AIFORGOOD_DB` / `INVENTORY`.
5.  Paste the contents of `streamlit_app.py` into the editor.
6.  Click **Run**.

## 🎥 Demo Scenario
To see the system in action:
1.  **View the Heatmap:** Observe the "Critical" (Red) items.
2.  **Upload Data:** Use the sidebar to upload a sample CSV log.
3.  **Watch Updates:** The **Dynamic Table** will process the new data, and the dashboard will update to reflect the new stock levels.

---
*Built for the Snowflake AI for Good Hackathon.*
