from fastapi import status
from fastapi.testclient import TestClient

from .main import app

client = TestClient(app)


def test_main_should_return_helloworld():
    response = client.get("/api")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"message": "Hello World!"}
