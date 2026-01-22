from sqlalchemy import Column, Integer, String, DateTime, JSON
from datetime import datetime
from .db import Base

class LineageEvent(Base):
    __tablename__ = "lineage_events"

    id = Column(Integer, primary_key=True, index=True)

    # Output dataset ID (new dataset created after transformation)
    dataset_id = Column(String, index=True)

    # Input dataset ID (dataset used as source)
    source_dataset_id = Column(String, index=True, nullable=True)

    # Transformation name (example: "clean_nulls", "filter_rows")
    operation = Column(String)

    # When the operation happened
    timestamp = Column(DateTime, default=datetime.utcnow)

    # JSON-based ledger metadata (stores extra info)
    metadata_json = Column(JSON)
