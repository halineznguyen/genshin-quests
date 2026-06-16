from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session
from sqlalchemy import Integer
from app.utils import mock
from app.model.quest_model import Quest
from app.enums import QuestTypesEnum
from app.database import session 
from app.service import quest

router = APIRouter(prefix="/quest")

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

# Home page: with all quests
# GET /
@router.get('/')
async def get_all_quests(db: Session = Depends(get_db)):
    db_all_quests = quest.get_all_quests(db=db)
    return db_all_quests

# GET /{id}
@router.get('/{id}')
async def get_quest_by_id(id: int, db: Session = Depends(get_db)):
    db_quest = quest.get_quest_by_id(db=db, id=id)
    return db_quest

# POST /
@router.post('/')
async def create_new_quest(quest_data: Quest, db: Session = Depends(get_db)):
    new_quest = quest.create_new_quest(quest_data=quest_data, db=db)
    return new_quest


# PUT /{id}
@router.put('/{id}')
async def edit_quest(id: int, quest_data: Quest, db: Session = Depends(get_db)):
    db_quest = quest.edit_quest(id=id, quest=quest_data, db=db)
    return db_quest

# DELETE /{id}
@router.delete('/{id}')
async def delete_quest(id: int, db: Session = Depends(get_db)):
    deleted_quest = quest.delete_quest(id=id, db=db)
    return deleted_quest