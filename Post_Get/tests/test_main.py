import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture(autouse=True)
def clear_db():
    """Reset the in-memory store before each test."""
    main.quests_db.clear()
    main.next_quest_id = 1
    yield


client = TestClient(main.app)


@pytest.mark.parametrize("hearts", [1, 2, 3])
def test_create_quest_valid_hearts(hearts: int):
    response = client.post(
        "/quests",
        json={
            "title": f"Quest {hearts}",
            "description": "Test quest",
            "hearts": hearts,
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == f"Quest {hearts}"
    assert data["hearts"] == hearts
    assert data["message"] == "Quest created successfully"


@pytest.mark.parametrize("invalid_hearts", [0, 4, -1, 99, "three"])
def test_create_quest_invalid_hearts_rejected(invalid_hearts):
    response = client.post(
        "/quests",
        json={
            "title": "Invalid Quest",
            "hearts": invalid_hearts,
        },
    )
    assert response.status_code == 422


@pytest.mark.parametrize("blank_title", ["", "   "])
def test_create_quest_empty_title_rejected(blank_title: str):
    response = client.post(
        "/quests",
        json={
            "title": blank_title,
            "hearts": 2,
        },
    )
    assert response.status_code == 422


def test_get_quest_success():
    create_res = client.post(
        "/quests",
        json={
            "title": "Rescue the Villager",
            "description": "Escort back to camp",
            "hearts": 3,
        },
    )
    quest_id = create_res.json()["id"]

    get_res = client.get(f"/quests/{quest_id}")
    assert get_res.status_code == 200
    data = get_res.json()
    assert data["id"] == quest_id
    assert data["title"] == "Rescue the Villager"
    assert data["description"] == "Escort back to camp"
    assert data["hearts"] == 3
    assert data["message"] == "Quest retrieved successfully"


def test_get_quest_unknown_id_returns_404():
    response = client.get("/quests/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Quest with id 999 not found"


def test_frontend_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "Quest FastAPI Tester" in response.text
