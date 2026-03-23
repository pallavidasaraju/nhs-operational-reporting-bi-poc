"""
NHS Operational Reporting & BI Platform — Proof of Concept
Simulates SSRS-style parameterised reporting, Power BI SPC dashboards,
PAS data quality auditing, and IG audit tracking for a district general hospital.
"""
import streamlit as st
import pandas as pd
import random
from sample_data import (
    generate_pas_records,
    generate_operational_metrics,
    generate_ig_audit_log,
    generate_reporting_summary
)

st.set_page_config(
    page_title="NHS Operational Reporting & BI Platform",
    page_icon="🏥",
    layout="wide"
)

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🏥 NHS Operational Reporting & BI Platform")
st.caption("Principal Reporting Analyst POC — Northampton General Hospital NHS Trust")
st.markdown("---")

# ── Data generation (parameterised — simulates stored procedure parameters) ───
with st.sidebar:
    st.header("⚙️ Report Parameters")
    st.caption("Simulates parameterised SQL stored procedure inputs (SSRS-style)")
    n_pas = st.slider("PAS records", 50, 300, 120, step=10)
    n_metrics = st.slider("Operational metrics", 40, 200, 80, step=10)
    n_ig = st.slider("IG audit entries", 20, 100, 60, step=10)
    selected_dept = st.selectbox("Filter by department", ["All Departments",
        "Emergency Department", "Orthopaedics", "Cardiology", "General Surgery",
        "Oncology", "Paediatrics", "Obstetrics", "Neurology", "Radiology", "Respiratory"])
    selected_rag = st.multiselect("RAG filter", ["Green", "Amber", "Red"],
                                   default=["Green", "Amber", "Red"])
    st.markdown("---")
    st.info("All data is synthetic. Simulates University Hospitals of Northamptonshire NHS Trust environment.")

pas_records = generate_pas_records(n_pas)
metrics = generate_operational_metrics(n_metrics)
ig_log = generate_ig_audit_log(n_ig)
summary = generate_reporting_summary(metrics)

pas_df = pd.DataFrame(pas_records)
metrics_df = pd.DataFrame(metrics)
ig_df = pd.DataFrame(ig_log)

# Apply filters
if selected_dept != "All Departments":
    pas_df = pas_df[pas_df["department"] == selected_dept]
    metrics_df = metrics_df[metrics_df["department"] == selected_dept]
    ig_df = ig_df[ig_df["department"] == selected_dept]
if selected_rag:
    metrics_df = metrics_df[metrics_df["rag_status"].isin(selected_rag)]

# ── Tab layout ────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Executive Dashboard",
    "🗄️ PAS Data Quality",
    "📈 SPC Performance",
    "🔒 IG Audit Log"
])

# ── TAB 1: Executive Dashboard ────────────────────────────────────────────────
with tab1:
    st.subheader("Executive Operational Dashboard")
    st.caption("Routine reporting output — equivalent to SSRS parameterised report delivery")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Metrics Monitored", summary["total_metrics"])
    with col2:
        st.metric("Green %", f"{summary['green_pct']}%",
                  delta=f"{summary['green_pct'] - 85:.1f}% vs target",
                  delta_color="normal")
    with col3:
        st.metric("Red Count", summary["red_count"],
                  delta=f"-{summary['red_count']} breaches", delta_color="inverse")
    with col4:
        st.metric("SPC Signals Detected", summary["spc_signal_count"])

    st.markdown("---")

    # RAG breakdown by department
    st.subheader("RAG Status by Department")
    dept_data = []
    for dept, counts in summary["by_department"].items():
        dept_data.append({
            "Department": dept,
            "Green": counts["green"],
            "Amber": counts["amber"],
            "Red": counts["red"]
        })
    dept_df = pd.DataFrame(dept_data)
    if not dept_df.empty:
        st.dataframe(dept_df.set_index("Department"), use_container_width=True)

    st.markdown("---")
    st.subheader("Report Type Performance (ad hoc bespoke view)")
    by_report = metrics_df.groupby("report_type").agg(
        avg_actual=("actual_pct", "mean"),
        avg_target=("target_pct", "mean"),
        avg_variance=("variance", "mean")
    ).round(1).reset_index()
    if not by_report.empty:
        st.dataframe(by_report, use_container_width=True)

# ── TAB 2: PAS Data Quality ───────────────────────────────────────────────────
with tab2:
    st.subheader("PAS Data Quality Audit")
    st.caption("Simulates data quality investigation and information integrity auditing across NHS PAS systems")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("PAS Records", len(pas_df))
    with col2:
        complete_pct = round(pas_df["data_complete"].mean() * 100, 1) if len(pas_df) else 0
        st.metric("Data Completeness", f"{complete_pct}%")
    with col3:
        validated_pct = round(pas_df["validated"].mean() * 100, 1) if len(pas_df) else 0
        st.metric("Validated Records", f"{validated_pct}%")
    with col4:
        coded_pct = round(pas_df["coded"].mean() * 100, 1) if len(pas_df) else 0
        st.metric("Coded Records", f"{coded_pct}%")

    st.markdown("---")

    st.subheader("Source System Breakdown")
    if not pas_df.empty:
        source_breakdown = pas_df.groupby("source_system").agg(
            total=("record_id", "count"),
            complete=("data_complete", "sum"),
            validated=("validated", "sum")
        ).reset_index()
        source_breakdown["completeness_pct"] = (
            source_breakdown["complete"] / source_breakdown["total"] * 100
        ).round(1)
        st.dataframe(source_breakdown, use_container_width=True)

    st.markdown("---")
    st.subheader("Department Length of Stay")
    if not pas_df.empty:
        los_df = pas_df.groupby("department")["los_days"].mean().round(1).reset_index()
        los_df.columns = ["Department", "Avg LOS (days)"]
        st.bar_chart(los_df.set_index("Department"))

    with st.expander("View raw PAS records"):
        st.dataframe(pas_df.head(50), use_container_width=True)

# ── TAB 3: SPC Performance Charts ─────────────────────────────────────────────
with tab3:
    st.subheader("Statistical Process Control (SPC) Performance Analysis")
    st.caption("Simulates Power BI DAX + SPC chart output — signal detection beyond common cause variation")

    if not metrics_df.empty:
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Metrics", len(metrics_df))
            spc_signals = metrics_df[metrics_df["spc_signal"] != "Common Cause"]
            st.metric("SPC Signals (non-common cause)", len(spc_signals))
        with col2:
            avg_var = round(metrics_df["variance"].mean(), 1)
            st.metric("Average Variance from Target", f"{avg_var}%",
                      delta_color="inverse" if avg_var < 0 else "normal")

        st.markdown("---")
        st.subheader("Performance vs Target by Report Type")
        chart_df = metrics_df.groupby("report_type").agg(
            actual=("actual_pct", "mean"),
            target=("target_pct", "mean")
        ).round(1)
        if not chart_df.empty:
            st.line_chart(chart_df)

        st.markdown("---")
        st.subheader("SPC Signal Log — Actions Required")
        signals_df = metrics_df[metrics_df["spc_signal"] != "Common Cause"][[
            "metric_id", "department", "report_type", "actual_pct",
            "target_pct", "variance", "spc_signal", "rag_status"
        ]]
        if not signals_df.empty:
            st.dataframe(signals_df, use_container_width=True)
        else:
            st.success("No SPC signals detected — all metrics within common cause variation.")

        st.markdown("---")
        st.subheader("Red Breach Reasons")
        red_df = metrics_df[metrics_df["rag_status"] == "Red"]
        if not red_df.empty:
            breach_summary = red_df["breach_reason"].value_counts().reset_index()
            breach_summary.columns = ["Breach Reason", "Count"]
            st.dataframe(breach_summary, use_container_width=True)

# ── TAB 4: IG Audit Log ───────────────────────────────────────────────────────
with tab4:
    st.subheader("Information Governance Audit Log")
    st.caption("Simulates FOI, SAR, and IG compliance tracking — all records GDPR compliant")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total IG Requests", len(ig_df))
    with col2:
        foi_count = len(ig_df[ig_df["ig_category"] == "FOI Request"])
        st.metric("FOI Requests", foi_count)
    with col3:
        overdue = len(ig_df[ig_df["status"] == "Overdue"])
        st.metric("Overdue", overdue, delta_color="inverse")
    with col4:
        gdpr_pct = round(ig_df["gdpr_compliant"].mean() * 100, 1) if len(ig_df) else 100
        st.metric("GDPR Compliant", f"{gdpr_pct}%")

    st.markdown("---")

    if not ig_df.empty:
        st.subheader("IG Requests by Category and Status")
        ig_pivot = ig_df.groupby(["ig_category", "status"]).size().reset_index(name="count")
        st.dataframe(ig_pivot, use_container_width=True)

        st.markdown("---")
        st.subheader("Data Sensitivity Distribution")
        sensitivity = ig_df["data_sensitivity"].value_counts().reset_index()
        sensitivity.columns = ["Sensitivity", "Count"]
        st.dataframe(sensitivity, use_container_width=True)

    with st.expander("View full IG audit log"):
        display_cols = ["request_id", "ig_category", "requestor_type",
                       "request_date", "statutory_due_date", "status",
                       "data_sensitivity", "department", "gdpr_compliant"]
        st.dataframe(ig_df[display_cols], use_container_width=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption(
    "NHS Operational Reporting & BI POC — Pallavi Dasaraju | "
    "Principal Reporting Analyst Application | "
    "Northampton General Hospital NHS Trust | "
    "github.com/pallavidasaraju/nhs-operational-reporting-bi-poc"
)
