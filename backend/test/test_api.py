from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest
import uuid
from main import app

client = TestClient(app)

# @pytest.fixture(scope="function")
# def database_connection():
#     print("\nConnecting to the database")
#     db = {"status": "connected"}

#     yield db

#     print("\nClosing db connection")
#     db["status"] = "disconnected"

def test_get_all_quests():
    response = client.get("/quest/")
    assert response.status_code == 200


def test_get_quest_by_id():
    new_quest = client.post('/quest/',
                        json={"quest_name": "Quest Test by ID",
                                "quest_type": "Archon",
                                "completion_primogems": 60,
                                "navigations": [],
                                "chain_quests": []
                            })
    data = new_quest.json()
    new_quest_id = data.pop("id")
    
    response = client.get(f'/quest/{new_quest_id}')

    assert response.status_code == 200
    response_data = response.json()
    response_id = response_data.pop("id")
    assert response_id == new_quest_id
    assert response_data == {
        "completed": False,
        "grand_quest_id": None,
        "is_locked": False,
        "prerequisites": [],
        "quest_name": "Quest Test by ID",
        "quest_type": "Archon",
        "completion_primogems": 60,
        "remaining_days": None,
        "navigations": [],
        "chain_quests": []
    }

    deleted = client.delete(f"/quest/{new_quest_id}")
    print(deleted.status_code)


def test_create_new_quest():
    response = client.post('/quest/',
                           json={"quest_name": "Quest Test 1",
                                   "quest_type": "Archon",
                                   "completion_primogems": 60,
                                   "navigations": [],
                                   "chain_quests": []
                                })

    assert response.status_code == 200
    data = response.json()

    quest_id = data.pop("id")
    uuid.UUID(quest_id)
    assert data == {
        "completed": False,
        "grand_quest_id": None,
        "is_locked": False,
        "prerequisites": [],
        "quest_name": "Quest Test 1",
        "quest_type": "Archon",
        "completion_primogems": 60,
        "remaining_days": None,
        "navigations": [],
        "chain_quests": []
    }


def test_edit_quest():
    new_quest = client.post('/quest/',
                            json={"quest_name": "Quest Test Edit",
                                    "quest_type": "Archon",
                                    "completion_primogems": 60,
                                    "navigations": [],
                                    "chain_quests": []
                                })

    new_quest_data = new_quest.json()
    new_quest_id = new_quest_data.pop("id")

    response = client.put(f"/quest/{new_quest_id}",
                              json={"quest_name": "Quest Test Edit",
                                    "quest_type": "World",
                                    "completion_primogems": 30,
                                    "id": new_quest_id,
                                    "prerequisites_ids": []
                              })

    edited_data = response.json()
    edited_id = edited_data.pop("id")

    assert response.status_code == 200
    assert edited_id == new_quest_id
    assert edited_data == {
        "completed": False,
        "grand_quest_id": None,
        "is_locked": False,
        "prerequisites": [],
        "quest_name": "Quest Test Edit",
        "quest_type": "World",
        "completion_primogems": 30,
        "remaining_days": None,
        "navigations": [],
        "chain_quests": []
    }
