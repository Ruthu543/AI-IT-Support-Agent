
from database.mongodb import insert_incident

sample_incident = {
    "incident_id": "AUTH_SERVICE_DOWN",
    "timestamp": "2026-11-24 15:30:00",
    "service": "AuthService",
    "host": "auth-server-01",
    "severity": "CRITICAL",
    "category": "Authentication",
    "message": "Authentication service is unavailable.",
    "status": "OPEN",
    "log_details": {
        "error_code": "AUTH_SERVICE_DOWN",
        "level": "CRITICAL"
    },
    "ai_investigation": None
}

print("\n========== DUPLICATE INCIDENT TEST ==========")

# First submission
print("\nFirst submission:")
result_1 = insert_incident(sample_incident)
print(result_1)

# Second submission of the same incident
print("\nSecond submission:")
result_2 = insert_incident(sample_incident)
print(result_2)
