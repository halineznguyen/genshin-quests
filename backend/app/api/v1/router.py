from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session
from sqlalchemy import Integer
from app.utils import mock
from app.model.quest_model import ChainQuestCreate, QuestCreate, QuestEdit, QuestResponse, QuestListResponse, QuestBase, NavigationCreate, NavigationResponse, DoneNavigationResponse
from app.enums import QuestTypesEnum
from app.database import session 
from app.service import quest
from typing import List
import uuid

router = APIRouter(prefix="/quest")

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

# Home page: with all quests


# Get all quests
# GET /
@router.get('/', response_model=List[QuestListResponse])
async def get_all_quests(db: Session = Depends(get_db)):
    all_grand_quests = quest.get_all_grand_quests(db=db)
    return all_grand_quests

# Get a grand quest with JSON payload cache
# GET /{id}
@router.get('/{id}', response_model=QuestResponse)
async def get_grand_quest_by_id(id: uuid.UUID, db: Session = Depends(get_db)):
    grand_quest = quest.get_grand_quest_by_id(db=db, id=id)
    return QuestResponse.model_validate(grand_quest)

# Create a new quest
# POST /
@router.post('/', response_model=QuestResponse)
async def create_new_quest(quest_data: QuestCreate, db: Session = Depends(get_db)):
    new_quest = quest.create_new_quest(quest_data=quest_data, db=db)
    return QuestResponse.model_validate(new_quest)

# Edit a quest
# PUT /{id}
@router.put('/{id}', response_model=QuestResponse)
async def edit_quest(id: uuid.UUID, quest_data: QuestEdit, db: Session = Depends(get_db)):
    db_quest = quest.edit_quest(id=id, quest_data=quest_data, db=db)
    return QuestResponse.model_validate(db_quest)


# Add new chain quest
# POST /{id}/chains
@router.post('/{grand_quest_id}/chains', response_model=QuestResponse)
async def add_chain_quest(grand_quest_id: uuid.UUID, quest_data: ChainQuestCreate, db: Session = Depends(get_db)):
    new_chain_quest = quest.add_chain_quest(id=grand_quest_id, quest_data=quest_data, db=db)
    return QuestResponse.model_validate(new_chain_quest)


# Add new navigation
# POST /{id}/navigations
@router.post('/{quest_id}/navigations', response_model=NavigationResponse)
async def add_navigation(quest_id: uuid.UUID, navigation_data: NavigationCreate, db: Session = Depends(get_db)):
    new_navigation = quest.add_navigation(quest_id=quest_id, navigation_data=navigation_data, db=db)
    return NavigationResponse.model_validate(new_navigation)


# Update navigation status (toggle)
# PUT navigation/{navigation_id}/completed
@router.put('/navigation/{navigation_id}/completed', response_model=DoneNavigationResponse)
async def toggle_navigation_status(navigation_id: uuid.UUID, db: Session = Depends(get_db)):
    response = quest.toggle_navigation_completed(navigation_id=navigation_id, db=db)
    return DoneNavigationResponse.model_validate(response)

# Delete a quest
# DELETE /{id}
@router.delete('/{id}', response_model=QuestResponse)
async def delete_quest(id: uuid.UUID, db: Session = Depends(get_db)):
    deleted_quest = quest.delete_quest(id=id, db=db)
    return QuestResponse.model_validate(deleted_quest)