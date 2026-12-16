# Enterprise BI & Delivery Automation Hub

A self-contained Streamlit dashboard for monitoring B2B software and e-commerce revenue, project delivery, and customer outcomes. It generates a reproducible 2,000-record portfolio locally at startup—no external data files, API keys, or database are needed.

## Features

- Sidebar filters for region, client tier, and service line
- KPI cards for total revenue, net profit margin, on-time delivery, and average CSAT
- Interactive monthly revenue, service-line revenue, delivery health, and regional profit charts
- Automated executive insights that respond to the selected portfolio
- Excel export with the filtered detail and a summary worksheet

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The sample data is generated in `app.py` with a fixed random seed. Dates span from January 2024 through the current date, so the dashboard and all four charts work immediately without preparing a CSV.

## Data model

The generated dataset contains 2,000 engagement records and the following fields:

| Column | Description |
| --- | --- |
| `Date` | Engagement reporting date |
| `Region` | North America, EMEA, APAC, or LATAM |
| `Client_Tier` | Enterprise, Strategic, Mid-Market, or SMB |
| `Service_Line` | Implementation, Managed Services, Data & Analytics, E-Commerce Enablement, or Cloud & Integration |
| `Revenue`, `Cost`, `Profit` | Engagement-level financials in USD |
| `Delivery_Status` | On Time, At Risk, or Delayed |
| `Sprint_Velocity` | Delivery velocity in points |
| `CSAT_Score` | Customer satisfaction on a 1–5 scale |

## Power BI workflow

Use the Excel export as a ready-to-import reporting snapshot:

1. Select the portfolio segment in the Streamlit dashboard and download the `.xlsx` report.
2. In Power BI Desktop, choose **Get data → Excel workbook** and import `Filtered Portfolio` and `Executive Summary`.
3. Set `Date` to the Date data type and financial columns to Currency. Relate the summary to detail only when building a model that needs it; otherwise, use the detail worksheet as the fact table.
4. Build a date hierarchy and measures for revenue, profit, margin, on-time delivery, and average CSAT. Publish the report to Power BI Service and configure refresh when replacing the exported workbook with a managed source.

The included app is a lightweight operational view; Power BI is the natural next step for governed semantic models, scheduled refresh, row-level security, and organization-wide distribution.

## IBM Cognos Analytics workflow

The exported workbook can also seed a Cognos Analytics dashboard:

1. Upload the `.xlsx` file as a data source in Cognos Analytics or place it in an approved shared data location.
2. Import the filtered portfolio worksheet into a data module, confirm field types, and identify `Date` as the time dimension.
3. Create dashboard visualizations for monthly revenue, service-line mix, delivery status, and regional profit; add filters for region, tier, and service line.
4. Share or schedule the dashboard using your organization's Cognos permissions and governance practices.

Cognos Analytics provides governed enterprise reporting and distribution; the Streamlit app provides an immediately runnable, code-first dashboard and report export.

## Requirements

Dependencies are listed in [`requirements.txt`](requirements.txt): Streamlit, pandas, NumPy, Plotly, and openpyxl.
