
from database.mongodb import update_incident_status

# Use the existing OPEN incident document ID from MongoDB Atlas
DOCUMENT_ID = "6b0559d389793baf5f59f192"

print("\n========== INCIDENT LIFECYCLE TEST ==========")

# Test 1: OPEN -> INVESTIGATING
print("\nTest 1: OPEN -> INVESTIGATING")

result_1 = update_incident_status(
    document_id=DOCUMENT_ID,
    new_status="INVESTIGATING"
)

print(result_1)


# Test 2: INVESTIGATING -> RESOLVED
print("\nTest 2: INVESTIGATING -> RESOLVED")

result_2 = update_incident_status(
    document_id=DOCUMENT_ID,
    new_status="RESOLVED",
    resolution_notes="Authentication service restarted and availability verified."
)

print(result_2)


# Test 3: Invalid transition RESOLVED -> INVESTIGATING
print("\nTest 3: RESOLVED -> INVESTIGATING")

result_3 = update_incident_status(
    document_id=DOCUMENT_ID,
    new_status="INVESTIGATING"
)

print(result_3)
