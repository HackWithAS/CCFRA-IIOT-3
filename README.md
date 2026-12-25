# Credit Card Fraud Risk Analysis

A Power BI and Data Analytics project focused on identifying fraud patterns in credit card transactions through interactive dashboards and visual analytics.

## Project Overview

This project analyzes historical credit card transaction data to identify suspicious patterns, fraud-prone categories, high-risk locations, and transaction trends. The dashboard helps visualize fraud metrics and supports decision-making for fraud monitoring.

## Features

* Fraud Rate KPI Tracking
* Fraud Type vs Transaction Category Analysis
* Risk Level Distribution Visualization
* State-wise Fraud Detection Analysis
* Monthly Fraud Trend Monitoring
* Interactive Filters / Slicers

## Tech Stack

* Power BI
* Power Query
* DAX
* Microsoft Excel / CSV
* Python (existing Autoencoder notebook, training not reverified)

## Files Included

* `report.pdf` – Detailed Project Report
* `dashboard.pbix` – Power BI Dashboard File
* `dashboard.pbix.zip` – archived Power BI dashboard
* `autoencoder-model(1).ipynb` – the actual Jupyter notebook (JSON)
* `autoencoder-model-export.html` – unchanged HTML/Excel-style export formerly mislabeled as a notebook; not executable in Jupyter
* `Dashboard.png` – dashboard preview

## Notebook and dashboard usage

Open `dashboard.pbix` in Power BI Desktop. Open the actual notebook
`autoencoder-model(1).ipynb` using Jupyter only after reviewing the cells,
their dataset/setup requirements and original dependencies. The notebook
contains existing code and references external or local data; its training
and reported accuracy have not been rerun or independently validated.
The HTML export is preserved as a historical file, not as a second runnable
notebook. No credit-card dataset is included in the tracked source list;
do not assume that private records can be used or redistributed.

The dashboard metrics below are the previously reported project observations,
not new measurements or verified real-world fraud rates.

## Key Insights

* Fraud Rate Observed: 28.60%
* Top Fraud Type: Card Not Present
* Highest Fraud States: Maharashtra, Karnataka, Rajasthan
* Fraud Peaks During: July, August, December

## Dashboard Preview

<img src="Dashboard.png" alt="Dashboard image">

## Future Improvements

* Real-time Fraud Monitoring
* Machine Learning Based Prediction
* Alert System Integration
* Web Dashboard Deployment

## Author

**Ayush Sharma**
B.Tech CSE | Data Analytics & Cyber Security Enthusiast
GitHub: https://github.com/Hackwithas
LinkedIn: https://linkedin.com/in/hackwithas
