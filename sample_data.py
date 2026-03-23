"""
Synthetic data generator for NHS Operational Reporting & BI Platform.
Simulates district general hospital PAS data, operational metrics, Information Governance audit,
and SPC-style performance data for a Principal Reporting Analyst context.
"""
import random
from datetime import date, timedelta


DEPARTMENTS = [
    "Emergency Department", "Orthopaedics", "Cardiology", "General Surgery",
    "Oncology", "Paediatrics", "Obstetrics", "Neurology", "Radiology", "Respiratory"
]

REPORT_TYPES = ["Outpatient Waiting Times", "RTT Performance", "Bed Occupancy",
                "A&E 4-Hour Standard", "Discharge Summary", "Cancer 62-Day"]

PAS_SOURCES = ["EPR", "Lorenzo", "SystmOne", "Meditech", "Manual Entry", "Lab System"]

IG_CATEGORIES = ["Routine", "FOI Request", "SAR", "Audit", "Regulatory", "Incident"]

SPC_SIGNALS = ["Common Cause", "Rule 1: Point beyond 3-sigma", "Rule 2: 8 consecutive same side",
               "Rule 3: 6 consecutive trend", "Common Cause"]

BREACH_REASONS = [
    "Clinical complexity", "Capacity shortage", "Patient choice",
    "System delay", "Pathway redesign", "Data quality gap"
]


def _random_date(start_year: int = 2024, end_year: int = 2025) -> str:
    start = date(start_year, 1, 1)
    end = date(end_year, 12, 31)
    delta = (end - start).days
    return (start + timedelta(days=random.randint(0, delta))).isoformat()


def generate_pas_records(n: int = 100) -> list[dict]:
    """Simulate PAS (Patient Administration System) extract records."""
    records = []
    for i in range(n):
        admit_date = _random_date()
        discharge_offset = random.randint(0, 30)
        discharge_date = (date.fromisoformat(admit_date) + timedelta(days=discharge_offset)).isoformat()
        records.append({
            "record_id": f"PAS-{i+1:05d}",
            "department": random.choice(DEPARTMENTS),
            "source_system": random.choice(PAS_SOURCES),
            "admit_date": admit_date,
            "discharge_date": discharge_date,
            "los_days": discharge_offset,
            "coded": random.random() > 0.15,
            "ig_category": random.choice(IG_CATEGORIES),
            "data_complete": random.random() > 0.12,
            "validated": random.random() > 0.18,
            "month": date.fromisoformat(admit_date).strftime("%Y-%m")
        })
    return records


def generate_operational_metrics(n: int = 80) -> list[dict]:
    """Simulate NHS operational performance metrics for SSRS/Power BI style reporting."""
    metrics = []
    for i in range(n):
        target = round(random.uniform(75.0, 98.0), 1)
        actual = round(target + random.uniform(-20.0, 8.0), 1)
        actual = max(0.0, min(100.0, actual))
        variance = round(actual - target, 1)
        spc_signal = random.choice(SPC_SIGNALS)
        if variance >= 0:
            rag = "Green"
        elif variance >= -5:
            rag = "Amber"
        else:
            rag = "Red"
        report_type = random.choice(REPORT_TYPES)
        metrics.append({
            "metric_id": f"M-{i+1:04d}",
            "department": random.choice(DEPARTMENTS),
            "report_type": report_type,
            "report_date": _random_date(),
            "target_pct": target,
            "actual_pct": actual,
            "variance": variance,
            "rag_status": rag,
            "spc_signal": spc_signal,
            "breach_reason": random.choice(BREACH_REASONS) if variance < -5 else None,
            "stored_proc": f"sp_Get{report_type.replace(' ', '').replace('-', '')}Report"
        })
    return metrics


def generate_ig_audit_log(n: int = 60) -> list[dict]:
    """Simulate Information Governance audit log entries."""
    requestors = ["Clinical Audit", "FOI Team", "Board", "Regulator", "Legal", "Research"]
    statuses = ["Fulfilled", "Pending", "Overdue", "Escalated", "Refused"]
    entries = []
    for i in range(n):
        request_date = _random_date()
        due_offset = random.choice([20, 20, 20, 40])  # FOI 20-day statutory limit
        due_date = (date.fromisoformat(request_date) + timedelta(days=due_offset)).isoformat()
        status = random.choice(statuses)
        entries.append({
            "request_id": f"IG-{i+1:04d}",
            "ig_category": random.choice(IG_CATEGORIES),
            "requestor_type": random.choice(requestors),
            "request_date": request_date,
            "statutory_due_date": due_date,
            "status": status,
            "data_sensitivity": random.choice(["Standard", "Sensitive", "Highly Sensitive"]),
            "gdpr_compliant": True,
            "department": random.choice(DEPARTMENTS),
            "analyst_assigned": f"Analyst-{random.randint(1, 5)}"
        })
    return entries


def generate_reporting_summary(metrics: list[dict]) -> dict:
    """Generate an executive reporting summary from operational metrics."""
    total = len(metrics)
    green = sum(1 for m in metrics if m["rag_status"] == "Green")
    amber = sum(1 for m in metrics if m["rag_status"] == "Amber")
    red = sum(1 for m in metrics if m["rag_status"] == "Red")
    spc_signals = sum(1 for m in metrics if m["spc_signal"] != "Common Cause")
    by_dept = {}
    for m in metrics:
        dept = m["department"]
        if dept not in by_dept:
            by_dept[dept] = {"green": 0, "amber": 0, "red": 0}
        by_dept[dept][m["rag_status"].lower()] += 1
    return {
        "total_metrics": total,
        "green_pct": round(green / total * 100, 1) if total else 0,
        "amber_count": amber,
        "red_count": red,
        "spc_signal_count": spc_signals,
        "average_variance": round(sum(m["variance"] for m in metrics) / total, 2) if total else 0,
        "by_department": by_dept
    }
