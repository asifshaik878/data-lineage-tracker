from sqlalchemy.orm import Session
from . import models, schemas


# CREATE: Insert a lineage event into DB
def create_lineage_event(db: Session, event: schemas.LineageEventCreate):
    db_event = models.LineageEvent(
        dataset_id=event.dataset_id,
        source_dataset_id=event.source_dataset_id,
        operation=event.operation,
        metadata_json=event.metadata_json
    )

    db.add(db_event)      # add row
    db.commit()           # save changes
    db.refresh(db_event)  # reload with generated id + timestamp
    return db_event


# READ: Get all events where dataset_id matches
def get_events_for_dataset(db: Session, dataset_id: str):
    return db.query(models.LineageEvent).filter(
        models.LineageEvent.dataset_id == dataset_id
    ).all()


# READ FULL LINEAGE CHAIN (backtracking)
def get_full_lineage_chain(db: Session, dataset_id: str):
    lineage_chain = []
    current_dataset_id = dataset_id

    while True:
        event = db.query(models.LineageEvent).filter(
            models.LineageEvent.dataset_id == current_dataset_id
        ).first()

        if not event:
            break

        lineage_chain.append(event)

        # stop if no parent/source exists
        if not event.source_dataset_id:
            break

        current_dataset_id = event.source_dataset_id

    return lineage_chain
def get_forward_lineage(db: Session, dataset_id: str):
    return db.query(models.LineageEvent).filter(
        models.LineageEvent.source_dataset_id == dataset_id
    ).all()

def get_lineage_graph(db: Session, dataset_id: str):
    chain = get_full_lineage_chain(db, dataset_id)

    nodes = []
    edges = []

    seen_nodes = set()

    for event in chain:
        # Add output dataset node
        if event.dataset_id not in seen_nodes:
            nodes.append({"id": event.dataset_id})
            seen_nodes.add(event.dataset_id)

        # Add source dataset node
        if event.source_dataset_id and event.source_dataset_id not in seen_nodes:
            nodes.append({"id": event.source_dataset_id})
            seen_nodes.add(event.source_dataset_id)

        # Add edge (source -> dataset)
        if event.source_dataset_id:
            edges.append({
                "from": event.source_dataset_id,
                "to": event.dataset_id,
                "operation": event.operation,
                "timestamp": str(event.timestamp)
            })

    return {"nodes": nodes, "edges": edges}
