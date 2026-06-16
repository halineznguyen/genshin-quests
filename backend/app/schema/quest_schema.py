# Schema are for your database shape

from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Enum, DateTime
from sqlalchemy.ext.declarative import declarative_base
from app.enums import QuestTypesEnum

Base = declarative_base()

class Quest(Base):
    """Quest Information"""
    __tablename__ = "quest"

    id = Column(Integer, primary_key=True, index=True, unique=True)
    quest_type = Column(Enum(QuestTypesEnum), default=QuestTypesEnum.archon, index=True)
    quest_name = Column(String, index=True)
    completed = Column(Boolean, default=False)
    completion_primogems = Column(Integer, index=True)
    remaining_days = Column(DateTime, index=True)

class QuestDependencies(Base):
    """Quest dependencies:
        - locked_quest_id: the id of the current quest in the chain
        - prerequisite_quest_id: the id of the quest that are blocked by this quest
    """
    __tablename__ = "quests_dependencies"

    locked_quest_id = Column(Integer, ForeignKey("quest.id"), primary_key=True, index=True)
    prerequisite_quest_id = Column(Integer, ForeignKey("quest.id"), primary_key=True, index=True)

class Navigation(Base):
    __tablename__ = "navigations"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(String, index=True)
    status = Column(Boolean, default=False)
    quest_id = Column(Integer, ForeignKey("quest.id"))