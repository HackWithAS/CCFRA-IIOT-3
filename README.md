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
* `dashboard.pbix.zip` – alternate-extension copy of `dashboard.pbix`, not a separately compressed backup at this revision
* `autoencoder-model(1).ipynb` – the actual Jupyter notebook (JSON)
* `autoencoder-model-export.html` – unchanged HTML/Excel-style export formerly mislabeled as a notebook; not executable in Jupyter
* `Dashboard.png` – dashboard preview

## Notebook and dashboard usage

Open `dashboard.pbix` directly in Power BI Desktop. At this revision, both
`dashboard.pbix` and `dashboard.pbix.zip` have the same Git blob ID and file
size. The `.zip` name is not evidence of an independent backup or a wrapper
archive containing another PBIX file. Neither file has been opened to verify
its internal contents. To compare the current local copies without editing,
extracting or launching either file, run from the repository folder:

```sh
git hash-object -- dashboard.pbix dashboard.pbix.zip
```

Matching object IDs indicate identical contents. Different IDs indicate that
the copies differ; preserve both until you have reviewed their provenance.

Open the actual notebook
`autoencoder-model(1).ipynb` using Jupyter only after reviewing the cells,
their dataset/setup requirements and original dependencies. The notebook
contains existing code and references external or local data; its training
and reported accuracy have not been rerun or independently validated.
The HTML export is preserved as a historical file, not as a second runnable
notebook.

### Safe offline preflight (Python standard library only)

From the repository root, run:

```sh
python check_notebook.py
python -m unittest -v test_check_notebook
```

The preflight checks version-4 notebook JSON and compiles each plain-Python
code cell independently. Duplicate JSON keys, nonstandard numeric constants
and structural nesting beyond 128 levels are rejected; this is not a full nbformat schema
validator. It checks only the HTML file header and optionally
compares the dashboard copies (hashing bytes, never opening their contents):

```sh
python check_notebook.py --compare-dashboard dashboard.pbix dashboard.pbix.zip
```

This check does not execute a kernel, install dependencies, download data,
render historical output, train the model or validate reported metrics.
The tests use synthetic files; treat a syntax pass as preparation for
reviewing dependencies and data leakage, not a reproducibility guarantee.

### Reproduction barriers identified from notebook source

- The notebook declares Python 3.13.5, but dependencies are not pinned. Its
  imports include pandas, Keras, NumPy, scikit-learn, Matplotlib and Seaborn.
  The notebook uses a local Windows CSV path and expects a `Class` field.
  Supply only appropriately licensed, de-identified input in a local copy.
- The notebook uses pandas `DataFrame.append`, which is unavailable in recent
  pandas releases. Review compatibility before trying a new environment;
  notebook execution and version compatibility have not been established.
- The source fits a min-max scaler on all included rows before the classifier
  split. Its latent representation is also derived from an autoencoder trained
  before that split, including normal samples later used for classifier
  evaluation. This can leak information into held-out measurements. For a
  credible evaluation, establish disjoint partitions before fitting any
  preprocessing or representation learner, and retain an untouched test set.
  Report class-aware metrics such as precision, recall and a confusion matrix;
  the historical accuracy alone is not evidence of out-of-sample performance.

No standalone credit-card dataset appears in the tracked file list.
The dashboard and notebook outputs may themselves contain embedded records;
that has not been inspected or verified. Review and remove any private data
before redistributing a dashboard, report, notebook or its rendered output.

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
