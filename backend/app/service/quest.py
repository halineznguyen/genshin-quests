from fastapi import HTTPException
from app.schema import quest_schema
from sqlalchemy.orm import Session, selectinload
from app.model.quest_model import QuestBase, QuestCreate, QuestEdit, QuestResponse, NavigationCreate, NavigationResponse
from typing import List
import uuid


def get_all_grand_quests(db: Session):
    all_quests = db.query(quest_schema.Quest).filter(quest_schema.Quest.grand_quest_id == None).all()
    
    return all_quests

def get_grand_quest_by_id(db: Session, id: uuid.UUID):
    quest = db.query(quest_schema.Quest).options(
        selectinload(quest_schema.Quest.navigations),
        selectinload(quest_schema.Quest.prerequisites)
    ).filter(quest_schema.Quest.id == id).first()
    
    if not quest:
        raise HTTPException(
            status_code=404,
            detail=f"Grand quest with {id} is not found."
        )
    
    return quest

# Function: Create a new Quest
def create_new_quest(quest_data: QuestCreate, db: Session):
    """Create a new quest
    
    Params:
    - quest_data: data got from QuestCreate request
    - db: Database session
    """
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
        _extract_navigations(quest_data.navigations, new_quest)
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
            _extract_navigations(chain_data.navigations, new_chain)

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
                detail=f"Prerequisite quest with {prereq_id} does not exist."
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

def _extract_navigations(navigations_data: List[NavigationCreate], new_quest: quest_schema.Quest):
    """Get the navigations in a quest
    
    Params:
    - navigations_data: data from NavigationCreate request
    - new_quest: newly created quest object
    """
    for navigation in navigations_data:
        new_nav = quest_schema.Navigation(
            id=uuid.uuid4(),
            description=navigation.description,
            status=False
        )
        new_quest.navigations.append(new_nav)

def _sync_prerequisites(locked_quest_id: uuid.UUID, prerequisite_quest_ids: List[uuid.UUID], db: Session):
    current_locked_dependency = db.query(quest_schema.QuestDependencies).filter(
        quest_schema.QuestDependencies.locked_quest_id == locked_quest_id
    ).all()

    current_locked_ids = set([dep.prerequisite_quest_id for dep in current_locked_dependency])
    new_locked_ids = set(prerequisite_quest_ids)

    # ids to add to database = new locked - current locked
    ids_to_add = new_locked_ids - current_locked_ids

    # ids to remove = current locked - new locked
    ids_to_remove = current_locked_ids - new_locked_ids

    if ids_to_remove:
        db.query(quest_schema.QuestDependencies).filter(
            quest_schema.QuestDependencies.locked_quest_id == locked_quest_id,
            quest_schema.QuestDependencies.prerequisite_quest_id.in_(ids_to_remove)
        ).delete(synchronize_session=False)

    for pre_req in ids_to_add:
        new_dependency = quest_schema.QuestDependencies(
            prerequisite_quest_id=pre_req,
            locked_quest_id=locked_quest_id
        )
        db.add(new_dependency)


def add_chain_quest(id: uuid.UUID, quest_data: QuestCreate, db: Session):
    """Add new chain quest
    
    Params:
    - id: ID of chain quest created with UUID
    - quest_data: chain quest data from request
    - db: Database session
    """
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
        _extract_navigations(quest_data.navigations, new_chain_quest)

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
    """Add new navigation to a quest
        
        Params:
        - quest_id: ID of navigation created with UUID
        - navigation_data: navigation data from request
        - db: Database session
        """
    current_quest = db.query(quest_schema.Quest).filter(quest_schema.Quest.id == quest_id).first()

    if not current_quest:
        raise HTTPException(status_code=404, detail=f"Quest with {quest_id} not found.")
    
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


# Edit a quest
def edit_quest(id: uuid.UUID, quest_data: QuestEdit, db: Session):
    """Edit a quest
        
        Params:
        - id: ID of the quest created with UUID
        - quest_data: editing quest data from request
        - db: Database session
        """
    
    db_quest = db.query(quest_schema.Quest).filter(quest_schema.Quest.id == id).first()
    if not db_quest:
        raise HTTPException(status_code=404, detail="Quest not found.")
    
    update_data = quest_data.model_dump(
        exclude={"prerequisite_ids", "id"},
        exclude_unset=True
    )
    for key, value in update_data.items():
        setattr(db_quest, key, value)
    
    if quest_data.prerequisite_ids is not None:
        _sync_prerequisites(
            locked_quest_id=id, 
            prerequisite_quest_ids=quest_data.prerequisite_ids, 
            db=db
        )

    db.commit()
    db.refresh(db_quest)
    return db_quest

def toggle_navigation_completed(navigation_id: uuid.UUID, db: Session):
    navigation = db.query(quest_schema.Navigation).filter(quest_schema.Navigation.id == navigation_id).first()
    if not navigation:
        raise HTTPException(status_code=404, detail=f"Navigation with {navigation_id} not found.")
    
    # Toggle
    navigation.status = not navigation.status
    
    # Check current quest completion status
    current_quest = navigation.quest

    response_data = {
        "completed_navigation": navigation,
        "rewards": None,
        "next_chain_quest": None,
        "next_navigation": None
    }
    
    rewards = 0
    if not navigation.status:
        # Un-completing a navigation re-opens its quest (and grand quest)
        current_quest.completed = False
        if current_quest.grand_quest is not None:
            current_quest.grand_quest.completed = False
    elif current_quest.navigations:
        if all(nav.status == True for nav in current_quest.navigations):
            current_quest.completed = True
            rewards = current_quest.completion_primogems

            if current_quest.grand_quest_id:
                grand_quest = current_quest.grand_quest

                current_index = grand_quest.chain_quests.index(current_quest)
                if current_index + 1 < len(grand_quest.chain_quests):
                    response_data["next_chain_quest"] = grand_quest.chain_quests[current_index + 1]

                if all(quest.completed == True for quest in grand_quest.chain_quests):
                    grand_quest.completed = True 
                    rewards += grand_quest.completion_primogems

        else:
            response_data["next_navigation"] = next((nav for nav in current_quest.navigations if nav.status==False), None)

        response_data["rewards"] = rewards if rewards > 0 else None
    
    db.commit()
    db.refresh(navigation)
    
    return response_data
        

# Delete a quest
def delete_quest(id: uuid.UUID, db: Session):
    """Delete a quest
        
        Params:
        - id: ID of the quest created with UUID
        - db: Database session
        """
    # Get deleting quest using id
    current_quest = db.query(quest_schema.Quest).options(
        selectinload(quest_schema.Quest.navigations),
        selectinload(quest_schema.Quest.prerequisites),
        selectinload(quest_schema.Quest.chain_quests),
    ).filter(quest_schema.Quest.id == id).first()
    
    if not current_quest:
        raise HTTPException(
            status_code=404,
            detail=f"Quest with {id} not found."
        )
    
    db.delete(current_quest)
    db.commit()

    return current_quest
