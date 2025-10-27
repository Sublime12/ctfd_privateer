from fastapi import status
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_challenge_crud_and_visibility_admin_flow():
    # Admin creates a challenge
    headers = {"X-Admin": "true"}
    payload = {"title": "Challenge 1", "description": "desc", "flag": "FLAG{test}"}
    r = client.post("/challenges/", json=payload, headers=headers)
    assert r.status_code == status.HTTP_201_CREATED
    created = r.json()
    assert created["title"] == payload["title"]
    cid = created["id"]

    # Non-admin can list visible challenges
    r = client.get("/challenges")
    assert r.status_code == status.HTTP_200_OK
    listed = r.json()
    assert any(c["id"] == cid for c in listed)

    # Admin hides the challenge
    r = client.patch(f"/challenges/{cid}/visibility", params={"visible": "false"}, headers=headers)
    assert r.status_code == status.HTTP_200_OK
    assert r.json()["visible"] is False

    # Non-admin cannot see the hidden challenge
    r = client.get(f"/challenges/{cid}")
    assert r.status_code == status.HTTP_404_NOT_FOUND

    # Admin can still see it
    r = client.get(f"/challenges/{cid}", headers=headers)
    assert r.status_code == status.HTTP_200_OK

    # Admin updates the challenge
    r = client.put(f"/challenges/{cid}", json={"title": "Updated"}, headers=headers)
    assert r.status_code == status.HTTP_200_OK
    assert r.json()["title"] == "Updated"

    # Admin deletes the challenge
    r = client.delete(f"/challenges/{cid}", headers=headers)
    assert r.status_code == status.HTTP_204_NO_CONTENT

    # Now not found
    r = client.get(f"/challenges/{cid}", headers=headers)
    assert r.status_code == status.HTTP_404_NOT_FOUND

    # Non-admin cannot create
    r = client.post("/challenges/", json=payload)
    assert r.status_code == status.HTTP_403_FORBIDDEN
