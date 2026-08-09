# Business KPI Anomaly Detection & Alerting Agent

An end-to-end analytics automation project that reads business data from Excel, detects unusual KPI movements, explains what changed in plain English, logs the incident and can send an email alert to a stakeholder.

The aim is simple: instead of waiting for a manager to open a spreadsheet and notice that something looks wrong, the system checks the data automatically and surfaces the issue first.

![AI Anomaly Agent dashboard](images/ai-anomaly-agent-thumbnail.png)

## Why I built this

A normal exploratory data analysis notebook is useful for understanding a dataset, but it is still a one-off piece of analysis.

In a real business setting, teams usually care about a different question:

**Can the data be monitored continuously and can someone be warned when an important metric behaves unusually?**

This project was built around that problem.

It takes a common business input format, Excel, and turns it into a small monitoring workflow that can:

- read daily business data
- compare the latest result with recent behaviour
- detect unusual movements
- classify the severity of an anomaly
- explain the possible business meaning
- record the alert
- send an email when action may be needed

The result is closer to a small analytics product than a static notebook.

## Business scenario

The project uses a synthetic e-commerce dataset covering 180 days of trading activity.

The main KPIs are:

- Traffic
- Orders
- Conversion Rate
- Average Order Value
- Revenue
- Marketing Cost
- Refunds
- Refund Rate

The dataset is synthetic, but the metrics are linked together so the numbers behave like a real trading dataset.

For example, orders are influenced by traffic and conversion rate, while revenue is influenced by orders and average order value.

I also inserted a small number of known incidents into the data, including:

- a large traffic spike with weaker conversion
- an order and revenue decline
- a marketing cost spike
- a refund surge
- an unusually strong conversion day

This makes it possible to test whether the monitoring logic can detect meaningful events rather than only random noise.

## End-to-end workflow

```text
Excel business data
        |
        v
Data loading and validation
        |
        v
7-day rolling baseline
        |
        v
Z-score anomaly detection
        |
        v
Direction + severity classification
        |
        v
Business-friendly explanation
        |
        +--------------------+
        |                    |
        v                    v
 Alert history          Email alert
        |
        v
Manager reviews the issue
```

## How the anomaly detection works

For each monitored KPI, the latest value is compared with the previous seven days.

The system calculates:

- the 7-day average
- the 7-day standard deviation
- the percentage difference from the baseline
- the z-score

The z-score is calculated as:

```text
z = (current value - 7-day average) / 7-day standard deviation
```

The current threshold is:

| Absolute z-score | Result |
|---|---|
| Below 2.0 | Normal |
| 2.0 to 2.49 | Medium anomaly |
| 2.5 to 2.99 | High anomaly |
| 3.0 or above | Critical anomaly |

I chose a simple statistical method deliberately.

The goal of the project is not to use a complicated model for the sake of it. The detection logic should be easy to explain, inspect and challenge. In a real business environment that matters because stakeholders need to understand why an alert was triggered.

## Day 1: Data and metric monitoring

The first part of the project builds the data layer.

The Excel workbook contains 180 days of synthetic business data and the monitoring sheet calculates a rolling baseline for six important KPIs.

The workbook checks:

- current value
- recent average
- recent standard deviation
- percentage movement
- anomaly direction
- anomaly severity

The workbook is therefore useful even without the Python automation.

## Day 2: Anomaly interpretation

The second part converts the statistical result into something a business user can understand.

Instead of only returning:

```text
Z-score = -3.2
```

the project can produce an explanation such as:

> Revenue is materially below its recent baseline. Inspect orders, conversion and average order value.

The explanation rules are intentionally transparent.

For example:

- a fall in orders suggests checking traffic and conversion
- a fall in conversion suggests checking traffic quality or checkout friction
- a rise in marketing cost suggests checking campaign changes and return on spend
- a rise in refunds suggests checking product, fulfilment or customer service issues

This keeps the analytics connected to possible business actions.

## Day 3: Automation and alerting

The final part turns the analysis into a watcher.

The Python script:

1. reads the Excel workbook
2. sorts the data by date
3. takes the latest observation
4. calculates the previous 7-day baseline
5. checks each KPI for an anomaly
6. creates a short business summary
7. writes triggered alerts to `alert_history.csv`
8. sends an email if at least one anomaly is detected

If no anomaly is found, no email is sent.

That avoids sending unnecessary alerts every day.

## Email alerting

The project supports SMTP email.

The script expects email settings through environment variables rather than storing passwords inside the code.

Required values are:

```text
SMTP_HOST
SMTP_PORT
SMTP_USERNAME
SMTP_PASSWORD
ALERT_FROM
ALERT_TO
```

An example template is included in `.env.example`.

For Gmail, an App Password should be used rather than a normal account password.

## What makes the project "AI"

The anomaly detection itself is statistical, not AI.

That distinction is important.

The current version uses a transparent rules layer to translate anomalies into business language. This is deliberate because it keeps the project reproducible and easy to audit.

A natural next step is to connect the flagged anomalies to a large language model so the system can reason across several KPIs together and create a more flexible executive summary.

For example, instead of treating revenue, traffic and conversion as three separate alerts, an LLM layer could produce:

> Traffic increased sharply but conversion fell at the same time. The extra volume did not translate into proportional sales, which may point to weaker campaign traffic quality.

The statistical engine would still decide **what is unusual**. The AI layer would help explain **what the combination of signals may mean**.

This separation keeps the system more trustworthy.

## Excel workbook

The workbook contains the following sheets:

### `Business_Data`

The synthetic daily source dataset.

### `Anomaly_Monitor`

The monitoring engine.

It contains:

- current KPI value
- 7-day average
- standard deviation
- z-score
- percentage movement
- direction
- severity
- anomaly flag
- business explanation

### `Dashboard`

A simple management view showing:

- latest revenue
- latest orders
- latest conversion rate
- latest refunds
- anomaly counts
- KPI trend charts

### `Alert_Log`

A historical record of anomalies detected across the dataset.

### `Email_Alert`

An example of the stakeholder-facing alert generated when a material anomaly is found.

## Example alert

A typical email may look like this:

```text
Subject: [CRITICAL] KPI anomaly alert - Conversion Rate

Automated KPI monitoring detected unusual business movement.

Conversion Rate is 18.2% above its 7-day baseline
(z-score 3.67, Critical).

Conversion is unusually high. Identify the offer,
page or channel driving the lift.

Please review the underlying data and confirm
whether the movement is expected.
```

## Dashboard preview

![Dashboard preview](images/dashboard-preview.png)

## Project structure

```text
AI_Anomaly_Agent/
|
|-- AI_Anomaly_Agent_Portfolio_Project.xlsx
|-- ai_anomaly_agent.py
|-- requirements.txt
|-- .env.example
|-- sample_alert_history.csv
|-- README.md
|
`-- images/
    |-- ai-anomaly-agent-thumbnail.png
    `-- dashboard-preview.png
```

## How to run the project

### 1. Clone the repository

```bash
git clone https://github.com/yasirsavanur/AI_Anomaly_Agent.git
cd AI_Anomaly_Agent
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install the dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the agent without email

The script can be run without adding email credentials.

```bash
python ai_anomaly_agent.py
```

If the latest date contains an anomaly, the result is printed in the terminal and written to the alert log.

If SMTP variables are missing, the email step is skipped safely.

### 5. Enable email alerts

Set the values from `.env.example` as environment variables.

Then run:

```bash
python ai_anomaly_agent.py
```

If an anomaly is detected and the SMTP settings are valid, the email will be sent.

## Automation options

The Python script can be scheduled rather than run manually.

Possible options include:

- Windows Task Scheduler
- cron on Linux or macOS
- GitHub Actions
- Azure Functions
- AWS Lambda
- a company orchestration tool such as Airflow

A simple production setup could run the script once every morning after the daily Excel file is updated.

## Skills demonstrated

This project combines several areas that commonly appear in data analyst work:

**Data handling**

- Excel
- pandas
- data validation
- time-series data
- rolling calculations

**Analytics**

- baseline modelling
- standard deviation
- z-scores
- anomaly detection
- percentage variance analysis

**Automation**

- Python scripting
- conditional workflows
- alert logging
- SMTP email
- environment variables

**Business analysis**

- KPI monitoring
- commercial interpretation
- stakeholder-focused summaries
- translating technical output into business language

**Product thinking**

- moving from a one-off analysis to a repeatable monitoring process
- designing output around a manager's decision rather than around the analyst's code
- keeping the detection method simple enough to explain and audit

## Business value

A manager should not need to manually inspect every KPI every morning.

A monitoring workflow like this can help a team:

- identify material changes earlier
- reduce repetitive spreadsheet checking
- focus attention on exceptions
- keep an audit trail of alerts
- communicate unusual movements quickly
- investigate issues before the next reporting cycle

The project is intentionally small, but the same pattern can be applied to sales, operations, finance, customer service, supply chain or product analytics.

## Limitations

This is a portfolio project, so there are several areas I would change before using the same design in production.

### A fixed 7-day baseline is not suitable for every metric

Some businesses have strong weekly, monthly or seasonal patterns.

A production model could compare Monday with previous Mondays or use a longer seasonal baseline.

### Z-scores assume reasonably stable behaviour

For highly skewed metrics, another method may work better.

Possible alternatives include:

- median absolute deviation
- interquartile range
- EWMA
- Isolation Forest
- forecasting residuals

### Correlated anomalies are handled separately

The current system checks each KPI independently.

A more advanced version could detect relationships between metrics and explain combined patterns.

### Email is only one alert channel

A production version could also send alerts to:

- Microsoft Teams
- Slack
- Power BI
- a ticketing system

## Next improvements

The main improvements I would make are:

1. add an LLM interpretation layer for multi-KPI summaries
2. introduce day-of-week seasonality
3. allow different thresholds for different KPIs
4. add configurable alert suppression to reduce repeated warnings
5. log alerts to SQL rather than CSV
6. send alerts to Teams or Slack
7. deploy the monitoring job to the cloud
8. add tests for the anomaly rules
9. add a configuration file so business users can change thresholds without editing Python

## What I would explain in an interview

The project started from a simple question:

**How can I turn a spreadsheet analysis into something that continuously monitors the business?**

I used a transparent 7-day z-score method because it is easy to validate and explain. The Python layer reproduces the monitoring logic, records the anomaly and only sends an alert when something breaches the threshold.

The important design choice was separating detection from interpretation.

The statistical layer decides whether the number is unusual. The explanation layer then turns that result into something useful to a stakeholder.

That makes it easier to audit the system and also gives a clear place to add an LLM later without allowing the LLM to decide whether an anomaly exists.

## Author

**Yasir Savanur**

Data Analyst | MSc Business Analytics

Portfolio: [yasirsavanur.github.io](https://yasirsavanur.github.io/)
