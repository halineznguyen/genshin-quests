from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import router
from app.schema import quest_schema
from app.database import engine

app = FastAPI()

origins = [
    "http://localhost:3000",
    "http://localhost:5173"
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router.router)

# Telling PostgreSQL it needs to create the tables
quest_schema.Base.metadata.create_all(bind=engine)