
from database.mongodb import insert_incident

sample_incident = {
    "incident_id": "AUTH_SERVICE_DOWN",
    "timestamp": "2026-11-24 10:30:00",
    "service": "AuthService",
    "host": "auth-server-01",
    "severity": "CRITICAL",
    "category": "Authentication",
    "message": "Authentication service is unavailable.",
    "status": "OPEN"
}

result = insert_incident(sample_incident)

print("\n========== MONGODB INSERT TEST ==========")
print(result)
