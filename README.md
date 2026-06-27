# Shipping Record Automation Tool

## Overview

The Shipping Record Automation Tool is a Python-based automation solution that extracts multi-year shipment records from an internal web-based shipping record system, consolidates downloaded Excel files, and generates a summarized CSV dataset for further analysis.

The tool automates repetitive manual tasks including web navigation, Excel downloads, file management, data cleansing, and aggregation.

Finally, the application is packaged as a standalone Windows executable using PyInstaller, allowing colleagues to use the tool without installing Python.

---

## Business Problem

The original workflow required users to:

* Search shipment records year by year
* Download one Excel file for each year
* Merge multiple Excel files manually
* Perform data aggregation in Excel

This process was repetitive, time-consuming, and prone to manual errors.

---

## Solution

The application automates the complete workflow.

### Features

* Automated login and navigation of an internal web system
* Multi-year shipment record extraction
* Automatic Excel download management
* Intelligent download completion detection
* Automatic file renaming
* Data cleansing using Pandas
* Model-level shipment aggregation
* CSV generation for downstream analysis
* Standalone executable deployment (PyInstaller)

---

## Workflow

```text
User Input
(Start Year / End Year / Country / Customer)

            │
            ▼

Internal Shipping Record System
(Selenium Automation)

            │
            ▼

Download Annual Excel Files

            │
            ▼

Automatic File Organization

            │
            ▼

Read Excel Files with Pandas

            │
            ▼

Merge & Clean Data

            │
            ▼

Group by
Country / Year / Customer /
Model / Model Code 

            │
            ▼

model_summary.csv
```

---

## Technology Stack

* Python
* Selenium
* Pandas
* Microsoft Edge WebDriver
* PyInstaller

---

## Before vs After

| Process                           | Manual     | Automated |
| --------------------------------- | ---------- | --------- |
| Shipment Record Search & Download | 4 min      | Automatic |
| Merge 10 Excel Files              | 13 min     | Automatic |
| Data Aggregation                  | 3 min      | Automatic |
| **Total Processing Time**         | **20 min** | **3 min** |

**Time Reduction:** **85%**

---

## Business Impact

* Reduced manual processing time from **20 minutes to approximately 3 minutes**.
* Eliminated repetitive yearly searches and manual Excel operations.
* Standardized shipment record aggregation across multiple years.
* Improved data consistency by removing manual copy-and-paste operations.
* Distributed as a standalone executable for colleagues without requiring a Python environment.

---

## Sample Output

```
model_summary.csv
```

The generated CSV contains:

* Country
* Country Code
* Shipment Year
* Customer Code
* Model
* Model Code
* *** Code
* Shipment Count

The output can be directly used for Power BI, Tableau, Excel, or SQL-based analysis.

---

## Repository Structure

```
shipping-record-automation-tool/

├── src/
│   └── shipping_record_automation.py
│
├── screenshots/
│   ├── console_execution.png
│   ├── workflow.png
│   └── output_csv.png
│
├── sample_output/
│   └── model_summary_sample.csv
│
├── docs/
│   └── workflow.html
│
├── requirements.txt
└── README.md
```

---

## Future Improvements

* Docker containerization
* Scheduled execution using Apache Airflow
* PostgreSQL integration
* Interactive Power BI dashboard
* Automatic report generation
