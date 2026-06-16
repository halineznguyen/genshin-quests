# Model is for validating data passed shape
from pydantic import BaseModel
from app.enums import QuestTypesEnum
from datetime import datetime

class Quest(BaseModel):
    id: int
    quest_name: str
    quest_type: QuestTypesEnum
    completed: bool
    completion_primogems: int
    remaining_days: datetime

