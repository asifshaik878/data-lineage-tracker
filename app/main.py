from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from .db import SessionLocal, engine, Base
from . import schemas, crud
from .ledger_utils import read_ledger, read_ledger_for_dataset


# Create tables in SQLite (only if not exists)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Data Provenance and Lineage Tracking")


# Dependency: create DB session for each request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ✅ API 1: Log a lineage event
@app.post("/lineage/log", response_model=schemas.LineageEventResponse)
def log_lineage(event: schemas.LineageEventCreate, db: Session = Depends(get_db)):
    return crud.create_lineage_event(db, event)


# ✅ API 2: Get full lineage chain for a dataset
@app.get("/lineage/{dataset_id}")
def get_lineage(dataset_id: str, db: Session = Depends(get_db)):
    return crud.get_full_lineage_chain(db, dataset_id)
@app.get("/ledger")
def get_ledger():
    return read_ledger()


@app.get("/ledger/{dataset_id}")
def get_ledger_by_dataset(dataset_id: str):
    return read_ledger_for_dataset(dataset_id)

@app.get("/lineage/forward/{dataset_id}")
def get_forward_lineage(dataset_id: str, db: Session = Depends(get_db)):
    return crud.get_forward_lineage(db, dataset_id)

@app.get("/lineage/graph/{dataset_id}")
def lineage_graph(dataset_id: str, db: Session = Depends(get_db)):
    return crud.get_lineage_graph(db, dataset_id)

