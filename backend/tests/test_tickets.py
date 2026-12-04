VALID = {
    "title": "Printer not working",
    "description": "The office printer prints strange characters.",
    "category": "Hardware",
    "priority": "High",
    "requester_id": 1,
}


def create(client, **overrides):
    return client.post("/tickets", json={**VALID, **overrides})


def test_create_ticket(client):
    response = create(client)
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "Open"
    assert body["title"] == "Printer not working"


def test_create_ticket_rejects_invalid_priority(client):
    assert create(client, priority="Urgent").status_code == 422


def test_create_ticket_rejects_unknown_requester(client):
    assert create(client, requester_id=999).status_code == 404


def test_get_missing_ticket_returns_404(client):
    assert client.get("/tickets/999").status_code == 404


def test_filter_by_priority_and_search(client):
    create(client, priority="High")
    create(client, title="Wi-Fi is slow", category="Network", priority="Low")

    high = client.get("/tickets", params={"priority": "High"}).json()
    assert len(high) == 1

    found = client.get("/tickets", params={"q": "wi-fi"}).json()
    assert len(found) == 1
    assert found[0]["category"] == "Network"


def test_resolving_requires_a_note(client):
    ticket_id = create(client).json()["id"]
    response = client.patch(f"/tickets/{ticket_id}", json={"status": "Resolved"})
    assert response.status_code == 400


def test_resolving_with_a_note_sets_resolved_at(client):
    ticket_id = create(client).json()["id"]
    response = client.patch(
        f"/tickets/{ticket_id}",
        json={"status": "Resolved", "resolution_note": "Installed the correct driver."},
    )
    assert response.status_code == 200
    assert response.json()["resolved_at"] is not None


def test_assign_ticket_to_agent(client):
    ticket_id = create(client).json()["id"]
    response = client.patch(f"/tickets/{ticket_id}", json={"assignee_id": 2})
    assert response.json()["assignee_id"] == 2


def test_add_and_read_comments(client):
    ticket_id = create(client).json()["id"]
    posted = client.post(
        f"/tickets/{ticket_id}/comments", json={"body": "Checking now.", "author_id": 2}
    )
    assert posted.status_code == 201
    detail = client.get(f"/tickets/{ticket_id}").json()
    assert len(detail["comments"]) == 1