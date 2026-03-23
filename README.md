# NHS Operational Reporting & BI Platform

**Proof-of-concept** for the Principal Reporting Analyst role at **Northampton General Hospital NHS Trust** (University Hospitals of Northamptonshire).

Demonstrates advanced SQL reporting, SSRS-style parameterised outputs, Power BI SPC dashboards, PAS data quality auditing, and Information Governance compliance tracking for a district general hospital environment.

## What This POC Demonstrates

| NHS Requirement | POC Implementation |
|---|---|
| Parameterised SQL stored procedures | `sample_data.py` stored_proc naming convention + Streamlit sidebar parameters |
| SSRS-style routine and bespoke reporting | Executive dashboard with RAG, ad hoc report-type views |
| Power BI DAX + SPC charts | SPC signal detection, variance tracking, line charts by report type |
| PAS data quality auditing | Data completeness %, validation %, source system breakdown, coded % |
| Information Governance (FOI, SAR, GDPR) | IG audit log with statutory due dates, GDPR compliance flag |
| Data storytelling for non-technical audiences | Plain-language metrics, RAG colour coding, breach reason analysis |
| NHS operational data (RTT, A&E, Cancer waits) | `generate_operational_metrics()` simulates six NHS standard report types |

## Features

- **Executive Dashboard** — RAG summary, department breakdown, ad hoc report-type performance
- **PAS Data Quality** — completeness/validation/coding rates, source system breakdown, LOS by department
- **SPC Performance** — SPC signal detection (non-common cause variation), breach reason log
- **IG Audit Log** — FOI/SAR/audit tracking, overdue flags, sensitivity distribution

## Running Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Running Tests

```bash
cd tests
pytest test_sample_data.py -v
```

## Tech Stack

- **Python** — core logic and synthetic data generation
- **Streamlit** — interactive BI dashboard
- **Pandas** — data manipulation and aggregation
- **pytest** — unit tests

---

*Created by Pallavi Dasaraju | Principal Reporting Analyst application | Northampton General Hospital NHS Trust*
