# Model is for validating data passed shape
from pydantic import BaseModel
from app.enums import QuestTypesEnum
from datetime import datetime
from typing import List, Optional
import uuid

class Navigation(BaseModel):
    description: str

class Quest(BaseModel):
    quest_name: str
    quest_type: QuestTypesEnum
    completion_primogems: int
    remaining_days: Optional[datetime] = None
    navigations: List[Navigation]
    grand_quest_id: Optional[uuid.UUID] = None
    prerequisite_ids: List[uuid.UUID] = []