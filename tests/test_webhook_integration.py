"""
Test: Webhook Integration Test
Validates that:
- The Flask /webhook endpoint receives GitHub-style payloads
- Event types are parsed correctly
- Domain events are created properly
- Rules run via the AnomalyEngine
- Correct anomaly counts are returned

Run with:
    python tests/test_webhook_integration.py
"""

import json
from app.server import app  # Uses the fully wired server


def test_push_event_suspicious():
    """
    A push at 15:00 should trigger the PushTimeRule anomaly.
    """
    client = app.test_client()

    payload = {
        "pusher": {"name": "alice"},
        "repository": {"full_name": "org/sample-repo"},
        "head_commit": {
            "timestamp": "2025-01-01T15:30:00Z"
        }
    }

    response = client.post(
        "/webhook",
        headers={"X-GitHub-Event": "push"},
        data=json.dumps(payload),
        content_type="application/json",
    )

    data = response.get_json()

    assert response.status_code == 200
    assert data["anomalies_found"] == 1


def test_team_event_suspicious():
    """
    Team name prefixed with 'hacker' should trigger HackerTeamRule.
    """
    client = app.test_client()

    payload = {
        "action": "created",
        "team": {"name": "hacker-group"}
    }

    response = client.post(
        "/webhook",
        headers={"X-GitHub-Event": "team"},
        data=json.dumps(payload),
        content_type="application/json",
    )

    data = response.get_json()

    assert response.status_code == 200
    assert data["anomalies_found"] == 1


def test_repo_created_and_deleted_quick():
    """
    Create a repo → delete it <10 minutes later → should trigger RepoLifetimeRule.
    """
    client = app.test_client()

    # Create repo
    repo_payload_create = {
        "action": "created",
        "repository": {"id": 777, "full_name": "org/temp-repo"}
    }

    # Delete repo shortly after
    repo_payload_delete = {
        "action": "deleted",
        "repository": {"id": 777, "full_name": "org/temp-repo"}
    }

    client.post(
        "/webhook",
        headers={"X-GitHub-Event": "repository"},
        data=json.dumps(repo_payload_create),
        content_type="application/json",
    )

    response = client.post(
        "/webhook",
        headers={"X-GitHub-Event": "repository"},
        data=json.dumps(repo_payload_delete),
        content_type="application/json",
    )

    data = response.get_json()

    assert response.status_code == 200
    assert data["anomalies_found"] == 1


def test_unknown_event_ignored():
    """
    Any event not mapped to a domain event should be gracefully ignored.
    """
    client = app.test_client()

    payload = {"dummy": "value"}

    response = client.post(
        "/webhook",
        headers={"X-GitHub-Event": "stars"},
        data=json.dumps(payload),
        content_type="application/json",
    )

    data = response.get_json()

    assert response.status_code == 200
    assert data["status"] == "ignored"

