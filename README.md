# Predictive Maintenance & Agentic AI Industrial System

This is a complete, industry-grade predictive maintenance application powered by Machine Learning and an Agentic AI reasoning layer.

## Features
- **ML Engine**: Random Forest models for failure probability and RUL estimation.
- **Agentic AI**: 5 specialized agents (Monitoring, Diagnostic, Planning, Action, Communication) that collaborate to handle anomalies.
- **Modern Dashboard**: Industrial dark theme with real-time Chart.js integration.
- **Reporting**: Automated PDF generation for maintenance insights.
- **Admin Control**: CSV data upload and system monitoring.

## Setup Instructions

### 1. Prerequisites
- Python 3.8+
- pip

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Initialize Models (Already Done)
If you need to retrain the models:
```bash
python mlmodel/trainer.py
```

### 4. Start the Application
```bash
python app.py
```
Open your browser and navigate to `http://127.0.0.1:5000`.

## How to Use
1. **Explore History**: The system comes pre-initialized with a SQLite database.
2. **Simulate Live Run**: Go to the **Dashboard** and click "Simulate Sensor Run".
3. **Trace Reasoning**: Visit **Agent Activity** to see how the AI agents diagnosed the simulated data.
4. **Generate Report**: Go to **Reports** and download a PDF summary of any recorded run.
5. **Bulk Upload**: Use the **Admin** panel to upload `mlmodel/sample_sensor_data.csv`.
