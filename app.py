from __future__ import annotations

import csv
import io
from collections import defaultdict
from datetime import date

from flask import Flask, render_template_string, request


app = Flask(__name__)

PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Weekly Sales Report Demo</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 960px; margin: 40px auto;
           padding: 0 20px; color: #172033; background: #f7f9fc; }
    .card { background: white; border-radius: 12px; padding: 24px;
            box-shadow: 0 4px 18px rgba(31,45,61,.08); }
    .stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
    .stat { background: #eef5ff; border-radius: 8px; padding: 16px; }
    .stat strong { display: block; font-size: 24px; }
    table { width: 100%; border-collapse: collapse; margin-top: 16px; }
    th, td { text-align: left; padding: 10px; border-bottom: 1px solid #e6eaf0; }
    input, button { padding: 10px 12px; }
    button { border: 0; border-radius: 6px; background: #1565d8;
             color: white; cursor: pointer; }
  </style>
</head>
<body>
  <div class="card">
    <h1>Weekly Sales Report</h1>
    <p>Upload a CSV with <code>date, product, region, units, revenue</code> columns.</p>
    <p><a href="/pricing">View service pricing</a></p>
    <form method="post" enctype="multipart/form-data">
      <input type="file" name="sales_file" accept=".csv" required>
      <button type="submit">Generate report</button>
    </form>
    {% if report %}
      <hr>
      <p><strong>Reporting period:</strong> {{ report.period }}</p>
      <div class="stats">
        <div class="stat"><span>Total revenue</span><strong>{{ report.currency }}{{ report.revenue }}</strong></div>
        <div class="stat"><span>Units sold</span><strong>{{ report.units }}</strong></div>
        <div class="stat"><span>Top region</span><strong>{{ report.top_region }}</strong></div>
      </div>
      <h2>Revenue by region</h2>
      <table>
        <tr><th>Region</th><th>Revenue</th></tr>
        {% for region, revenue in report.regions %}
          <tr><td>{{ region }}</td><td>{{ report.currency }}{{ revenue }}</td></tr>
        {% endfor %}
      </table>
    {% endif %}
  </div>
</body>
</html>
"""

PRICING_PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Service Pricing | Micah Jefferson</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 1120px; margin: 40px auto;
           padding: 0 20px; color: #172033; background: #f7f9fc; }
    a { color: #1565d8; }
    .intro, .service { background: white; border-radius: 12px; padding: 24px;
                       box-shadow: 0 4px 18px rgba(31,45,61,.08); }
    .intro { margin-bottom: 20px; }
    .service { margin: 20px 0; }
    .tiers { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
             gap: 12px; }
    .tier { border: 1px solid #e6eaf0; border-radius: 8px; padding: 18px; }
    .tier.featured { border: 2px solid #1565d8; background: #f5f9ff; }
    .tier h3 { margin-top: 0; }
    .price { color: #1565d8; font-size: 24px; font-weight: bold; }
    .tier ul { padding-left: 20px; }
    .tier li { margin: 8px 0; }
    @media (max-width: 720px) {
      .tiers { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <p><a href="/">Weekly Sales Report</a></p>
  <header class="intro">
    <h1>Automation Services &amp; Pricing</h1>
    <p>Choose a package for the outcome you need. All prices are in Kenyan shillings.</p>
  </header>
  {% for service in services %}
    <section class="service" aria-labelledby="service-{{ loop.index }}">
      <h2 id="service-{{ loop.index }}">{{ service.name }}</h2>
      <p>{{ service.description }}</p>
      <div class="tiers">
        {% for tier in tiers %}
          <article class="tier{% if tier.name == 'Standard' %} featured{% endif %}">
            <h3>{{ tier.name }}</h3>
            <p class="price">KES {{ tier.price }}</p>
            <ul>
              <li>{{ service.deliverables[loop.index0] }}</li>
              {% for inclusion in tier.inclusions %}
                <li>{{ inclusion }}</li>
              {% endfor %}
            </ul>
          </article>
        {% endfor %}
      </div>
    </section>
  {% endfor %}
</body>
</html>
"""

PRICING_SERVICES = [
    {
        "name": "Weekly Sales Report Automation",
        "description": "Turn your sales CSV into a clear weekly performance report.",
        "deliverables": [
            "Core report script for your agreed CSV format.",
            "Configured report, tested with your data.",
            "Configured report with tailored summaries and handover.",
        ],
    },
    {
        "name": "Client Follow-up Email Drafter",
        "description": "Draft consistent client follow-ups from details you provide.",
        "deliverables": [
            "Command-line email draft template.",
            "Set up the drafter for your workflow and tone.",
            "Customized drafting workflow and handover.",
        ],
    },
    {
        "name": "Document Analyzer",
        "description": "Extract useful information from your business documents.",
        "deliverables": [
            "Core extraction script for one agreed document type.",
            "Configured extraction workflow, tested on sample documents.",
            "Tailored extraction workflow with detailed handover.",
        ],
    },
]

PRICING_TIERS = [
    {
        "name": "Basic",
        "price": "10,000",
        "inclusions": ["Source code and README; no support."],
    },
    {
        "name": "Standard",
        "price": "18,000",
        "inclusions": ["Setup", "30-day support", "One revision"],
    },
    {
        "name": "Premium",
        "price": "28,000",
        "inclusions": [
            "Setup",
            "90-day support",
            "Three revisions",
            "Monthly check-in call",
        ],
    },
]


def generate_report(file_storage):
    text = file_storage.stream.read().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    required = {"date", "product", "region", "units", "revenue"}
    if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
        raise ValueError("CSV must contain: date, product, region, units, revenue")

    dates = []
    units = 0
    revenue = 0.0
    regional_revenue = defaultdict(float)

    for row in reader:
        dates.append(date.fromisoformat(row["date"].strip()))
        units += int(row["units"])
        amount = float(row["revenue"])
        revenue += amount
        regional_revenue[row["region"].strip()] += amount

    if not dates:
        raise ValueError("The CSV contains no sales records.")

    regions = sorted(regional_revenue.items(), key=lambda item: item[1], reverse=True)
    top_region = regions[0][0] if regions else "N/A"
    period = f"{min(dates).isoformat()} to {max(dates).isoformat()}"
    return {
        "period": period,
        "currency": "KES ",
        "revenue": f"{revenue:,.2f}",
        "units": f"{units:,}",
        "top_region": top_region,
        "regions": [(name, f"{amount:,.2f}") for name, amount in regions],
    }


@app.get("/")
def home():
    return render_template_string(PAGE, report=None)


@app.get("/pricing")
def pricing():
    return render_template_string(
        PRICING_PAGE, services=PRICING_SERVICES, tiers=PRICING_TIERS
    )


@app.post("/")
def upload():
    file = request.files.get("sales_file")
    if not file or not file.filename:
        return render_template_string(PAGE, report=None)
    try:
        report = generate_report(file)
    except (UnicodeDecodeError, ValueError, KeyError) as exc:
        return render_template_string(PAGE, report=None), 400
    return render_template_string(PAGE, report=report)


if __name__ == "__main__":
    app.run(debug=True)
