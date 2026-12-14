from datetime import datetime
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ItemType(str, Enum):
    TASK = "task"
    HABIT = "habit"


class PriorityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ItemStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class TrackerItemCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=140, description="Task or habit title")
    item_type: ItemType = Field(default=ItemType.TASK, description="task or habit")
    priority: PriorityLevel = Field(default=PriorityLevel.MEDIUM)
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str) -> str:
        cleaned = " ".join(value.strip().split())
        if not cleaned:
            raise ValueError("Title cannot be blank.")
        return cleaned


class TrackerItemUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=140)
    priority: PriorityLevel | None = None
    status: ItemStatus | None = None
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("title")
    @classmethod
    def normalize_optional_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = " ".join(value.strip().split())
        if not cleaned:
            raise ValueError("Title cannot be blank.")
        return cleaned


class TrackerItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    item_type: ItemType
    priority: PriorityLevel
    status: ItemStatus
    streak: int
    notes: str | None
    created_at: datetime
    updated_at: datetime