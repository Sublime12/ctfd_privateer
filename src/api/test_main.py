from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_main_should_return_helloworld():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello World"}
