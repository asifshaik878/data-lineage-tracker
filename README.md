# Data Provenance and Lineage Tracking

## Overview
This project implements a **Data Provenance and Lineage Tracking** system using **Python, FastAPI, SQLite, and Pandas**.

It logs every data transformation step (source dataset, operation performed, timestamp, and metadata) into:
- **SQLite database** (`lineage.db`)
- **JSON-based ledger file** (`ledger/lineage_ledger.jsonl`)

This allows users to query the lineage history of any dataset using REST APIs.

---

## Technologies Used
- Python 3
- FastAPI
- SQLite
- SQLAlchemy
- Pandas
- Requests

---

## Project Folder Structure
```json

data-lineage-tracker/
│
├── app/
│ ├── main.py # FastAPI API service
│ ├── db.py # SQLite database connection
│ ├── models.py # Database schema (LineageEvent table)
│ ├── schemas.py # Pydantic request/response schemas
│ ├── crud.py # Database operations (log + query lineage)
│
├── etl/
│ ├── sample_etl.py # Example ETL script that records lineage
│
├── ledger/
│ ├── lineage_ledger.jsonl # JSON ledger log file (append-only)
│
├── lineage.db # SQLite database file (auto-created)
├── requirements.txt
└── README.md
```

---

## How to Run the Project

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```
### Step 2: Start FastAPI Server
```bash
uvicorn app.main:app --reload
```
Open Swagger API documentation:
- http://127.0.0.1:8000/docs

### Step 3: Run the Example ETL Script
In a new terminal:
```bash
python etl/sample_etl.py
```
This script will:
- Generate a raw dataset ID
- Perform a transformation using Pandas
- Generate a cleaned dataset ID
- Log both steps into SQLite + JSON ledger

---

## Database Schema
### Table: `lineage_events`

| Column Name       | Type     | Description                         |
|-------------------|----------|-------------------------------------|
| id                | Integer  | Primary key                         |
| dataset_id        | String   | Output dataset ID (created dataset) |
| source_dataset_id | String   | Input dataset ID (source dataset)   |
| operation         | String   | Transformation name                 |
| timestamp         | DateTime | Event timestamp                     |
| metadata_json     | JSON     | Extra metadata about transformation |

---

## REST API Documentation
### 1) POST `/lineage/log`
Logs a new lineage transformation event.
#### Request Body Example
```json
{
 "dataset_id": "D2",
 "source_dataset_id": "D1",
 "operation": "fill_null_sales",
 "metadata_json": {
 "rule": "sales.fillna(0)",
 "rows": 4
 }
}
```
#### Response Example
```json
{
 "id": 1,
 "dataset_id": "D2",
 "source_dataset_id": "D1",
 "operation": "fill_null_sales",
 "timestamp": "2026-01-22T11:05:56.772040",
 "metadata_json": {
 "rule": "sales.fillna(0)",
 "rows": 4
 }
}
```
---

### 2) GET `/lineage/{dataset_id}`
Returns the full lineage chain for a dataset (backtracking to the original dataset).
#### Example Request
```bash
GET /lineage/4619ccc9-16d4-4bfb-b66b-ee074da77096
```
#### Example Response
```json
[
 {
 "dataset_id": "4619ccc9-16d4-4bfb-b66b-ee074da77096",
 "source_dataset_id": "93341ce7-62ee-44fb-98b1-2ed19bfe08fd",
 "operation": "fill_null_sales",
 "timestamp": "2026-01-22T11:05:56.772040",
 "metadata_json": {
 "rule": "sales.fillna(0)",
 "rows": 4
 }
 },
 {
 "dataset_id": "93341ce7-62ee-44fb-98b1-2ed19bfe08fd",
 "source_dataset_id": null,
 "operation": "load_raw_data",
 "timestamp": "2026-01-22T11:05:56.597867",
 "metadata_json": {
 "source": "raw_sales.csv"
 }
 }
]
```

### 3) GET `/lineage/forward/{dataset_id}`
Returns all datasets created from the given dataset (forward lineage).

#### Example Request
```bash
GET /lineage/forward/9ad5e557-1e5d-4ef0-b16f-dba25bcb66c3
```

Example Response
```json
[
  {
    "id": 6,
    "dataset_id": "cde4e9a2-6928-4510-8415-7e41d4852467",
    "source_dataset_id": "9f11688b-8f74-4516-a182-734b88b158b8",
    "operation": "fill_null_sales",
    "timestamp": "2026-01-22T14:26:29.888704",
    "metadata_json": {
      "rule": "sales.fillna(0)",
      "rows": 4,
      "columns": ["product", "sales"]
    }
  }
]
```

### 4) GET /lineage/graph/{dataset_id}

Returns lineage in graph format (nodes + edges) for visualization.

Example Request
```bash
GET /lineage/graph/26c6bf26-25e5-4734-a9d2-2b57e3ca4dd2
```

Example Response
```json
{
  "nodes": [
    { "id": "9ad5e557-1e5d-4ef0-b16f-dba25bcb66c3" },
    { "id": "26c6bf26-25e5-4734-a9d2-2b57e3ca4dd2" }
  ],
  "edges": [
    {
      "from": "9ad5e557-1e5d-4ef0-b16f-dba25bcb66c3",
      "to": "26c6bf26-25e5-4734-a9d2-2b57e3ca4dd2",
      "operation": "fill_null_sales",
      "timestamp": "2026-01-22T13:57:46.876584"
    }
  ]
}
```

### 5) GET `/ledger`
Returns all entries from the JSON ledger file (`ledger/lineage_ledger.jsonl`).

#### Example Request
```bash
GET /ledger
```
Example Response
```json

[
  {
    "dataset_id": "93341ce7-62ee-44fb-98b1-2ed19bfe08fd",
    "source_dataset_id": null,
    "operation": "load_raw_data",
    "metadata_json": {
      "source": "raw_sales.csv",
      "timestamp": "2026-01-22 11:05:56.570376"
    }
  }
]
```

### 6) GET `/ledger/{dataset_id}`
Returns ledger entries related to a specific dataset ID.

Example Request
```bash
GET /ledger/26c6bf26-25e5-4734-a9d2-2b57e3ca4dd2
```
Example Response
```json

[
  {
    "dataset_id": "26c6bf26-25e5-4734-a9d2-2b57e3ca4dd2",
    "source_dataset_id": "9ad5e557-1e5d-4ef0-b16f-dba25bcb66c3",
    "operation": "fill_null_sales",
    "metadata_json": {
      "rule": "sales.fillna(0)",
      "rows": 4
    }
  }
]
```
---

## JSON Ledger File Format
Ledger file path:
- `ledger/lineage_ledger.jsonl`
Each line is a JSON object representing one transformation step.
Example entry:
```json
{
 "dataset_id": "D2",
 "source_dataset_id": "D1",
 "operation": "fill_null_sales",
 "metadata_json": {
 "rule": "sales.fillna(0)"
 }
}
```
---

## Deliverables Included
- FastAPI service code (`app/`)
- SQLite database schema (`models.py`)
- Example ETL script that records lineage (`etl/sample_etl.py`)
- JSON ledger file (`ledger/lineage_ledger.jsonl`)
- API Documentation (`README.md` + Swagger `/docs`)
