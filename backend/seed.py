
import httpx
from app.enums import QuestTypesEnum
import uuid

BASE = "http://localhost:8000/quest/"

def make(client, data):
    r = client.post(BASE, json=data)
    r.raise_for_status()
    return r.json()

with httpx.Client() as c:
    make(c, {
        "quest_name": "Software Testing",
        "quest_type": "Archon",
        "completion_primogems": 60,
        "remaining_days": "2026-10-08T10:17:17.251Z",
        "navigations": [],
        "chain_quests": [
            {
            "chain_quests": [],
            "completion_primogems": 30,
            "navigations": [
                {
                "description": "Conducting test document."
                }
            ],
            "prerequisite_ids": [],
            "quest_name": "Assignment 1",
            "quest_type": "Archon"
            }
        ]
    })

    print("Seed completed.")