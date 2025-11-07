from fastapi import status
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _create_challenge_as_admin(payload=None):
    headers = {"X-Admin": "true"}
    if payload is None:
        payload = {"title": "Challenge 1", "description": "desc", "flag": "FLAG{test}"}
    r = client.post("/api/challenges/", json=payload, headers=headers)
    assert r.status_code == status.HTTP_201_CREATED
    return r.json(), headers


def test_admin_can_create_challenge():
    created, _ = _create_challenge_as_admin()
    assert created["title"] == "Challenge 1"


def test_non_admin_can_list_visible_challenges():
    created, _ = _create_challenge_as_admin()
    r = client.get("/api/challenges")
    assert r.status_code == status.HTTP_200_OK
    listed = r.json()
    assert any(c["id"] == created["id"] for c in listed)


def test_admin_can_set_visibility_and_non_admin_cannot_see():
    created, headers = _create_challenge_as_admin()
    cid = created["id"]

    # Admin hides the challenge
    r = client.patch(
        f"/api/challenges/{cid}/visibility", params={"visible": "false"}, headers=headers
    )
    assert r.status_code == status.HTTP_200_OK
    assert r.json()["visible"] is False

    # Non-admin cannot see the hidden challenge
    r = client.get(f"/api/challenges/{cid}")
    assert r.status_code == status.HTTP_404_NOT_FOUND

    # Admin can still see it
    r = client.get(f"/api/challenges/{cid}", headers=headers)
    assert r.status_code == status.HTTP_200_OK


def test_admin_can_update_challenge():
    created, headers = _create_challenge_as_admin()
    cid = created["id"]

    r = client.put(f"/api/challenges/{cid}", json={"title": "Updated"}, headers=headers)
    assert r.status_code == status.HTTP_200_OK
    assert r.json()["title"] == "Updated"


def test_admin_can_delete_challenge():
    created, headers = _create_challenge_as_admin()
    cid = created["id"]

    r = client.delete(f"/api/challenges/{cid}", headers=headers)
    assert r.status_code == status.HTTP_204_NO_CONTENT

    # Now not found for admin
    r = client.get(f"/api/challenges/{cid}", headers=headers)
    assert r.status_code == status.HTTP_404_NOT_FOUND


def test_non_admin_cannot_create():
    payload = {"title": "Challenge X", "description": "desc", "flag": "FLAG{test}"}
    r = client.post("/api/challenges/", json=payload)
    assert r.status_code == status.HTTP_403_FORBIDDEN
