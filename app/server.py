from flask import Flask, request, jsonify
from typing import Dict, Any, Tuple, Union

from app.github_event_parser import parse_github_event
from services.anomaly_engine import AnomalyEngine
from services.repo_state_store import RepoStateStore

from domain.rules.push_time_rule import PushTimeRule
from domain.rules.hacker_team_rule import HackerTeamRule
from domain.rules.repo_lifetime_rule import RepoLifetimeRule

from notifiers.console_notifier import ConsoleNotifier

app = Flask(__name__)

# Initialize application components
# This follows Dependency Injection pattern for easy testing and extensibility
# To add new rules, simply import and add to the list below
repo_store = RepoStateStore()
engine = AnomalyEngine([
    PushTimeRule(),
    HackerTeamRule(),
    RepoLifetimeRule(repo_store),
])

notifier = ConsoleNotifier()


@app.route("/", methods=["GET", "POST"])
def root() -> Tuple[Dict[str, Any], int]:
    """
    Root endpoint for health checks and webhook forwarding.
    
    GET: Returns service health status
    POST: Forwards GitHub webhooks to the webhook handler
          (for backwards compatibility with misconfigured webhook URLs)
    """
    if request.method == "GET":
        return jsonify({
            "status": "ok",
            "message": "GitHub Anomaly Detector is running",
            "webhook_endpoint": "/webhook"
        }), 200
    else:
        # POST to root - check if it's a GitHub webhook
        event_type = request.headers.get("X-GitHub-Event")
        if event_type:
            # Forward to webhook handler for backwards compatibility
            return webhook()
        else:
            # POST to root - non-GitHub webhook
            return jsonify({
                "status": "error",
                "message": "Webhook endpoint should be /webhook, not /",
                "received_at": "/",
                "expected_endpoint": "/webhook"
            }), 200


@app.route("/webhook", methods=["POST"])
def webhook() -> Tuple[Dict[str, Any], int]:
    """
    Main webhook endpoint for receiving GitHub events.
    
    This endpoint:
    1. Receives GitHub webhook POST requests
    2. Parses the payload into domain events
    3. Runs anomaly detection through all registered rules
    4. Notifies via registered notifiers if anomalies are found
    5. Returns a JSON response with the processing results
    
    Expected Headers:
        X-GitHub-Event: Type of GitHub event (push, team, repository, etc.)
        
    Returns:
        200 OK with status information
        400 Bad Request if payload is invalid
    """
    event_type = request.headers.get("X-GitHub-Event")
    payload = request.get_json(force=True, silent=True)

    print("\n=== Incoming GitHub Webhook ===")
    print("Event:", event_type)
    print("Payload keys:", list(payload.keys() if payload else []))

    # Validate request
    if not payload or not event_type:
        return jsonify({
            "status": "error",
            "message": "invalid payload - missing event type or payload data"
        }), 400

    # Parse into domain event
    event = parse_github_event(event_type, payload)

    if not event:
        print("Unsupported or ignored event:", event_type)
        return jsonify({
            "status": "ignored",
            "event_type": event_type,
            "message": "Event type is not supported or not actionable"
        }), 200

    # Run anomaly detection
    try:
        anomalies = engine.process_event(event)
    except Exception as e:
        # Log error in production, return error response
        print(f"Error processing event: {e}")
        return jsonify({
            "status": "error",
            "message": "Error processing event",
            "event_type": event_type
        }), 500

    # Notify about anomalies
    if anomalies:
        try:
            notifier.notify(anomalies)
        except Exception as e:
            print(f"Error notifying about anomalies: {e}")
            # Continue execution even if notification fails
    else:
        print("No anomalies detected for this event.")

    return jsonify({
        "status": "ok",
        "event_type": event_type,
        "anomalies_found": len(anomalies)
    }), 200
