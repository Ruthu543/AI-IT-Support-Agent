from src.ai_investigator import investigate_incident


test_incident = {
    "timestamp": "2026-11-24 10:30:00",
    "level": "CRITICAL",
    "service": "AuthService",
    "error_code": "AUTH_SERVICE_DOWN",
    "message": "Authentication service is unavailable. Host=auth-server-01",
    "category": "Authentication",
    "severity": "CRITICAL",
    "host": "auth-server-01",
    "is_incident": True
}


print("\n========== RAG INVESTIGATION TEST ==========")

result = investigate_incident(test_incident)

print("\nStatus:", result["status"])

if result["status"] == "success":

    print("Incident ID:", result["incident_id"])
    print("AI Model:", result["ai_model"])
    print("RAG Enabled:", result["rag_enabled"])

    print(
        "Retrieved Chunks:",
        result["retrieved_chunks_count"]
    )

    print("\nRetrieved Sources:")

    for source in result["retrieved_sources"]:
        print(source)

    print("\n========== AI INVESTIGATION REPORT ==========")
    print(result["investigation_report"])

else:
    print("Error:", result["message"])
