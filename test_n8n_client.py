
from src.n8n_client import send_incident_to_n8n

test_incident = {
    "incident_id": "AUTH_SERVICE_DOWN",
    "severity": "CRITICAL",
    "service": "AuthService",
    "host": "auth-server-01",
    "message": "Authentication service is unavailable.",
    "status": "OPEN"
}

result = send_incident_to_n8n(test_incident)

print("\n========== N8N INTEGRATION TEST ==========")
print(result)
