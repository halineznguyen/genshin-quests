# Model is for validating data passed shape
from pydantic import BaseModel, ConfigDict
from app.enums import QuestTypesEnum
from datetime import datetime
from typing import List, Optional
import uuid

from app.core.config import QUEST_CREATE_EXAMPLE

class NavigationCreate(BaseModel):
    description: str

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

class QuestCreate(QuestBase):
    navigations: List[NavigationCreate] = []
    chain_quests: List["QuestCreate"] = []
    prerequisite_ids: List[uuid.UUID] = []
    model_config = ConfigDict(json_schema_extra={'example':QUEST_CREATE_EXAMPLE})

class QuestEdit(QuestBase):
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
