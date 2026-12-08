import os
import secrets
from datetime import datetime
from typing import List, Literal, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Header, Query
from pydantic import BaseModel, Field

from src.log_analyzer import parse_log_line
from src.ai_investigator import investigate_incident

from src.n8n_client import (
    send_incident_to_n8n,
    send_approval_request_to_n8n
)

from database.mongodb import (
    insert_incident,
    update_incident_status,
    get_incident_by_id,
    get_all_incidents,
    claim_approval_request,
    mark_approval_request_failed,
    update_incident_approval
)


# Load environment variables
load_dotenv()

APPROVAL_CALLBACK_TOKEN = os.getenv(
    "N8N_APPROVAL_CALLBACK_TOKEN"
)


# Initialize FastAPI application
app = FastAPI(
    title="AI IT Support Agent",
    description="AI-powered IT Incident Management System",
    version="1.0.0"
)


# Request model
class LogRequest(BaseModel):
    logs: List[str] = Field(min_length=1)
    include_ai_analysis: bool = False


# Incident status update request model
class IncidentStatusRequest(BaseModel):
    status: Literal["INVESTIGATING", "RESOLVED"]
    resolution_notes: Optional[str] = None


# Human approval callback request model
class ApprovalCallbackRequest(BaseModel):
    document_id: str
    approved: bool
    responded_at: Optional[datetime] = None


# Home endpoint
@app.get("/")
def home():
    return {
        "project": "AI IT Support Agent",
        "message": "Application is running successfully!",
        "status": "success"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Receive human approval decision from n8n
@app.post("/approval-callback")
def approval_callback(
    request: ApprovalCallbackRequest,
    approval_token: Optional[str] = Header(
        default=None,
        alias="X-Approval-Token"
    )
):

    # Check whether the callback token is configured
    if not APPROVAL_CALLBACK_TOKEN:
        raise HTTPException(
            status_code=500,
            detail="Approval callback token is not configured."
        )

    # Validate callback token securely
    if (
        not approval_token
        or not secrets.compare_digest(
            approval_token,
            APPROVAL_CALLBACK_TOKEN
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing approval callback token."
        )

    # Update human approval decision in MongoDB
    result = update_incident_approval(
        document_id=request.document_id,
        approved=request.approved,
        responded_at=request.responded_at
    )

    if result.get("status") == "error":

        if result.get("message") == "Incident not found.":
            raise HTTPException(
                status_code=404,
                detail=result["message"]
            )

        if result.get("message") == "Invalid MongoDB document ID.":
            raise HTTPException(
                status_code=400,
                detail=result["message"]
            )

        raise HTTPException(
            status_code=409,
            detail=result["message"]
        )

    return result


@app.get("/incidents")
def list_incidents(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100)
):
    result = get_all_incidents(skip=skip, limit=limit)

    if result.get("status") == "error":
        raise HTTPException(
            status_code=500,
            detail=result.get("message", "Unable to retrieve incidents.")
        )

    return result



# Retrieve incident details by MongoDB document ID
@app.get("/incidents/{document_id}")
def get_incident(document_id: str):

    result = get_incident_by_id(document_id)

    if result["status"] == "error":

        if result["message"] == "Incident not found.":
            raise HTTPException(
                status_code=404,
                detail=result["message"]
            )

        if result["message"] == "Invalid MongoDB document ID.":
            raise HTTPException(
                status_code=400,
                detail=result["message"]
            )

        raise HTTPException(
            status_code=500,
            detail=result["message"]
        )

    return result


# Update incident lifecycle status
@app.patch("/incidents/{document_id}/status")
def change_incident_status(
    document_id: str,
    request: IncidentStatusRequest
):

    result = update_incident_status(
        document_id=document_id,
        new_status=request.status,
        resolution_notes=request.resolution_notes
    )

    if result["status"] == "error":

        if result["message"] == "Incident not found.":
            raise HTTPException(
                status_code=404,
                detail=result["message"]
            )

        if result["message"] == "Invalid MongoDB document ID.":
            raise HTTPException(
                status_code=400,
                detail=result["message"]
            )

        if result["message"].startswith("Invalid status transition"):
            raise HTTPException(
                status_code=409,
                detail=result["message"]
            )

        raise HTTPException(
            status_code=500,
            detail=result["message"]
        )

    return result


# Log analysis and AI investigation endpoint
@app.post("/analyze-logs")
def analyze_logs_api(request: LogRequest):

    results = []

    # Step 1: Parse incoming logs
    for line_number, line in enumerate(request.logs, start=1):

        parsed_log = parse_log_line(line)

        if parsed_log is not None:
            parsed_log["line_number"] = line_number
            results.append(parsed_log)

    # Step 2: Identify incidents
    incidents = [
        log for log in results
        if log.get("is_incident", False)
    ]

    # Step 3: Count incidents by severity
    severity_summary = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    for incident in incidents:
        severity = incident.get("severity", "LOW")

        if severity in severity_summary:
            severity_summary[severity] += 1

    # Step 4: Perform AI investigation when requested
    ai_investigations = []

    if request.include_ai_analysis:

        for incident in incidents:

            try:
                investigation = investigate_incident(incident)

            except Exception as error:
                investigation = {
                    "status": "error",
                    "message": str(error)
                }

            ai_investigations.append({
                "line_number": incident["line_number"],
                "incident_id": incident["error_code"],
                "investigation": investigation
            })

    # Step 5: Map AI investigation results to incidents
    investigation_map = {
        item["line_number"]: item["investigation"]
        for item in ai_investigations
    }

    # Step 6: Save incidents, send notifications and request approvals
    saved_incidents = []

    for incident in incidents:

        investigation = investigation_map.get(
            incident["line_number"]
        )

        incident_document = {
            "incident_id": incident["error_code"],
            "timestamp": incident["timestamp"],
            "service": incident["service"],
            "host": incident["host"],
            "severity": incident["severity"],
            "category": incident["category"],
            "message": incident["message"],
            "status": "OPEN",
            "log_details": incident,
            "ai_investigation": investigation
        }

        # Save or update incident in MongoDB
        save_result = insert_incident(incident_document)

        n8n_result = {
            "status": "skipped",
            "message": "Incident was not saved in MongoDB."
        }

        approval_result = {
            "status": "skipped",
            "message": "Approval request conditions were not met."
        }

        if save_result.get("status") == "success":

            document_id = (
                save_result.get("document_id")
                or save_result.get("inserted_id")
            )

            # Prepare normal incident notification
            n8n_payload = {
                "document_id": document_id,
                "incident_id": incident["error_code"],
                "timestamp": incident["timestamp"],
                "service": incident["service"],
                "host": incident["host"],
                "severity": incident["severity"],
                "category": incident["category"],
                "message": incident["message"],
                "status": save_result.get("current_status", "OPEN"),
                "occurrence_count": save_result.get("occurrence_count", 1),
                "ai_investigation": investigation
            }

            # Send existing incident notification
            n8n_result = send_incident_to_n8n(n8n_payload)

            # Step 7: Check human approval eligibility
            eligible_severities = ["CRITICAL", "HIGH"]

            if (
                incident["severity"] in eligible_severities
                and investigation is not None
                and investigation.get("status") == "success"
            ):

                remediation_action = investigation.get(
                    "remediation_action"
                )

                if (
                    isinstance(remediation_action, str)
                    and remediation_action.strip()
                ):

                    # Reserve approval request in MongoDB
                    claim_result = claim_approval_request(
                        document_id=document_id,
                        remediation_action=remediation_action
                    )

                    if claim_result.get("status") == "success":

                        # Prepare human approval request
                        approval_payload = {
                            "document_id": document_id,
                            "incident_id": incident["error_code"],
                            "timestamp": incident["timestamp"],
                            "service": incident["service"],
                            "host": incident["host"],
                            "severity": incident["severity"],
                            "message": incident["message"],
                            "remediation_action": remediation_action,
                            "requested_by": "AI IT Support Agent"
                        }

                        # Send approval request to n8n
                        approval_result = send_approval_request_to_n8n(
                            approval_payload
                        )

                        # Mark request as failed if n8n rejects the request
                        if approval_result.get("status") != "success":

                            mark_result = mark_approval_request_failed(
                                document_id
                            )

                            approval_result["mongodb_update"] = mark_result

                    else:
                        approval_result = claim_result

                else:
                    approval_result = {
                        "status": "skipped",
                        "message": "AI remediation recommendation is missing."
                    }

            elif incident["severity"] not in eligible_severities:
                approval_result = {
                    "status": "skipped",
                    "message": (
                        "Human approval is required only for "
                        "CRITICAL and HIGH incidents."
                    )
                }

            elif not request.include_ai_analysis:
                approval_result = {
                    "status": "skipped",
                    "message": "AI analysis was not enabled."
                }

            else:
                approval_result = {
                    "status": "skipped",
                    "message": "AI investigation was unsuccessful."
                }

        saved_incidents.append({
            "incident_id": incident["error_code"],
            "line_number": incident["line_number"],
            "database_result": save_result,
            "n8n_result": n8n_result,
            "approval_result": approval_result
        })

    # Step 8: Count successful and failed AI investigations
    ai_success_count = sum(
        1 for item in ai_investigations
        if item["investigation"].get("status") == "success"
    )

    ai_failure_count = sum(
        1 for item in ai_investigations
        if item["investigation"].get("status") == "error"
    )

    # Step 9: Count MongoDB operations
    mongodb_success_count = sum(
        1 for item in saved_incidents
        if item["database_result"].get("status") == "success"
    )

    mongodb_failure_count = (
        len(saved_incidents) - mongodb_success_count
    )

    inserted_count = sum(
        1 for item in saved_incidents
        if item["database_result"].get("action") == "inserted"
    )

    updated_count = sum(
        1 for item in saved_incidents
        if item["database_result"].get("action") == "updated"
    )

    # Step 10: Count normal n8n webhook operations
    n8n_success_count = sum(
        1 for item in saved_incidents
        if item["n8n_result"].get("status") == "success"
    )

    n8n_failure_count = sum(
        1 for item in saved_incidents
        if item["n8n_result"].get("status") == "error"
    )

    n8n_skipped_count = sum(
        1 for item in saved_incidents
        if item["n8n_result"].get("status") == "skipped"
    )

    # Step 11: Count approval request operations
    approval_success_count = sum(
        1 for item in saved_incidents
        if item["approval_result"].get("status") == "success"
    )

    approval_failure_count = sum(
        1 for item in saved_incidents
        if item["approval_result"].get("status") == "error"
    )

    approval_skipped_count = sum(
        1 for item in saved_incidents
        if item["approval_result"].get("status") == "skipped"
    )

    approval_duplicate_count = sum(
        1 for item in saved_incidents
        if (
            item["approval_result"].get("status") == "skipped"
            and "already pending" in item["approval_result"].get(
                "message", ""
            ).lower()
        )
    )

    # Step 12: Determine overall API status
    has_ai_failure = (
        request.include_ai_analysis and ai_failure_count > 0
    )

    has_mongodb_failure = mongodb_failure_count > 0
    has_n8n_failure = n8n_failure_count > 0
    has_approval_failure = approval_failure_count > 0

    api_status = (
        "partial_success"
        if (
            has_ai_failure
            or has_mongodb_failure
            or has_n8n_failure
            or has_approval_failure
        )
        else "success"
    )

    # Step 13: Return complete analysis
    return {
        "status": api_status,

        "total_logs": len(results),
        "total_incidents": len(incidents),
        "severity_summary": severity_summary,

        # AI investigation results
        "ai_analysis_enabled": request.include_ai_analysis,
        "ai_success_count": ai_success_count,
        "ai_failure_count": ai_failure_count,
        "ai_investigations": ai_investigations,

        # MongoDB storage results
        "mongodb_storage_enabled": True,
        "mongodb_success_count": mongodb_success_count,
        "mongodb_failure_count": mongodb_failure_count,
        "new_incidents_inserted": inserted_count,
        "existing_incidents_updated": updated_count,
        "mongodb_saved_incidents": saved_incidents,

        # Existing n8n incident notification results
        "n8n_integration_enabled": True,
        "n8n_success_count": n8n_success_count,
        "n8n_failure_count": n8n_failure_count,
        "n8n_skipped_count": n8n_skipped_count,

        # Human approval results
        "human_approval_enabled": True,
        "approval_success_count": approval_success_count,
        "approval_failure_count": approval_failure_count,
        "approval_skipped_count": approval_skipped_count,
        "approval_duplicate_count": approval_duplicate_count,

        # Detailed log information
        "incidents": incidents,
        "all_logs": results
    }
