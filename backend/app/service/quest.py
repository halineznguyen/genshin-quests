from app.schema import quest_schema
from sqlalchemy.orm import Session
from app.model.quest_model import Quest
import uuid


def get_all_quests(db: Session):
    all_quests = db.query(quest_schema.Quest).all()
    return all_quests

def get_quest_by_id(db: Session, id: int):
    quest = db.query(quest_schema.Quest).filter(quest_schema.Quest.id == id).first()
    if quest:
        return quest
    return "Quest not found"

# Function: Create a new Quest
def create_new_quest(quest_data: Quest, db: Session):
    new_quest = quest_schema.Quest(
        id=uuid.uuid4(),
        quest_name=quest_data.quest_name,
        quest_type=quest_data.quest_type,
        completed=False,
        completion_primogems=quest_data.completion_primogems,
        remaining_days=quest_data.remaining_days,
        grand_quest_id=quest_data.grand_quest_id
    )

    # Process the navigations
    for navigation in quest_data.navigations:
        new_nav = quest_schema.Navigation(
            id=uuid.uuid4(),
            description=navigation.description,
            status=False
        )
        new_quest.navigations.append(new_nav)

    # Process the prerequisite quests ids
    for prereq_id in quest_data.prerequisite_ids:
        new_prereq = quest_schema.QuestDependencies(prequisite_quest_id=prereq_id)
        new_quest.prerequisite_quest.append(new_prereq)

    db.add(new_quest)
    db.commit()
    db.refresh(new_quest)
    return new_quest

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