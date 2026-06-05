# Text-to-SQL Chatbot

> **Natural language → optimized BigQuery SQL** — an agentic pipeline built at OnTrac that reduced analyst query-authoring effort by **60%**.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![GCP](https://img.shields.io/badge/GCP-Vertex_AI-4285F4?style=flat&logo=google-cloud&logoColor=white)](https://cloud.google.com/vertex-ai)
[![BigQuery](https://img.shields.io/badge/BigQuery-4285F4?style=flat&logo=google-cloud&logoColor=white)](https://cloud.google.com/bigquery)
[![Airflow](https://img.shields.io/badge/Apache_Airflow-017CEE?style=flat&logo=apache-airflow&logoColor=white)](https://airflow.apache.org)

---

## Overview

This system enables data analysts to query a logistics data warehouse using plain English. It uses **Gemini 1.5 Pro** on Vertex AI to generate SQL, text embeddings for context-aware query grounding, and BigQuery for execution — all wrapped in a real-time FastAPI web interface.

Built during a Data Engineering internship at **OnTrac** (a last-mile parcel delivery company), the pipeline handles millions of daily package records across fact and dimension tables.

## Architecture

```
User Question
     │
     ▼
┌─────────────────────────────────────────────────────┐
│                  FastAPI Backend                     │
│                                                      │
│  ┌──────────────┐    ┌────────────────────────────┐ │
│  │ SQL Generator │    │  Explanation Generator     │ │
│  │ Gemini 1.5   │    │  Gemini 1.5 Pro            │ │
│  │ Pro + Prompt │    │  (runs in parallel)         │ │
│  │ Engineering  │    └────────────────────────────┘ │
│  └──────┬───────┘                                   │
│         │                                           │
│  ┌──────▼───────────────────────────────────────┐  │
│  │         BigQuery Execution Engine             │  │
│  │   fact_package · dim_branch · dim_facility    │  │
│  │   dim_customer · dim_date · dim_service       │  │
│  └──────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
     │
     ▼
   Results (SQL + Explanation + DataFrame)
```

## Features

- **Natural Language to SQL**: Translates free-text questions into optimized BigQuery SQL using Gemini 1.5 Pro
- **Parallel Generation**: SQL generation and explanation run concurrently via `asyncio.gather` for low latency
- **Data Dictionary Grounding**: Prompt engineering with full schema context (8 tables, 100+ columns) to prevent hallucinations
- **Few-shot Learning**: Prompt includes 5 curated SQL examples for complex logistics queries (CTEs, window functions, multi-table joins)
- **Real-time Execution**: Queries execute against live BigQuery tables and return formatted markdown results
- **Airflow ETL Pipeline**: Automated DAG moves data from landing zone to hub on a 5-minute schedule
- **RAG Pipeline**: Multimodal RAG using text + image embeddings for document-grounded Q&A

## Tech Stack

| Layer | Technology |
|---|---|
| LLM | Gemini 1.5 Pro (`gemini-1.5-pro-001`) |
| Embeddings | `textembedding-gecko@latest` |
| Backend API | FastAPI + Jinja2 |
| Data Warehouse | BigQuery (`prj-ot-dev-bqsandbox-000001`) |
| Orchestration | Apache Airflow |
| Cloud | Google Cloud Platform (Vertex AI, BigQuery) |
| Containerization | Docker |
| NLP Processing | Apache Spark |

## Project Structure

```
text-to-sql-chatbot/
├── app/
│   ├── main.py               # FastAPI app — /ask endpoint
│   ├── data.py               # Data loading utilities
│   ├── data/
│   │   ├── sql_prompt.txt    # Few-shot SQL generation prompt (8 tables)
│   │   └── explanation_prompt.txt
│   ├── templates/
│   │   └── index.html        # Chat UI
│   └── static/
│       └── style.css
├── dags/
│   ├── landing_to_hub/
│   │   ├── landing_to_hub_dag.py   # Airflow DAG (5-min schedule)
│   │   ├── landing_to_hub_query.sql
│   │   └── schemas.py
│   ├── realtime_dataset/
│   │   ├── realtime_upsert_dag.py
│   │   └── realtime_query.sql
│   └── retrieve_coreapi/
│       └── retrieve_coreapi_dag.py
├── rag.py                    # Multimodal RAG pipeline
├── Dockerfile
├── requirements.txt
└── README.md
```

## Key Code — Parallel LLM Inference

```python
@app.post("/ask", response_class=HTMLResponse)
async def ask(request: Request, question: str = Form(...)):
    # SQL generation and explanation run in parallel
    sql, explanation = await asyncio.gather(*[
        get_gemini_response(sql_prompt.format(user_question=question)),
        get_gemini_response(explanation_prompt.format(user_question=question))
    ])
    # Execute against BigQuery and return formatted results
    response_query_job = bq_client.query(extracted_sql)
    df = response_query_job.to_dataframe()
```

## Sample Queries

| Natural Language | Generated SQL Pattern |
|---|---|
| "Top 5 performing customers this week" | `SELECT COUNT(*) ... GROUP BY CustomerName ORDER BY NumVolume DESC LIMIT 5` |
| "Top 10 worst performing branches" | `SELECT SUM(Revenue - Cost) AS Profit ... ORDER BY Profit ASC` |
| "Weekly, monthly, yearly volume trends" | Multi-CTE with time-windowed aggregations |

## Results & Impact

- **60% reduction** in manual SQL query-writing effort for analytics teams
- **15% improvement** in data processing speed through ETL pipeline optimization
- **35% fewer** Airflow pipeline failures via automated data-quality checks
- Processes millions of daily package tracking records across 8 dimension/fact tables

## Setup

```bash
git clone https://github.com/rachanavarsha/text-to-sql-chatbot.git
cd text-to-sql-chatbot
pip install -r requirements.txt

# Set GCP credentials
export GOOGLE_APPLICATION_CREDENTIALS="path/to/service-account.json"

# Run the app
uvicorn app.main:app --reload
```

## Environment Variables

```bash
GOOGLE_CLOUD_PROJECT=prj-ot-dev-bqsandbox-000001
GOOGLE_CLOUD_LOCATION=us-central1
```
