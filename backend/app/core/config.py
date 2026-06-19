from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

QUEST_CREATE_EXAMPLE = {
    "quest_name": "New Quest Title",
    "quest_type": "Archon",
    "completion_primogems": 60,
    "remaining_days": "2026-06-19T00:00:00",
    "navigations": [{"description": "Talk to the NPC"}],
    "chain_quests": [
        {
            "quest_name": "Part 1",
            "quest_type": "Archon",
            "completion_primogems": 30,
            "navigations": [{"description": "Find the sword"}],
            "chain_quests": [],
            "prerequisite_ids": []
        }
    ],
    "prerequisite_ids": ["3fa85f64-5717-4562-b3fc-2c963f66afa6"]
}