from fastapi import FastAPI
from app.api.v1 import router
from app.schema import quest_schema
from app.database import engine

app = FastAPI()
app.include_router(router.router)

# Telling PostgreSQL it needs to create the tables
quest_schema.Base.metadata.create_all(bind=engine)