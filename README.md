# Python Reporting & Workflow Automation

**Built by Micah Jefferson**

## Fiverr profile copy

**Specialist headline:** Python Sales Reporting Automation | CSV-to-Weekly Business Reports

**Outcome-focused bio:** I help Kenyan wholesalers and small-business teams turn spreadsheet sales data into accurate weekly reports, reducing manual copy-and-paste and giving managers a clear view of revenue, units sold, and regional performance. I build practical Python automations, test them with your data, and provide clear setup and handover instructions. Share a sample CSV and your reporting workflow to get started.

## Portfolio

### 1. Weekly Sales Report Generator

**Problem solved:** Compiling weekly spreadsheet sales figures by hand makes it harder for managers to get a consistent, timely view of performance.

**What it does:** Upload a CSV and get the reporting period, total revenue, units sold, top-performing region, and revenue ranked by region. It rejects files with missing required columns, invalid values, or no sales rows instead of creating a misleading report.

**Try it:** Run the Flask app below and upload [`sample_sales.csv`](./sample_sales.csv).

### 2. Client Follow-up Email Drafter

**Problem solved:** Rewriting routine follow-up emails takes time and can lead to missing the key context or next step.

**What it does:** Creates a concise email draft from details you provide, without inventing client facts or sending anything automatically.

**Try it:**

```powershell
python email_drafter.py --name "Amina" --company "Acme Ltd" --context "the sales report" --next-step "Could you share the latest CSV?"
```

## Run the sales report app

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` and upload `sample_sales.csv` or a CSV with these columns:

```text
date,product,region,units,revenue
```

## Test

```powershell
python -m unittest test_app.py
```
