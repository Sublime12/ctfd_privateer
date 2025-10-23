
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_challenges_should_return_challenge_welcome():
    response = client.get("/challenges")
    assert response.status_code == 200
    assert response.json() == {"message": "welcome challenges"}