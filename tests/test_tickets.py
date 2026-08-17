from fastapi.testclient import TestClient


def create_user(client: TestClient, email: str) -> int:
    response = client.post(
        "/api/v1/users",
        json={"name": "Test User", "email": email},
    )
    assert response.status_code == 201
    return response.json()["id"]


def create_ticket(client: TestClient, requester_id: int) -> dict:
    response = client.post(
        "/api/v1/tickets",
        json={
            "title": "Internet connection is unstable",
            "description": "The connection drops every few minutes.",
            "requester_id": requester_id,
            "priority": "high",
        },
    )
    assert response.status_code == 201
    return response.json()


def test_ticket_lifecycle(client: TestClient) -> None:
    requester_id = create_user(client, "requester@example.com")
    assignee_id = create_user(client, "agent@example.com")
    ticket = create_ticket(client, requester_id)

    started = client.patch(
        f"/api/v1/tickets/{ticket['id']}",
        json={"status": "in_progress", "assignee_id": assignee_id},
    )
    assert started.status_code == 200
    assert started.json()["status"] == "in_progress"
    assert started.json()["assignee_id"] == assignee_id

    resolved = client.patch(f"/api/v1/tickets/{ticket['id']}", json={"status": "resolved"})
    assert resolved.status_code == 200
    assert resolved.json()["status"] == "resolved"


def test_invalid_status_transition_returns_conflict(client: TestClient) -> None:
    requester_id = create_user(client, "transition@example.com")
    ticket = create_ticket(client, requester_id)

    response = client.patch(f"/api/v1/tickets/{ticket['id']}", json={"status": "resolved"})

    assert response.status_code == 409


def test_comments_are_blocked_after_closing(client: TestClient) -> None:
    requester_id = create_user(client, "comments@example.com")
    ticket = create_ticket(client, requester_id)

    comment = client.post(
        f"/api/v1/tickets/{ticket['id']}/comments",
        json={"body": "We are checking the connection.", "author_id": requester_id},
    )
    assert comment.status_code == 201

    closed = client.patch(f"/api/v1/tickets/{ticket['id']}", json={"status": "closed"})
    assert closed.status_code == 200

    blocked = client.post(
        f"/api/v1/tickets/{ticket['id']}/comments",
        json={"body": "One more detail", "author_id": requester_id},
    )
    assert blocked.status_code == 409
