
from database.mongodb import get_incident_by_id

DOCUMENT_ID = "6b0559d389793baf5f59f192"

print("\n========== GET INCIDENT TEST ==========")

result = get_incident_by_id(DOCUMENT_ID)

print(result)
