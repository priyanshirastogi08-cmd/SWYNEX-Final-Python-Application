import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, status

from app.database import (
    DatabaseError,
    create_item,
    delete_item,
    get_item,
    init_db,
    list_items,
    update_item,
)
from app.schemas import (
    ItemStatus,
    ItemType,
    PriorityLevel,
    TrackerItemCreate,
    TrackerItemResponse,
    TrackerItemUpdate,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


def get_db_path() -> Path:
    return Path(os.getenv("TRACKER_DB_PATH", "data/tracker.db"))


@asynccontextmanager
async def lifespan(_: FastAPI):
    db_path = get_db_path()
    init_db(db_path)
    logger.info("Initialized SQLite database at %s", db_path)
    yield


app = FastAPI(
    title="Task & Habit Tracker API",
    version="1.0.0",
    description="REST API with Pydantic validation, SQLite persistence, and status/priority filtering.",
    lifespan=lifespan,
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/items", response_model=TrackerItemResponse, status_code=status.HTTP_201_CREATED)
def create_tracker_item(payload: TrackerItemCreate) -> dict:
    try:
        return create_item(get_db_path(), payload.model_dump())
    except DatabaseError as exc:
        logger.error("Create failed: %s", exc)
        raise HTTPException(status_code=500, detail="Database error creating item") from exc


@app.get("/items", response_model=list[TrackerItemResponse])
def get_tracker_items(
    status_filter: ItemStatus | None = Query(default=None, alias="status"),
    priority: PriorityLevel | None = Query(default=None),
    item_type: ItemType | None = Query(default=None),
) -> list[dict]:
    try:
        return list_items(
            get_db_path(),
            status=status_filter.value if status_filter else None,
            priority=priority.value if priority else None,
            item_type=item_type.value if item_type else None,
        )
    except DatabaseError as exc:
        logger.error("List failed: %s", exc)
        raise HTTPException(status_code=500, detail="Database error listing items") from exc


@app.get("/items/{item_id}", response_model=TrackerItemResponse)
def get_tracker_item(item_id: int) -> dict:
    if item_id <= 0:
        raise HTTPException(status_code=422, detail="Item ID must be a positive integer")
    item = get_item(get_db_path(), item_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    return item


@app.patch("/items/{item_id}", response_model=TrackerItemResponse)
def patch_tracker_item(item_id: int, updates: TrackerItemUpdate) -> dict:
    if item_id <= 0:
        raise HTTPException(status_code=422, detail="Item ID must be a positive integer")
    try:
        updated = update_item(get_db_path(), item_id, updates.model_dump(exclude_unset=True))
    except DatabaseError as exc:
        logger.error("Update failed: %s", exc)
        raise HTTPException(status_code=500, detail="Database error updating item") from exc
    if not updated:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    return updated


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_tracker_item(item_id: int) -> None:
    if item_id <= 0:
        raise HTTPException(status_code=422, detail="Item ID must be a positive integer")
    try:
        deleted = delete_item(get_db_path(), item_id)
    except DatabaseError as exc:
        logger.error("Delete failed: %s", exc)
        raise HTTPException(status_code=500, detail="Database error deleting item") from exc
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")