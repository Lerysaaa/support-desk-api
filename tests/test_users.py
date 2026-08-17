from fastapi.testclient import TestClient


def test_create_and_get_user(client: TestClient) -> None:
    created = client.post(
        "/api/v1/users",
        json={"name": "Valeria Yudina", "email": "valeria@example.com"},
    )

    assert created.status_code == 201
    user_id = created.json()["id"]

    fetched = client.get(f"/api/v1/users/{user_id}")
    assert fetched.status_code == 200
    assert fetched.json()["email"] == "valeria@example.com"


def test_duplicate_email_returns_conflict(client: TestClient) -> None:
    payload = {"name": "First User", "email": "same@example.com"}
    assert client.post("/api/v1/users", json=payload).status_code == 201

    response = client.post("/api/v1/users", json=payload)

    assert response.status_code == 409
    assert response.json()["detail"] == "A user with this email already exists"
