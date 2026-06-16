import enum
from sqlalchemy import Enum

class QuestTypesEnum(enum.Enum):
    archon = "Archon"
    world = "World"
    commission = "Commission"