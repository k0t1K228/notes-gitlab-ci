from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_delete_note():
    created = client.post("/notes", json={"text": "купить молоко"})
    assert created.status_code == 201
    note_id = created.json()["id"]
    assert created.json() in client.get("/notes").json()

    assert client.delete(f"/notes/{note_id}").status_code == 204
    assert client.delete(f"/notes/{note_id}").status_code == 404


def test_empty_note_is_rejected():
    assert client.post("/notes", json={"text": ""}).status_code == 422
