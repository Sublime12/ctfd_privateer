from fastapi import status
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

# Constants to avoid magic numbers in tests
POINTS_A = 50
POINTS_B = 15


def _create_entry(payload=None):
    if payload is None:
        payload = {"user_id": 1, "username": "alice", "initial_score": 0}
    r = client.post("/api/scoreboards/", json=payload)
    assert r.status_code == status.HTTP_201_CREATED
    return r.json()


def test_create_and_list_entries():
    created = _create_entry()
    r = client.get("/api/scoreboards/")
    assert r.status_code == status.HTTP_200_OK
    listed = r.json()
    assert any(e["id"] == created["id"] for e in listed)


def test_add_solve_updates_score_and_last_solve_at():
    created = _create_entry()
    eid = created["id"]

    payload = {"add_solve": {"challenge_id": 10, "points": POINTS_A}}
    r = client.put(f"/api/scoreboards/{eid}", json=payload)
    assert r.status_code == status.HTTP_200_OK
    updated = r.json()
    assert updated["score"] == POINTS_A
    assert updated["last_solve_at"] is not None


def test_cannot_add_duplicate_solve():
    created = _create_entry()
    eid = created["id"]
    payload = {"add_solve": {"challenge_id": 11, "points": 10}}
    r = client.put(f"/api/scoreboards/{eid}", json=payload)
    assert r.status_code == status.HTTP_200_OK

    # adding the same challenge again should fail
    r = client.put(f"/api/scoreboards/{eid}", json=payload)
    assert r.status_code == status.HTTP_400_BAD_REQUEST


def test_remove_solve_and_delete_entry():
    created = _create_entry()
    eid = created["id"]
    # add two solves
    client.put(f"/api/scoreboards/{eid}", json={"add_solve": {"challenge_id": 21, "points": 5}})
    client.put(
        f"/api/scoreboards/{eid}", json={"add_solve": {"challenge_id": 22, "points": POINTS_B}}
    )

    # remove one
    r = client.put(f"/api/scoreboards/{eid}", json={"remove_solve_challenge_id": 21})
    assert r.status_code == status.HTTP_200_OK
    updated = r.json()
    assert updated["score"] == POINTS_B

    # delete
    r = client.delete(f"/api/scoreboards/{eid}")
    assert r.status_code == status.HTTP_204_NO_CONTENT

    # now 404
    r = client.get(f"/api/scoreboards/{eid}")
    assert r.status_code == status.HTTP_404_NOT_FOUND
