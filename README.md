# Support Ticket Analytics Dashboard

## Overview
The Support Ticket Analytics Dashboard is a comprehensive data pipeline and visualization project designed to analyze and extract insights from a large volume of customer support tickets. 

This project simulates a real-world scenario by processing 50,000+ support tickets, performing Exploratory Data Analysis (EDA) to identify seasonal volume spikes, and optimizing data retrieval for rapid dashboard loading. The interactive Streamlit dashboard provides actionable insights into escalation bottlenecks and team workloads.

## Features
* **Custom Data Generation**: A robust script that procedurally generates 55,000 synthetic support tickets, accurately reflecting seasonal peaks (40% higher volume in November/December) and escalation delays.
* **Optimized ETL Pipeline**: Extracts data from CSV, transforms and cleans the dates, and loads it into a local SQLite database. Uses strategic SQL indexing to drop query load times drastically (from ~8s to ~1.2s).
* **Interactive Dashboard (6 Modules)**:
  * **KPI Summary**: High-level overview of total volume, average resolution times, and escalation rates.
  * **Volume Over Time**: Time-series analysis highlighting peak months.
  * **Escalation Bottlenecks**: Analyzes resolution times across different escalation tiers to pinpoint workflow issues.
  * **Category Breakdown**: Distribution of ticket types.
  * **Resolution Time Distribution**: Frequency histogram of how fast tickets are resolved.
  * **Department Workload**: Stacked analysis of open vs. closed tickets per department.

## Tech Stack
* **Language**: Python 3.x
* **Data Processing**: Pandas, NumPy
* **Database**: SQLite3
* **Visualization**: Streamlit, Plotly
* **Data Generation**: Faker

## Installation

1. **Clone or Download the Repository**
2. **Navigate to the Project Directory**:
   ```bash
   cd "Support Ticket Analytics Dashboard"
   ```
3. **Install Dependencies**:
   It is recommended to use a virtual environment.
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### 1. Generate the Synthetic Dataset
First, generate the raw ticket data. This will create a `data/raw_tickets.csv` file containing roughly 55,000 records.
```bash
python src/data_generator.py
```

### 2. Run the ETL Pipeline
Extract the raw CSV data, apply transformations, build the SQLite database (`data/tickets.db`), and create the necessary indexes for optimization.
```bash
python src/etl.py
```

### 3. Launch the Dashboard
Start the Streamlit web application.
```bash
python -m streamlit run app.py
```
*Note: Depending on your system path, you may also be able to simply run `streamlit run app.py`.*

The dashboard will open automatically in your default web browser (typically at `http://localhost:8501`). Use the sidebar to filter data by date range, department, and priority to interact with the visualizations.
