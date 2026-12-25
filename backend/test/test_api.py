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
                                    "prerequisite_ids": []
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


# ---------- Regression tests for backend bug fixes ----------

MISSING_ID = "00000000-0000-0000-0000-000000000001"


def _create(c, name="Q", navigations=None, **extra):
    r = c.post("/quest/", json={
        "quest_name": name,
        "quest_type": "Archon",
        "completion_primogems": 10,
        "navigations": [{"description": d} for d in (navigations or [])],
        **extra,
    })
    assert r.status_code == 200, r.text
    return r.json()


def test_get_all_quests_empty_returns_empty_list(client):
    r = client.get("/quest/")
    assert r.status_code == 200
    assert r.json() == []


def test_get_missing_quest_returns_404(client):
    assert client.get(f"/quest/{MISSING_ID}").status_code == 404


def test_create_with_missing_prerequisite_returns_404(client):
    r = client.post("/quest/", json={
        "quest_name": "Q", "quest_type": "Archon",
        "completion_primogems": 1, "prerequisite_ids": [MISSING_ID],
    })
    assert r.status_code == 404


def test_add_navigation_to_missing_quest_returns_404(client):
    r = client.post(f"/quest/{MISSING_ID}/navigations", json={"description": "x"})
    assert r.status_code == 404


def test_add_chain_to_missing_quest_returns_404(client):
    r = client.post(f"/quest/{MISSING_ID}/chains", json={
        "quest_name": "c", "quest_type": "Archon", "completion_primogems": 1,
    })
    assert r.status_code == 404


def test_edit_and_delete_missing_quest_return_404(client):
    body = {"quest_name": "x", "quest_type": "Archon", "completion_primogems": 1}
    assert client.put(f"/quest/{MISSING_ID}", json=body).status_code == 404
    assert client.delete(f"/quest/{MISSING_ID}").status_code == 404


def test_toggle_missing_navigation_returns_404(client):
    assert client.put(f"/quest/navigation/{MISSING_ID}/completed").status_code == 404


def test_edit_prerequisites_add_and_clear(client):
    a = _create(client, "A")
    b = _create(client, "B")
    body = {"quest_name": "B", "quest_type": "Archon", "completion_primogems": 10}

    r = client.put(f"/quest/{b['id']}", json={**body, "prerequisite_ids": [a["id"]]})
    assert r.status_code == 200
    got = client.get(f"/quest/{b['id']}").json()
    assert [p["id"] for p in got["prerequisites"]] == [a["id"]]
    assert got["is_locked"] is True

    # omitting prerequisite_ids leaves them untouched
    client.put(f"/quest/{b['id']}", json=body)
    assert len(client.get(f"/quest/{b['id']}").json()["prerequisites"]) == 1

    # empty list clears them
    client.put(f"/quest/{b['id']}", json={**body, "prerequisite_ids": []})
    got = client.get(f"/quest/{b['id']}").json()
    assert got["prerequisites"] == []
    assert got["is_locked"] is False


def test_edit_uses_url_id_not_body_id(client):
    a = _create(client, "A")
    b = _create(client, "B")
    c_ = _create(client, "C")
    body = {"quest_name": "B", "quest_type": "Archon", "completion_primogems": 10,
            "id": c_["id"], "prerequisite_ids": [a["id"]]}
    client.put(f"/quest/{b['id']}", json=body)
    assert len(client.get(f"/quest/{b['id']}").json()["prerequisites"]) == 1
    assert client.get(f"/quest/{c_['id']}").json()["prerequisites"] == []


def test_toggle_navigation_completes_and_reopens_quest(client):
    q = _create(client, "Q", navigations=["one"])
    nav_id = client.get(f"/quest/{q['id']}").json()["navigations"][0]["id"]

    r = client.put(f"/quest/navigation/{nav_id}/completed")
    assert r.status_code == 200
    assert r.json()["completed_navigation"]["status"] is True
    assert r.json()["rewards"] == 10
    assert client.get(f"/quest/{q['id']}").json()["completed"] is True

    # second call toggles back and re-opens the quest
    r = client.put(f"/quest/navigation/{nav_id}/completed")
    assert r.json()["completed_navigation"]["status"] is False
    assert client.get(f"/quest/{q['id']}").json()["completed"] is False


def test_chain_progression_returns_next_chain_and_grand_reward(client):
    grand = _create(client, "Grand", chain_quests=[
        {"quest_name": "c1", "quest_type": "Archon", "completion_primogems": 5,
         "navigations": [{"description": "n1"}]},
        {"quest_name": "c2", "quest_type": "Archon", "completion_primogems": 7,
         "navigations": [{"description": "n2"}]},
    ])
    chains = {c["quest_name"]: c for c in client.get(f"/quest/{grand['id']}").json()["chain_quests"]}
    n1 = chains["c1"]["navigations"][0]["id"]
    n2 = chains["c2"]["navigations"][0]["id"]

    r = client.put(f"/quest/navigation/{n1}/completed").json()
    assert r["next_chain_quest"]["id"] == chains["c2"]["id"]
    assert r["rewards"] == 5

    r = client.put(f"/quest/navigation/{n2}/completed").json()
    assert r["rewards"] == 7 + 10  # chain + grand quest reward
    assert client.get(f"/quest/{grand['id']}").json()["completed"] is True


# ---------- Create-quest validation and ordering ----------

def _body(**over):
    return {"quest_name": "Q", "quest_type": "Archon", "completion_primogems": 10, **over}


@pytest.mark.parametrize("over", [
    {"quest_name": ""},
    {"quest_name": "   "},
    {"quest_name": "x" * 201},
    {"completion_primogems": -1},
    {"completion_primogems": 10**7},
    {"navigations": [{"description": ""}]},
    {"navigations": [{"description": "n"}] * 51},
    {"quest_type": "Nope"},
])
def test_create_rejects_invalid_input(client, over):
    assert client.post("/quest/", json=_body(**over)).status_code == 422


def test_create_rejects_duplicate_prerequisites(client):
    a = _create(client, "A")
    r = client.post("/quest/", json=_body(prerequisite_ids=[a["id"], a["id"]]))
    assert r.status_code == 422


def test_create_rejects_silently_dropped_fields(client):
    chain = {"quest_name": "c", "quest_type": "Archon", "completion_primogems": 1}
    # top-level navigations alongside chains
    assert client.post("/quest/", json=_body(
        navigations=[{"description": "x"}], chain_quests=[chain])).status_code == 422
    # nested chains
    assert client.post("/quest/", json=_body(
        chain_quests=[{**chain, "chain_quests": [chain]}])).status_code == 422
    # chain-level prerequisites
    assert client.post("/quest/", json=_body(
        chain_quests=[{**chain, "prerequisite_ids": [MISSING_ID]}])).status_code == 422


def test_create_reports_all_missing_prerequisites(client):
    r = client.post("/quest/", json=_body(prerequisite_ids=[MISSING_ID]))
    assert r.status_code == 404
    assert MISSING_ID in r.json()["detail"]


def test_create_normalises_name_and_timezone(client):
    q = _create(client, "  Padded  ", remaining_days="2026-06-19T08:00:00+02:00")
    assert q["quest_name"] == "Padded"
    assert q["remaining_days"].startswith("2026-06-19T06:00:00")


def test_chains_keep_creation_order_and_new_chain_appends(client):
    names = [f"c{i}" for i in range(6)]
    chains = [{"quest_name": n, "quest_type": "Archon", "completion_primogems": 1,
               "navigations": [{"description": "n"}]} for n in names]
    grand = _create(client, "G", chain_quests=chains)
    assert [c["quest_name"] for c in grand["chain_quests"]] == names

    r = client.post(f"/quest/{grand['id']}/chains", json={
        "quest_name": "c6", "quest_type": "Archon", "completion_primogems": 1})
    assert r.status_code == 200
    got = client.get(f"/quest/{grand['id']}").json()["chain_quests"]
    assert [c["quest_name"] for c in got] == names + ["c6"]
    assert got[-1]["is_locked"] is True


def test_add_chain_rules(client):
    chain = {"quest_name": "c", "quest_type": "Archon", "completion_primogems": 1}
    grand = _create(client, "G", chain_quests=[chain])
    child_id = grand["chain_quests"][0]["id"]
    # cannot nest under a chain
    assert client.post(f"/quest/{child_id}/chains", json=chain).status_code == 400
    # chain-level extras rejected
    assert client.post(f"/quest/{grand['id']}/chains",
                       json={**chain, "chain_quests": [chain]}).status_code == 422
    # standalone quest with navigations can't gain chains
    solo = _create(client, "S", navigations=["x"])
    assert client.post(f"/quest/{solo['id']}/chains", json=chain).status_code == 400


def test_adding_chain_reopens_completed_grand_quest(client):
    chain = {"quest_name": "c", "quest_type": "Archon", "completion_primogems": 1,
             "navigations": [{"description": "n"}]}
    grand = _create(client, "G", chain_quests=[chain])
    nav = grand["chain_quests"][0]["navigations"][0]["id"]
    client.put(f"/quest/navigation/{nav}/completed")
    assert client.get(f"/quest/{grand['id']}").json()["completed"] is True
    client.post(f"/quest/{grand['id']}/chains", json={**chain, "quest_name": "c2"})
    assert client.get(f"/quest/{grand['id']}").json()["completed"] is False
