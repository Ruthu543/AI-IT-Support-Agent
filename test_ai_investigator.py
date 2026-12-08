from src.ai_investigator import investigate_incident


# Sample critical IT incident
sample_incident = {
    "timestamp": "2026-11-23 10:33:10",
    "level": "CRITICAL",
    "service": "AuthService",
    "error_code": "AUTH_SERVICE_DOWN",
    "message": "Authentication service is unavailable.",
    "category": "Authentication",
    "severity": "CRITICAL",
    "host": "auth-server-01",
    "is_incident": True
}


print("\n========== AI INCIDENT INVESTIGATION ==========\n")

result = investigate_incident(sample_incident)

if result["status"] == "success":

    print("Incident ID:", result["incident_id"])
    print("AI Model:", result["ai_model"])

    print("\n========== INVESTIGATION REPORT ==========\n")
    print(result["investigation_report"])

else:
    print("Investigation failed:", result["message"])
