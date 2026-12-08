
import os
import httpx

from dotenv import load_dotenv

load_dotenv()


# Existing incident notification webhook
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL")

# New human approval webhook
N8N_APPROVAL_WEBHOOK_URL = os.getenv(
    "N8N_APPROVAL_WEBHOOK_URL"
)


def send_incident_to_n8n(incident: dict):
    """
    Send an incident to the n8n incident notification workflow.
    """

    if not N8N_WEBHOOK_URL:
        return {
            "status": "error",
            "message": "N8N_WEBHOOK_URL not configured."
        }

    try:
        response = httpx.post(
            N8N_WEBHOOK_URL,
            json=incident,
            timeout=10.0
        )

        response.raise_for_status()

        return {
            "status": "success",
            "message": "Incident successfully sent to n8n.",
            "http_status": response.status_code
        }

    except httpx.TimeoutException:
        return {
            "status": "error",
            "message": "n8n webhook request timed out."
        }

    except httpx.HTTPStatusError as error:
        return {
            "status": "error",
            "message": f"n8n returned HTTP {error.response.status_code}.",
            "response": error.response.text[:500]
        }

    except httpx.RequestError as error:
        return {
            "status": "error",
            "message": f"Could not connect to n8n: {str(error)}"
        }


def send_approval_request_to_n8n(approval_request: dict):
    """
    Send an AI remediation recommendation to the
    n8n human approval workflow.
    """

    if not N8N_APPROVAL_WEBHOOK_URL:
        return {
            "status": "error",
            "message": "N8N_APPROVAL_WEBHOOK_URL not configured."
        }

    try:
        response = httpx.post(
            N8N_APPROVAL_WEBHOOK_URL,
            json=approval_request,
            timeout=10.0
        )

        response.raise_for_status()

        try:
            response_data = response.json()
        except ValueError:
            response_data = {}

        return {
            "status": "success",
            "message": "Approval request successfully sent to n8n.",
            "http_status": response.status_code,
            "response": response_data
        }

    except httpx.TimeoutException:
        return {
            "status": "error",
            "message": "n8n approval webhook request timed out."
        }

    except httpx.HTTPStatusError as error:
        return {
            "status": "error",
            "message": (
                f"n8n approval workflow returned "
                f"HTTP {error.response.status_code}."
            ),
            "response": error.response.text[:500]
        }

    except httpx.RequestError as error:
        return {
            "status": "error",
            "message": (
                f"Could not connect to n8n approval workflow: {str(error)}"
            )
        }
