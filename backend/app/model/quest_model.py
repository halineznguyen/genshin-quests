# Model is for validating data passed shape
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator, model_validator
from typing_extensions import Annotated
from app.schema.quest_schema import order_chain_quests
from app.enums import QuestTypesEnum
from datetime import datetime, timezone
from typing import Any, List, Optional
import uuid

from app.core.config import QUEST_CREATE_EXAMPLE

MAX_NAVIGATIONS = 50
MAX_CHAIN_QUESTS = 50
MAX_PREREQUISITES = 20
MAX_PRIMOGEMS = 1_000_000

QuestName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
NavigationText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]

class NavigationCreate(BaseModel):
    description: NavigationText

class NavigationResponse(BaseModel):
    id: uuid.UUID
    description: str
    status: bool
    model_config = ConfigDict(from_attributes=True)

class QuestBase(BaseModel):
    quest_name: str
    quest_type: QuestTypesEnum
    completion_primogems: int
    remaining_days: Optional[datetime] = None

class QuestInput(QuestBase):
    """Validated shape for data sent by clients (create / edit)."""
    quest_name: QuestName
    completion_primogems: int = Field(ge=0, le=MAX_PRIMOGEMS)

    @field_validator("remaining_days")
    @classmethod
    def _to_naive_utc(cls, value: Optional[datetime]):
        # The column is timezone-less: normalise aware datetimes to UTC.
        if value is not None and value.tzinfo is not None:
            return value.astimezone(timezone.utc).replace(tzinfo=None)
        return value

class ChainQuestCreate(QuestInput):
    """A chain quest: one level deep, no nested chains, no own prerequisites
    (chains are locked automatically by their order)."""
    navigations: List[NavigationCreate] = Field(default=[], max_length=MAX_NAVIGATIONS)
    chain_quests: List[Any] = Field(default=[], max_length=0)
    prerequisite_ids: List[uuid.UUID] = Field(default=[], max_length=0)

class QuestCreate(QuestInput):
    navigations: List[NavigationCreate] = Field(default=[], max_length=MAX_NAVIGATIONS)
    chain_quests: List[ChainQuestCreate] = Field(default=[], max_length=MAX_CHAIN_QUESTS)
    prerequisite_ids: List[uuid.UUID] = Field(default=[], max_length=MAX_PREREQUISITES)
    model_config = ConfigDict(json_schema_extra={'example':QUEST_CREATE_EXAMPLE})

    @model_validator(mode="after")
    def _check_consistency(self):
        if self.chain_quests and self.navigations:
            raise ValueError("A quest with chain quests cannot have its own navigations; put them in the chains.")
        if len(set(self.prerequisite_ids)) != len(self.prerequisite_ids):
            raise ValueError("prerequisite_ids contains duplicates.")
        return self

class QuestEdit(QuestInput):
    id: Optional[uuid.UUID] = None
    grand_quest_id: Optional[uuid.UUID] = None
    prerequisite_ids: Optional[List[uuid.UUID]] = None
    completed: Optional[bool] = None
    model_config = ConfigDict(from_attributes=True)

class QuestResponse(QuestBase):
    id: uuid.UUID
    completed: bool
    grand_quest_id: Optional[uuid.UUID] = None
    navigations: List[NavigationResponse] = []
    chain_quests: List["QuestResponse"] = []
    model_config = ConfigDict(from_attributes=True)
    is_locked: bool

    @field_validator("chain_quests", mode="before")
    @classmethod
    def _sort_chains(cls, value):
        return order_chain_quests(value) if value else value
    prerequisites: Optional[List["PrerequisiteResponse"]] = None

class PrerequisiteResponse(QuestBase):
    id: uuid.UUID
    completed: bool
    model_config = ConfigDict(from_attributes=True)

class QuestListResponse(QuestBase):
    id: uuid.UUID
    completed: bool
    has_chain_quests: bool
    model_config = ConfigDict(from_attributes=True)

class DoneNavigationResponse(BaseModel):
    completed_navigation: NavigationResponse
    rewards: Optional[int] = None
    next_chain_quest: Optional[QuestResponse] = None
    next_navigation: Optional[NavigationResponse] = None
    model_config = ConfigDict(from_attributes=True)
