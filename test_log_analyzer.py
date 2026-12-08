from src.log_analyzer import analyze_logs

LOG_FILE = "data/logs/sample_logs.txt"

logs = analyze_logs(LOG_FILE)

print("\n========== LOG ANALYSIS RESULTS ==========\n")

for log in logs:
    print(f"Service: {log.get('service', 'Unknown')}")
    print(f"Level: {log.get('level', 'Unknown')}")
    print(f"Error Code: {log.get('error_code', 'Unknown')}")
    print(f"Category: {log.get('category', 'Unknown')}")
    print(f"Severity: {log.get('severity', 'Unknown')}")
    print(f"Host: {log.get('host', 'Unknown')}")
    print(f"Is Incident: {log.get('is_incident', False)}")
    print("-" * 45)

incident_count = sum(
    1 for log in logs if log.get("is_incident", False)
)

print(f"\nTotal log entries: {len(logs)}")
print(f"Total incidents: {incident_count}")
