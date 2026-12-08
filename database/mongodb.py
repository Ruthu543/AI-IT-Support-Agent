
import os
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from pymongo import MongoClient
from pymongo.errors import (
    ConnectionFailure,
    ServerSelectionTimeoutError
)
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("MONGODB_DATABASE", "it_support_db")
COLLECTION_NAME = os.getenv("MONGODB_COLLECTION", "incidents")

if not MONGODB_URI:
    raise ValueError("MONGODB_URI not found in .env file")

client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=10000
)

database = client[DATABASE_NAME]
incidents_collection = database[COLLECTION_NAME]


# Test MongoDB connection
def test_mongodb_connection():
    try:
        client.admin.command("ping")

        return {
            "status": "success",
            "message": "MongoDB Atlas connected successfully!",
            "database": DATABASE_NAME,
            "collection": COLLECTION_NAME
        }

    except (ConnectionFailure, ServerSelectionTimeoutError) as error:
        return {
            "status": "error",
            "message": str(error)
        }


# Insert a new incident or update an existing active incident
def insert_incident(incident_data: dict):
    try:
        now = datetime.now(timezone.utc)

        incident_id = incident_data.get("incident_id")
        host = incident_data.get("host")
        service = incident_data.get("service")

        if not incident_id or not host or not service:
            return {
                "status": "error",
                "message": "Incident ID, host, and service are required."
            }

        # Find an existing active incident
        existing_incident = incidents_collection.find_one({
            "incident_id": incident_id,
            "host": host,
            "service": service,
            "status": {"$in": ["OPEN", "INVESTIGATING"]}
        })

        if existing_incident:

            incidents_collection.update_one(
                {"_id": existing_incident["_id"]},
                {
                    "$set": {
                        "last_seen": now,
                        "severity": incident_data.get("severity"),
                        "message": incident_data.get("message"),
                        "log_details": incident_data.get("log_details"),
                        "ai_investigation": incident_data.get(
                            "ai_investigation"
                        )
                    },
                    "$inc": {
                        "occurrence_count": 1
                    }
                }
            )

            return {
                "status": "success",
                "action": "updated",
                "message": "Existing incident updated successfully!",
                "incident_id": incident_id,
                "document_id": str(existing_incident["_id"]),
                "current_status": existing_incident["status"],
                "occurrence_count": existing_incident.get(
                    "occurrence_count", 1
                ) + 1
            }

        # Insert a new incident
        
        incident_data["occurrence_count"] = 1
        incident_data["created_at"] = now
        incident_data["last_seen"] = now

        # Initialize human approval tracking
        incident_data["approval_status"] = "NOT_REQUESTED"
        incident_data["approval_requested_at"] = None
        incident_data["approval_responded_at"] = None
        incident_data["remediation_action"] = None

        result = incidents_collection.insert_one(incident_data)

        return {
            "status": "success",
            "action": "inserted",
            "message": "New incident saved successfully!",
            "inserted_id": str(result.inserted_id),
            "occurrence_count": 1
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }


# Update incident lifecycle status
def update_incident_status(
    document_id: str,
    new_status: str,
    resolution_notes: str = None
):
    try:
        allowed_transitions = {
            "OPEN": ["INVESTIGATING"],
            "INVESTIGATING": ["RESOLVED"]
        }

        new_status = new_status.upper().strip()

        if new_status not in ["OPEN", "INVESTIGATING", "RESOLVED"]:
            return {
                "status": "error",
                "message": "Invalid incident status."
            }

        # Validate MongoDB document ID
        try:
            object_id = ObjectId(document_id)
        except (InvalidId, TypeError):
            return {
                "status": "error",
                "message": "Invalid MongoDB document ID."
            }

        # Find existing incident
        incident = incidents_collection.find_one({
            "_id": object_id
        })

        if not incident:
            return {
                "status": "error",
                "message": "Incident not found."
            }

        current_status = incident.get("status", "OPEN")

        # Validate lifecycle transition
        if new_status not in allowed_transitions.get(
            current_status, []
        ):
            return {
                "status": "error",
                "message": (
                    f"Invalid status transition: "
                    f"{current_status} to {new_status}"
                ),
                "current_status": current_status
            }

        now = datetime.now(timezone.utc)

        update_fields = {
            "status": new_status,
            "updated_at": now
        }

        if new_status == "RESOLVED":
            update_fields["resolved_at"] = now
            update_fields["resolution_notes"] = (
                resolution_notes or "Resolution completed."
            )

        incidents_collection.update_one(
            {"_id": object_id},
            {
                "$set": update_fields
            }
        )

        return {
            "status": "success",
            "message": "Incident status updated successfully!",
            "document_id": document_id,
            "previous_status": current_status,
            "current_status": new_status
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }


# Retrieve an incident using its MongoDB document ID
def get_incident_by_id(document_id: str):
    try:
        # Validate MongoDB document ID
        try:
            object_id = ObjectId(document_id)
        except (InvalidId, TypeError):
            return {
                "status": "error",
                "message": "Invalid MongoDB document ID."
            }

        # Find incident
        incident = incidents_collection.find_one({
            "_id": object_id
        })

        if not incident:
            return {
                "status": "error",
                "message": "Incident not found."
            }

        # Convert ObjectId into string for JSON response
        incident["_id"] = str(incident["_id"])

        return {
            "status": "success",
            "incident": incident
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }




# Reserve an approval request to prevent duplicate emails
def claim_approval_request(
    document_id: str,
    remediation_action: str
):
    try:
        if not remediation_action or not remediation_action.strip():
            return {
                "status": "error",
                "message": "Remediation action is required."
            }

        try:
            object_id = ObjectId(document_id)
        except (InvalidId, TypeError):
            return {
                "status": "error",
                "message": "Invalid MongoDB document ID."
            }

        now = datetime.now(timezone.utc)

        result = incidents_collection.update_one(
            {
                "_id": object_id,
                "status": {"$in": ["OPEN", "INVESTIGATING"]},
                "$or": [
                    {"approval_status": "NOT_REQUESTED"},
                    {"approval_status": "REQUEST_FAILED"},
                    {"approval_status": {"$exists": False}}
                ]
            },
            {
                "$set": {
                    "approval_status": "PENDING",
                    "approval_requested_at": now,
                    "remediation_action": remediation_action.strip()
                }
            }
        )

        if result.modified_count == 1:
            return {
                "status": "success",
                "message": "Approval request reserved successfully.",
                "document_id": document_id,
                "approval_status": "PENDING"
            }

        return {
            "status": "skipped",
            "message": (
                "Approval request already pending, completed, "
                "or incident is not active."
            ),
            "document_id": document_id
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }


# Mark an approval request as failed when n8n cannot receive it
def mark_approval_request_failed(document_id: str):
    try:
        try:
            object_id = ObjectId(document_id)
        except (InvalidId, TypeError):
            return {
                "status": "error",
                "message": "Invalid MongoDB document ID."
            }

        result = incidents_collection.update_one(
            {
                "_id": object_id,
                "approval_status": "PENDING"
            },
            {
                "$set": {
                    "approval_status": "REQUEST_FAILED"
                }
            }
        )

        if result.modified_count == 1:
            return {
                "status": "success",
                "message": "Approval request marked as failed."
            }

        return {
            "status": "skipped",
            "message": "No pending approval request was found."
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }



# Update human approval decision
def update_incident_approval(
    document_id: str,
    approved: bool,
    responded_at=None
):
    try:
        try:
            object_id = ObjectId(document_id)
        except (InvalidId, TypeError):
            return {
                "status": "error",
                "message": "Invalid MongoDB document ID."
            }

        incident = incidents_collection.find_one({
            "_id": object_id
        })

        if not incident:
            return {
                "status": "error",
                "message": "Incident not found."
            }

        if incident.get("approval_status") != "PENDING":
            return {
                "status": "error",
                "message": "Incident does not have a pending approval."
            }

        approval_status = "APPROVED" if approved else "REJECTED"

        now = responded_at or datetime.now(timezone.utc)

        incidents_collection.update_one(
            {
                "_id": object_id,
                "approval_status": "PENDING"
            },
            {
                "$set": {
                    "approval_status": approval_status,
                    "approval_responded_at": now
                }
            }
        )

        return {
            "status": "success",
            "message": "Human approval decision saved successfully.",
            "document_id": document_id,
            "approval_status": approval_status
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }



def get_all_incidents(skip: int = 0, limit: int = 50):
    """
    Retrieve incident records with pagination.
    """
    try:
        total = incidents_collection.count_documents({})

        cursor = (
            incidents_collection
            .find({})
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )

        incidents = []

        for incident in cursor:
            incident["_id"] = str(incident["_id"])
            incidents.append(incident)

        return {
            "status": "success",
            "total": total,
            "returned": len(incidents),
            "skip": skip,
            "limit": limit,
            "incidents": incidents
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }

    


if __name__ == "__main__":
    result = test_mongodb_connection()

    print("\n========== MONGODB CONNECTION TEST ==========")
    print(result)
