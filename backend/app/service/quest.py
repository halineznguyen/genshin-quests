from fastapi import HTTPException
from app.schema import quest_schema
from sqlalchemy.orm import Session, selectinload
from app.model.quest_model import QuestBase, QuestCreate, QuestEdit, QuestResponse, NavigationCreate, NavigationResponse
from typing import List
import uuid


def get_all_grand_quests(db: Session):
    all_quests = db.query(quest_schema.Quest).filter(quest_schema.Quest.grand_quest_id == None).all()
    
    if not all_quests:
        raise HTTPException(
            status_code=404,
            message=f"Cannot get all grand quests."
        )
    
    return all_quests

def get_grand_quest_by_id(db: Session, id: uuid.UUID):
    quest = db.query(quest_schema.Quest).options(selectinload(quest_schema.Quest.navigations)).filter(quest_schema.Quest.id == id).first()
    
    if not quest:
        raise HTTPException(
            status_code=404,
            message=f"Grand quest with {id} is not found."
        )
    
    return quest

# Function: Create a new Quest
def create_new_quest(quest_data: QuestCreate, db: Session):
    """Create a new quest"""
    new_quest = quest_schema.Quest(
        id=uuid.uuid4(),
        quest_name=quest_data.quest_name,
        quest_type=quest_data.quest_type,
        completed=False,
        completion_primogems=quest_data.completion_primogems,
        remaining_days=quest_data.remaining_days,
        grand_quest_id = None
    )

    # Check if chain_quests are provided:
    # If no chain quest -> standalone grand quest -> get the navigations
    if len(quest_data.chain_quests) == 0:
        extract_navigations(quest_data.navigations, new_quest)
    # If there are chain quests -> get each chain -> in each chain, get navigations
    else:
        previous_chain_id = None
        for chain_data in quest_data.chain_quests:
            new_chain = quest_schema.Quest(
                id=uuid.uuid4(),
                quest_name=chain_data.quest_name,
                quest_type=chain_data.quest_type,
                completed=False,
                completion_primogems=chain_data.completion_primogems,
                remaining_days=chain_data.remaining_days
            )
            extract_navigations(chain_data.navigations, new_chain)

            if previous_chain_id is not None:
                chain_dependency = quest_schema.QuestDependencies(
                    prerequisite_quest_id=previous_chain_id,
                    locked_quest_id=new_chain.id
                )
                new_chain.prerequisites_dependencies.append(chain_dependency)

            previous_chain_id = new_chain.id
            new_quest.chain_quests.append(new_chain)

    # Process the prerequisite quests ids: add the prerequisite quests ids and the current quest id
    for prereq_id in quest_data.prerequisite_ids:
        prereq_quest = db.query(quest_schema.Quest).filter(quest_schema.Quest.id == prereq_id).first()
        if not prereq_quest:
            raise HTTPException(
                status_code=404,
                message=f"Prerequisite quest with {prereq_id} does not exist."
            )
    
        quest_dependency = quest_schema.QuestDependencies(
            prerequisite_quest_id=prereq_id,
            locked_quest_id=new_quest.id
        )
        new_quest.prerequisites_dependencies.append(quest_dependency)

    db.add(new_quest)
    db.commit()
    db.refresh(new_quest)
    return new_quest

def extract_navigations(navigations_data: List[NavigationCreate], new_quest: quest_schema.Quest):
    """Get the navigations in a quest"""
    for navigation in navigations_data:
        new_nav = quest_schema.Navigation(
            id=uuid.uuid4(),
            description=navigation.description,
            status=False
        )
        new_quest.navigations.append(new_nav)

def add_chain_quest(id: uuid.UUID, quest_data: QuestCreate, db: Session):
    # Get grand quest from id
    grand_quest = db.query(quest_schema.Quest).filter(quest_schema.Quest.id == id).first()

    if not grand_quest:
        raise HTTPException(status_code=404, detail=f"Grand quest with {id} not found.")
    
    new_chain_quest = quest_schema.Quest(
        id=uuid.uuid4(),
        quest_name=quest_data.quest_name,
        quest_type=quest_data.quest_type,
        completed=False,
        completion_primogems=quest_data.completion_primogems,
        remaining_days=quest_data.remaining_days
    )

    if quest_data.navigations:
        extract_navigations(quest_data.navigations, new_chain_quest)

    # Auto locking for chain quests mechanic
    if grand_quest.chain_quests:
        previous_chain = grand_quest.chain_quests[-1]
        chain_dependency = quest_schema.QuestDependencies(
            prerequisite_quest_id=previous_chain.id,
            locked_quest_id=new_chain_quest.id
        )
        new_chain_quest.prerequisites_dependencies.append(chain_dependency)

    grand_quest.chain_quests.append(new_chain_quest)

    db.add(new_chain_quest)
    db.commit()

    db.refresh(new_chain_quest)
    return new_chain_quest


# add new navigation to a quest
def add_navigation(quest_id: uuid.UUID, navigation_data: NavigationCreate, db: Session):
    current_quest = db.query(quest_schema.Quest).filter(quest_schema.Quest.id == quest_id).first()

    if not current_quest:
        raise HTTPException(status=404, detail=f"Quest with {quest_id} not found.")
    
    new_navigation = quest_schema.Navigation(
        id=uuid.uuid4(),
        description=navigation_data.description,
        status=False
    )

    current_quest.navigations.append(new_navigation)
    db.add(new_navigation)
    db.commit()
    db.refresh(new_navigation)
    return new_navigation

def edit_quest(id: uuid.UUID, quest_data: QuestEdit, db: Session):
    db_quest = db.query(quest_schema.Quest).filter(quest_schema.Quest.id == id).first()
    if not db_quest:
        raise HTTPException(status_code=404, detail="Quest not found.")
    
    db_quest = quest_schema.Quest(**quest_data.model_dump())

    db.commit()
    db.refresh(db_quest)
    return db_quest

def toggle_navigation_completed(navigation_id: uuid.UUID, db: Session):
    navigation = db.query(quest_schema.Navigation).filter(quest_schema.Navigation.id == navigation_id).first()
    if not navigation:
        raise HTTPException(status_code=404, detail=f"Navigation with {navigation_id} not found.")
    
    # Toggle
    navigation.status = True
    
    # Check current quest completion status
    current_quest = navigation.quest

    response_data = {
        "completed_navigation": navigation,
        "rewards": None,
        "next_navigation": None
    }
    
    if current_quest.navigations:
        if all(nav.status == True for nav in current_quest.navigations):
            current_quest.completed = True
            response_data["rewards"] = current_quest.completion_primogems
        else:
            response_data["next_navigation"] = next((nav for nav in current_quest.navigations if nav.status==False), None)
    
    db.commit()
    db.refresh(navigation)
    
    return response_data
        

def delete_quest(id: int, db: Session):
    db_quest = db.query(quest_schema.Quest).filter(quest_schema.Quest.id == id).first()
    if db_quest:
        db.delete(db_quest)
        db.commit()
        return "Quest deleted successfully."
    else:
        return "No quest found"