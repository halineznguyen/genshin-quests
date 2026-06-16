from fastapi import Depends
from app.schema import quest_schema
from sqlalchemy.orm import Session
from app.model.quest_model import Quest


def get_all_quests(db: Session):
    all_quests = db.query(quest_schema.Quest).all()
    return all_quests

def get_quest_by_id(db: Session, id: int):
    quest = db.query(quest_schema.Quest).filter(quest_schema.Quest.id == id).first()
    if quest:
        return quest
    return "Quest not found"

def create_new_quest(quest: Quest, db: Session):
    db.add(quest_schema.Quest(**quest.model_dump()))
    db.commit()
    return quest

def edit_quest(id: int, quest: Quest, db: Session):
    db_quest = db.query(quest_schema.Quest).filter(quest_schema.Quest.id == id).first()
    if db_quest:
        db_quest.quest_name = quest.quest_name
        db_quest.quest_type = quest.quest_type
        db_quest.completed = quest.completed
        db_quest.completion_primogems = quest.completion_primogems
        db_quest.remaining_days = quest.remaining_days
        db.commit()
        return db_quest
    else:
        return  "No quest found"
    
def delete_quest(id: int, db: Session):
    db_quest = db.query(quest_schema.Quest).filter(quest_schema.Quest.id == id).first()
    if db_quest:
        db.delete(db_quest)
        db.commit()
        return "Quest deleted successfully."
    else:
        return "No quest found"