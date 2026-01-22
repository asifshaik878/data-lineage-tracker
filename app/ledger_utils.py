import json
from typing import List, Dict, Any

LEDGER_FILE = "ledger/lineage_ledger.jsonl"


def read_ledger() -> List[Dict[str, Any]]:
    entries = []
    try:
        with open(LEDGER_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
    except FileNotFoundError:
        return []
    return entries


def read_ledger_for_dataset(dataset_id: str) -> List[Dict[str, Any]]:
    all_entries = read_ledger()
    return [
        e for e in all_entries
        if e.get("dataset_id") == dataset_id or e.get("source_dataset_id") == dataset_id
    ]
