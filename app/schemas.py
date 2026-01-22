from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


# Schema used when we LOG a new lineage event
class LineageEventCreate(BaseModel):
    dataset_id: str
    source_dataset_id: Optional[str] = None
    operation: str
    metadata_json: Dict[str, Any]


# Schema used when API RETURNS lineage event data
class LineageEventResponse(BaseModel):
    id: int
    dataset_id: str
    source_dataset_id: Optional[str]
    operation: str
    timestamp: datetime
    metadata_json: Dict[str, Any]

    class Config:
        from_attributes = True
