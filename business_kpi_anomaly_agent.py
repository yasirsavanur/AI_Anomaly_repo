from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from datetime import datetime

import pandas as pd

WORKBOOK = Path("Business_KPI_Anomaly_Detection_Alerting_Agent.xlsx")
DATA_SHEET = "Business_Data"
ALERT_LOG = Path("alert_history.csv")
METRICS = ["Traffic", "Orders", "Conversion Rate", "Revenue", "Marketing Cost", "Refunds"]
Z_THRESHOLD = 2.0


def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name=DATA_SHEET)
    df["Date"] = pd.to_datetime(df["Date"])
    return df.sort_values("Date").reset_index(drop=True)


def detect_latest_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    if len(df) < 8:
        raise ValueError("At least 8 rows are required for a 7-day baseline.")

    current = df.iloc[-1]
    baseline = df.iloc[-8:-1]
    alerts = []

    for metric in METRICS:
        avg = baseline[metric].mean()
        std = baseline[metric].std(ddof=1)
        value = current[metric]
        z_score = 0.0 if pd.isna(std) or std == 0 else (value - avg) / std
        pct_change = 0.0 if avg == 0 else (value - avg) / avg

        if abs(z_score) >= Z_THRESHOLD:
            severity = (
                "Critical" if abs(z_score) >= 3
                else "High" if abs(z_score) >= 2.5
                else "Medium"
            )
            alerts.append({
                "Date": current["Date"],
                "Metric": metric,
                "Current Value": value,
                "7-Day Avg": avg,
                "Z-Score": z_score,
                "% vs Baseline": pct_change,
                "Direction": "Up" if value > avg else "Down",
                "Severity": severity,
            })

    return pd.DataFrame(alerts)


def explain(row: pd.Series) -> str:
    rules = {
        ("Traffic", "Up"): "Traffic is materially above baseline; check campaign or channel mix.",
        ("Traffic", "Down"): "Traffic is materially below baseline; investigate acquisition or site availability.",
        ("Orders", "Up"): "Orders are unusually strong versus the recent baseline.",
        ("Orders", "Down"): "Orders have fallen unusually; review traffic and conversion drivers.",
        ("Conversion Rate", "Up"): "Conversion is unusually high; identify the offer, page or channel driving the lift.",
        ("Conversion Rate", "Down"): "Conversion has dropped unusually; review traffic quality or checkout friction.",
        ("Revenue", "Up"): "Revenue is materially above baseline; validate whether orders or basket value explains it.",
        ("Revenue", "Down"): "Revenue is materially below baseline; inspect orders, conversion and basket value.",
        ("Marketing Cost", "Up"): "Marketing spend has spiked; verify campaign changes and return on spend.",
        ("Marketing Cost", "Down"): "Marketing spend is unusually low; confirm campaigns are running as planned.",
        ("Refunds", "Up"): "Refunds are unusually high; investigate product, fulfilment or service issues.",
        ("Refunds", "Down"): "Refunds are unusually low versus baseline.",
    }
    return rules.get((row["Metric"], row["Direction"]), "Review the metric and related drivers.")


def build_summary(alerts: pd.DataFrame) -> str:
    if alerts.empty:
        return "No KPI anomalies were detected."

    paragraphs = []
    for _, row in alerts.iterrows():
        relation = "above" if row["% vs Baseline"] >= 0 else "below"
        paragraphs.append(
            f"{row['Metric']} is {abs(row['% vs Baseline']):.1%} {relation} its 7-day baseline "
            f"(z-score {row['Z-Score']:.2f}, {row['Severity']}). {explain(row)}"
        )
    return "\n\n".join(paragraphs)


def append_alert_log(alerts: pd.DataFrame) -> None:
    if alerts.empty:
        return

    output = alerts.copy()
    output["Business Explanation"] = output.apply(explain, axis=1)
    output["Logged At"] = datetime.now()

    exists = ALERT_LOG.exists()
    output.to_csv(
        ALERT_LOG,
        mode="a" if exists else "w",
        header=not exists,
        index=False,
    )


def send_email(alerts: pd.DataFrame, summary: str) -> None:
    if alerts.empty:
        print("No anomalies detected. Email not sent.")
        return

    required = [
        "SMTP_HOST", "SMTP_PORT", "SMTP_USERNAME",
        "SMTP_PASSWORD", "ALERT_FROM", "ALERT_TO",
    ]
    missing = [key for key in required if not os.getenv(key)]

    if missing:
        print("Anomaly detected, but email not sent. Missing:", ", ".join(missing))
        return

    severity_rank = {"Medium": 1, "High": 2, "Critical": 3}
    max_severity = max(alerts["Severity"], key=lambda s: severity_rank[s])

    message = EmailMessage()
    message["Subject"] = (
        f"[{max_severity.upper()}] KPI anomaly alert - "
        f"{alerts.iloc[0]['Date']:%d %b %Y}"
    )
    message["From"] = os.environ["ALERT_FROM"]
    message["To"] = os.environ["ALERT_TO"]
    message.set_content(
        "Automated KPI monitoring detected unusual business movement.\n\n"
        + summary
        + "\n\nPlease review the underlying data and confirm whether the movement is expected."
    )

    with smtplib.SMTP(
        os.environ["SMTP_HOST"],
        int(os.environ["SMTP_PORT"])
    ) as smtp:
        smtp.starttls()
        smtp.login(
            os.environ["SMTP_USERNAME"],
            os.environ["SMTP_PASSWORD"]
        )
        smtp.send_message(message)

    print("Alert email sent successfully.")


def main() -> None:
    data = load_data(WORKBOOK)
    alerts = detect_latest_anomalies(data)
    summary = build_summary(alerts)

    print("\nBUSINESS KPI ANOMALY DETECTION & ALERTING AGENT\n")
    print(summary)

    append_alert_log(alerts)
    send_email(alerts, summary)


if __name__ == "__main__":
    main()
