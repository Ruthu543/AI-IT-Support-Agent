
import re
from pathlib import Path


# Match both supported log formats:
# [Service] ERROR_CODE: HIGH_CPU_USAGE CPU utilization exceeded
# [Service] HIGH_CPU_USAGE: CPU utilization exceeded

LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+"
    r"(?P<level>INFO|WARNING|ERROR|CRITICAL)\s+"
    r"\[(?P<service>[^\]]+)\]\s+"
    r"(?:ERROR_CODE:\s*)?"
    r"(?P<error_code>[A-Z0-9_]+)"
    r"(?::\s*|\s+)"
    r"(?P<message>.*)$"
)


# Convert log levels into incident priorities

SEVERITY_MAP = {
    "CRITICAL": "CRITICAL",
    "ERROR": "HIGH",
    "WARNING": "MEDIUM",
    "INFO": "LOW"
}


# Classify incidents based on their error codes

CATEGORY_MAP = {
    "DB_CONNECTION_TIMEOUT": "Database",
    "HIGH_CPU_USAGE": "Server",
    "CONNECTION_REFUSED": "Network",
    "AUTH_SERVICE_DOWN": "Authentication",
    "INTERNAL_SERVER_ERROR": "Application",
    "EMAIL_SENT": "Notification"
}


def parse_log_line(line: str):
    """Parse one log entry into a structured dictionary."""

    line = line.strip()

    if not line:
        return None

    match = LOG_PATTERN.match(line)

    if not match:
        return {
            "raw_log": line,
            "parse_error": "Invalid log format"
        }

    log_data = match.groupdict()

    # Extract metadata such as host=app-server-01

    metadata = {}
    message = log_data["message"]

    for key, value in re.findall(r"(\w+)=([^\s]+)", message):
        metadata[key.lower()] = value

    log_level = log_data["level"]
    error_code = log_data["error_code"]

    return {
        "timestamp": log_data["timestamp"],
        "level": log_level,
        "service": log_data["service"],
        "error_code": error_code,
        "message": message,
        "category": CATEGORY_MAP.get(error_code, "Other"),
        "severity": SEVERITY_MAP.get(log_level, "UNKNOWN"),
        "host": metadata.get("host", "Unknown"),

        # Include all four severity levels in the alert pipeline.
        # INFO logs are treated as LOW-severity events.

        "is_incident": log_level in [
            "INFO",
            "WARNING",
            "ERROR",
            "CRITICAL"
        ]
    }


def analyze_logs(file_path: str):
    """Read a log file and return structured analysis results."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Log file not found: {file_path}"
        )

    results = []

    with path.open("r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            parsed_log = parse_log_line(line)

            if parsed_log is not None:
                parsed_log["line_number"] = line_number
                results.append(parsed_log)

    return results
