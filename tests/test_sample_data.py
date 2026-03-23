"""Tests for NHS Operational Reporting & BI Platform."""
import pytest
from sample_data import (
    generate_pas_records,
    generate_operational_metrics,
    generate_ig_audit_log,
    generate_reporting_summary
)


def test_pas_count():
    records = generate_pas_records(90)
    assert len(records) == 90


def test_pas_fields():
    records = generate_pas_records(10)
    required = ["record_id", "department", "source_system", "admit_date",
                "discharge_date", "los_days", "coded", "ig_category",
                "data_complete", "validated", "month"]
    for r in records:
        for field in required:
            assert field in r, f"Missing: {field}"


def test_pas_los_non_negative():
    records = generate_pas_records(50)
    for r in records:
        assert r["los_days"] >= 0


def test_pas_booleans():
    records = generate_pas_records(50)
    for r in records:
        assert isinstance(r["coded"], bool)
        assert isinstance(r["data_complete"], bool)
        assert isinstance(r["validated"], bool)


def test_metrics_count():
    metrics = generate_operational_metrics(70)
    assert len(metrics) == 70


def test_metrics_fields():
    metrics = generate_operational_metrics(10)
    required = ["metric_id", "department", "report_type", "report_date",
                "target_pct", "actual_pct", "variance", "rag_status",
                "spc_signal", "stored_proc"]
    for m in metrics:
        for field in required:
            assert field in m, f"Missing: {field}"


def test_metrics_variance_calculated():
    metrics = generate_operational_metrics(50)
    for m in metrics:
        assert abs(m["variance"] - (m["actual_pct"] - m["target_pct"])) < 0.01


def test_rag_status_valid():
    valid = {"Green", "Amber", "Red"}
    metrics = generate_operational_metrics(50)
    for m in metrics:
        assert m["rag_status"] in valid


def test_actual_pct_in_range():
    metrics = generate_operational_metrics(50)
    for m in metrics:
        assert 0.0 <= m["actual_pct"] <= 100.0


def test_ig_count():
    entries = generate_ig_audit_log(55)
    assert len(entries) == 55


def test_ig_fields():
    entries = generate_ig_audit_log(10)
    required = ["request_id", "ig_category", "requestor_type", "request_date",
                "statutory_due_date", "status", "data_sensitivity", "gdpr_compliant",
                "department", "analyst_assigned"]
    for e in entries:
        for field in required:
            assert field in e, f"Missing: {field}"


def test_ig_gdpr_always_true():
    entries = generate_ig_audit_log(50)
    for e in entries:
        assert e["gdpr_compliant"] is True


def test_reporting_summary_fields():
    metrics = generate_operational_metrics(100)
    summary = generate_reporting_summary(metrics)
    for field in ["total_metrics", "green_pct", "amber_count", "red_count",
                  "spc_signal_count", "average_variance", "by_department"]:
        assert field in summary


def test_reporting_summary_totals():
    metrics = generate_operational_metrics(100)
    summary = generate_reporting_summary(metrics)
    assert summary["total_metrics"] == 100
    assert 0 <= summary["green_pct"] <= 100


def test_reporting_summary_dept_keys():
    metrics = generate_operational_metrics(100)
    summary = generate_reporting_summary(metrics)
    assert len(summary["by_department"]) > 0
    for dept, counts in summary["by_department"].items():
        assert "green" in counts
        assert "amber" in counts
        assert "red" in counts
