# Data Storm 7.0 - Latent Potential Estimation Pipeline
**Team:** Cyber Riders

## Overview
This repository contains an end-to-end Data Lakehouse pipeline designed to estimate the Maximum Monthly Purchase Potential (in liters) for 20,000 traditional retail outlets. 

Because FMCG historical sales data is right-censored by systemic constraints (e.g., credit limits, stockouts), predicting central tendency (mean) is fundamentally flawed. This pipeline resolves that by utilizing a 95th-percentile **Quantile Regression** model trained on internal historical velocity and external geographic catchment drivers (POI data).

## Architecture Highlights
* **Lakehouse Structure:** Strict separation of `Bronze` (raw), `Silver` (sanitized/quarantined), and `Gold` (feature-engineered) layers.
* **Data Forensics:** Automated, parameterizable checks route legacy system artifacts and anomalies into a dedicated `quarantine` store rather than silently dropping them.
* **External Integration:** Utilizes the Overpass API (OpenStreetMap) to scrape external foot-traffic drivers (schools, transit stops) based on outlet coordinates.

## Prerequisites
This pipeline was developed and tested on macOS (Python 3.9+). Ensure you have the following libraries installed:

`pip3 install pandas statsmodels requests pyarrow`

## Directory Structure
To run the pipeline locally, ensure your raw dataset files are placed in the `data/bronze/` directory before execution. 

```text
├── data/
│   ├── bronze/                   # Drop raw .csv files here
│   ├── silver/
│   │   └── quarantine/           # Rejected records stored here
│   └── gold/                     # Model-ready features
├── output/                       # Final predictions output
├── 1_bronze_ingestion.py
├── 2_silver_forensics.py
├── 5_poi_scraping.py             
├── 3_gold_feature_engineering.py
├── 4_modeling_potential.py
├── .gitignore
└── README.md