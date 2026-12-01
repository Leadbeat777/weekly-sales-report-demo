# Weekly Sales Report Generator

**Built by Micah Jefferson**

## Service positioning

**One-sentence service description:** I help Kenyan wholesale, retail, and services teams cut weekly reporting time by turning spreadsheet data into clear, scheduled sales reports.

**Ideal client:** My ideal client is a founder or operations manager at a Kenyan wholesale, retail, or services business with 5 to 50 staff. They are spending hours on repetitive data and communication tasks that Python can handle automatically, and they want a dependable freelancer who builds a working solution, explains it clearly, and remains available when something breaks.

## What I built

This demo turns a CSV sales export into a polished weekly report showing total revenue, units sold, the top region, and regional revenue rankings. It demonstrates the core of a client-ready report service: upload messy spreadsheet data, calculate reliable totals, and present a clear result in under a minute.

## Run it

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`, then upload `sample_sales.csv` or a CSV with these columns:

```text
date,product,region,units,revenue
```

## Test it

```powershell
python -m unittest test_app.py
```
