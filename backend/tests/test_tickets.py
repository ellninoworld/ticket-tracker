VALID = {
    "title": "Printer not working",
    "description": "The office printer prints strange characters.",
    "category": "Hardware",
    "priority": "High",
}


def create(client, headers, **overrides):
    return client.post("/tickets", json={**VALID, **overrides}, headers=headers)


def test_create_ticket_uses_the_logged_in_user(client, requester):
    response = create(client, requester)
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "Open"
    assert body["requester_id"] == 1


def test_tickets_require_login(client):
    assert client.get("/tickets").status_code == 401
    assert client.post("/tickets", json=VALID).status_code == 401


def test_create_ticket_rejects_invalid_priority(client, requester):
    assert create(client, requester, priority="Urgent").status_code == 422


def test_get_missing_ticket_returns_404(client, requester):
    assert client.get("/tickets/999", headers=requester).status_code == 404


def test_filter_by_priority_and_search(client, requester):
    create(client, requester, priority="High")
    create(client, requester, title="Wi-Fi is slow", category="Network", priority="Low")

    high = client.get("/tickets", params={"priority": "High"}, headers=requester).json()
    assert len(high) == 1

    found = client.get("/tickets", params={"q": "wi-fi"}, headers=requester).json()
    assert len(found) == 1
    assert found[0]["category"] == "Network"


def test_requester_only_sees_own_tickets(client, requester, other_requester):
    create(client, requester)
    create(client, other_requester, title="Laptop will not start")

    mine = client.get("/tickets", headers=requester).json()
    assert len(mine) == 1
    assert mine[0]["requester_id"] == 1


def test_requester_cannot_open_someone_elses_ticket(client, requester, other_requester):
    ticket_id = create(client, requester).json()["id"]
    response = client.get(f"/tickets/{ticket_id}", headers=other_requester)
    assert response.status_code == 404


def test_agent_sees_all_tickets(client, requester, other_requester, agent):
    create(client, requester)
    create(client, other_requester)
    assert len(client.get("/tickets", headers=agent).json()) == 2


def test_requester_cannot_change_status(client, requester):
    ticket_id = create(client, requester).json()["id"]
    response = client.patch(f"/tickets/{ticket_id}", json={"status": "Closed"}, headers=requester)
    assert response.status_code == 403


def test_resolving_requires_a_note(client, requester, agent):
    ticket_id = create(client, requester).json()["id"]
    response = client.patch(f"/tickets/{ticket_id}", json={"status": "Resolved"}, headers=agent)
    assert response.status_code == 400


def test_resolving_with_a_note_sets_resolved_at(client, requester, agent):
    ticket_id = create(client, requester).json()["id"]
    response = client.patch(
        f"/tickets/{ticket_id}",
        json={"status": "Resolved", "resolution_note": "Installed the correct driver."},
        headers=agent,
    )
    assert response.status_code == 200
    assert response.json()["resolved_at"] is not None


def test_agent_can_assign_a_ticket(client, requester, agent):
    ticket_id = create(client, requester).json()["id"]
    response = client.patch(f"/tickets/{ticket_id}", json={"assignee_id": 3}, headers=agent)
    assert response.json()["assignee_id"] == 3


def test_comments_use_the_logged_in_user(client, requester, agent):
    ticket_id = create(client, requester).json()["id"]
    posted = client.post(
        f"/tickets/{ticket_id}/comments", json={"body": "Checking now."}, headers=agent
    )
    assert posted.status_code == 201
    assert posted.json()["author_id"] == 3

    detail = client.get(f"/tickets/{ticket_id}", headers=requester).json()
    assert len(detail["comments"]) == 1


def test_other_requester_cannot_comment(client, requester, other_requester):
    ticket_id = create(client, requester).json()["id"]
    response = client.post(
        f"/tickets/{ticket_id}/comments", json={"body": "Hi"}, headers=other_requester
    )
    assert response.status_code == 404

def test_tickets_include_the_names_of_the_people_involved(client, requester, agent):
    ticket_id = create(client, requester).json()["id"]
    client.patch(f"/tickets/{ticket_id}", json={"assignee_id": 3}, headers=agent)

    ticket = client.get(f"/tickets/{ticket_id}", headers=requester).json()
    assert ticket["requester_name"] == "Requester"
    assert ticket["assignee_name"] == "Agent"

    listed = client.get("/tickets", headers=requester).json()
    assert listed[0]["requester_name"] == "Requester"


def test_comments_include_the_author_name(client, requester, agent):
    ticket_id = create(client, requester).json()["id"]
    client.post(f"/tickets/{ticket_id}/comments", json={"body": "On it."}, headers=agent)

    comment = client.get(f"/tickets/{ticket_id}", headers=requester).json()["comments"][0]
    assert comment["author_name"] == "Agent"