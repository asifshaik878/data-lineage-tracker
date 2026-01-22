import pandas as pd
import json
from datetime import datetime
import uuid
import requests

LEDGER_FILE = "ledger/lineage_ledger.jsonl"
API_URL = "http://127.0.0.1:8000/lineage/log"


# ✅ Save lineage event into JSON ledger file
def log_to_ledger(event: dict):
    with open(LEDGER_FILE, "a") as f:
        f.write(json.dumps(event) + "\n")


# ✅ Save lineage event into SQLite via FastAPI
def log_to_api(event: dict):
    response = requests.post(API_URL, json=event)
    if response.status_code != 200:
        print("❌ Failed to log to API:", response.text)
    else:
        print("✅ Logged to API:", response.json()["operation"])


# ---------------------------
# STEP 1: Load Raw Dataset
# ---------------------------
raw_dataset_id = str(uuid.uuid4())

raw_event = {
    "dataset_id": raw_dataset_id,
    "source_dataset_id": None,
    "operation": "load_raw_data",
    "metadata_json": {
        "source": "raw_sales.csv",
        "timestamp": str(datetime.utcnow())
    }
}

log_to_ledger(raw_event)
log_to_api(raw_event)

print("Raw dataset created:", raw_dataset_id)


# ---------------------------
# STEP 2: Transform Dataset
# ---------------------------
# Sample raw data using Pandas
df = pd.DataFrame({
    "product": ["A", "B", "C", "D"],
    "sales": [100, None, 300, None]
})

# Transformation: Fill null sales with 0
df["sales"] = df["sales"].fillna(0)

cleaned_dataset_id = str(uuid.uuid4())

clean_event = {
    "dataset_id": cleaned_dataset_id,
    "source_dataset_id": raw_dataset_id,
    "operation": "fill_null_sales",
    "metadata_json": {
        "rule": "sales.fillna(0)",
        "rows": len(df),
        "columns": list(df.columns),
        "timestamp": str(datetime.utcnow())
    }
}

log_to_ledger(clean_event)
log_to_api(clean_event)

print("Cleaned dataset created:", cleaned_dataset_id)

print("\n✅ ETL Completed Successfully!")
