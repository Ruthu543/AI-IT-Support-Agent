import streamlit as st
import requests
from html import escape


# ==================================================
# CONFIGURATION
# ==================================================

API_BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="AI IT Support Agent",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# API CONNECTION
# ==================================================

def fetch_incidents():
    """Fetch incident records from FastAPI."""

    try:
        response = requests.get(
            f"{API_BASE_URL}/incidents",
            params={"skip": 0, "limit": 100},
            timeout=15
        )

        response.raise_for_status()

        return response.json(), None

    except requests.exceptions.ConnectionError:
        return None, (
            "Cannot connect to FastAPI. "
            "Make sure the backend is running."
        )

    except requests.exceptions.Timeout:
        return None, "The FastAPI request timed out."

    except requests.exceptions.RequestException as error:
        return None, f"API request failed: {error}"


# ==================================================
# PAGE STYLE
# ==================================================

st.markdown("""
<style>

    .stApp {
        background-color: #f5f7fb;
    }

    [data-testid="stSidebar"] {
        background-color: #111827;
    }

    [data-testid="stSidebar"] * {
        color: #ffffff;
    }

    [data-testid="stMain"] {
        color: #111827 !important;
    }

    [data-testid="stMain"] h1,
    [data-testid="stMain"] h2,
    [data-testid="stMain"] h3,
    [data-testid="stMain"] h4,
    [data-testid="stMain"] p,
    [data-testid="stMain"] label,
    [data-testid="stMain"] .stMarkdown,
    [data-testid="stMain"] [data-testid="stWidgetLabel"] {
        color: #111827 !important;
    }

    /* Keep Streamlit status messages readable in the light theme. */
    [data-testid="stAlert"],
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] div,
    [data-testid="stAlert"] span {
        color: #111827 !important;
    }

    [data-testid="stAlert"] a {
        color: #1d4ed8 !important;
    }

    /* Ensure form controls and dropdown text remain readable. */
    [data-testid="stMain"] [data-baseweb="select"] *,
    [data-testid="stMain"] [data-baseweb="input"] *,
    [data-testid="stMain"] [data-baseweb="textarea"] * {
        color: #111827 !important;
    }

    [data-testid="stMain"] textarea,
    [data-testid="stMain"] input {
        color: #111827 !important;
        background-color: #ffffff !important;
    }

    [data-testid="stMain"] textarea::placeholder {
        color: #64748b !important;
        opacity: 1;
    }

    .main-title {
        font-size: 32px;
        font-weight: 750;
        color: #111827;
    }

    .subtitle {
        color: #64748b;
        font-size: 14px;
    }

    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }

    .metric-label {
        color: #64748b;
        font-size: 14px;
    }

    .metric-value {
        font-size: 30px;
        font-weight: 700;
        color: #111827;
    }

    .section-title {
        font-size: 20px;
        font-weight: 650;
        color: #111827;
    }

</style>
""", unsafe_allow_html=True)


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.title("🛡️ AI IT Support")
    st.caption("Incident Management Platform")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Log Analyzer",
            "Incident Management",
            "AI Investigation",
            "Approval Tracking"
        ]
    )

    st.divider()

    st.caption("AI IT Support Agent")
    st.caption("Version 1.0.0")


# ==================================================
# DASHBOARD
# ==================================================

if page == "Dashboard":

    st.markdown(
        '<div class="main-title">Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Monitor and manage your IT incidents in one place.'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    if st.button("🔄 Refresh Dashboard"):
        st.rerun()

    with st.spinner("Loading incident data..."):
        result, error = fetch_incidents()

    if error:
        st.error(error)
        st.info("Start FastAPI and refresh the dashboard.")
        st.stop()

    if not isinstance(result, dict):
        st.error("Unexpected response received from FastAPI.")
        st.stop()

    incidents = result.get("incidents", [])

    # ---------------- METRIC CALCULATIONS ----------------

    total_incidents = result.get("total", len(incidents))

    severity_counts = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    approval_counts = {
        "PENDING": 0,
        "APPROVED": 0,
        "REJECTED": 0
    }

    status_counts = {}

    for incident in incidents:

        severity = str(
            incident.get("severity", "UNKNOWN")
        ).upper()

        if severity in severity_counts:
            severity_counts[severity] += 1

        approval = str(
            incident.get("approval_status", "NOT_REQUESTED")
        ).upper()

        if approval in approval_counts:
            approval_counts[approval] += 1

        status = str(
            incident.get("status", "UNKNOWN")
        ).upper()

        status_counts[status] = (
            status_counts.get(status, 0) + 1
        )

    # ---------------- METRIC CARDS ----------------

    col1, col2, col3, col4, col5 = st.columns(5)

    metrics = [
        ("Total Incidents", total_incidents, "📋"),
        ("Critical", severity_counts["CRITICAL"], "🔴"),
        ("High", severity_counts["HIGH"], "🟠"),
        ("Medium", severity_counts["MEDIUM"], "🟡"),
        ("Low", severity_counts["LOW"], "🟢")
    ]

    for column, (label, value, emoji) in zip(
        [col1, col2, col3, col4, col5],
        metrics
    ):

        with column:

            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">
                        {emoji} {label}
                    </div>
                    <div class="metric-value">
                        {value}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")
    st.divider()

    # ---------------- INCIDENT OVERVIEW ----------------

    left, right = st.columns([1.3, 1])

    with left:

        st.markdown(
            '<div class="section-title">Incident Overview</div>',
            unsafe_allow_html=True
        )

        if status_counts:
            st.bar_chart(status_counts)
        else:
            st.info("No incident records available.")

    # ---------------- APPROVAL OVERVIEW ----------------

    with right:

        st.markdown(
            '<div class="section-title">Approval Overview</div>',
            unsafe_allow_html=True
        )

        approval_data = {
            "Approval Status": list(approval_counts.keys()),
            "Count": list(approval_counts.values())
        }

        st.dataframe(
            approval_data,
            hide_index=True,
            use_container_width=True
        )

    st.divider()

    # ---------------- RECENT INCIDENTS ----------------

    st.markdown(
        '<div class="section-title">Recent Incidents</div>',
        unsafe_allow_html=True
    )

    if incidents:

        recent_incidents = []

        for incident in incidents[:10]:

            recent_incidents.append({
                "Incident ID": incident.get("incident_id", "N/A"),
                "Service": incident.get("service", "N/A"),
                "Host": incident.get("host", "N/A"),
                "Severity": incident.get("severity", "N/A"),
                "Status": incident.get("status", "N/A"),
                "Approval": incident.get("approval_status", "N/A")
            })

        st.dataframe(
            recent_incidents,
            hide_index=True,
            use_container_width=True
        )

        st.caption(
            f"Showing {len(recent_incidents)} recent records "
            f"from {total_incidents} total incidents."
        )

    else:
        st.info("No incidents have been recorded yet.")


# ==================================================
# LOG ANALYZER
# ==================================================

elif page == "Log Analyzer":

    st.title("📄 Log Analyzer")

    st.caption(
        "Submit IT system logs to detect incidents "
        "and investigate potential root causes."
    )

    st.divider()

    st.subheader("Submit System Logs")

    log_input = st.text_area(
        "Paste your log entries (one log per line)",
        height=250,
        placeholder="Paste your application or server logs here..."
    )

    include_ai_analysis = st.checkbox(
        "Enable AI Investigation",
        value=False,
        help=(
            "Uses Gemini AI and Pinecone RAG "
            "to investigate detected incidents."
        )
    )

    if st.button("🔍 Analyze Logs", type="primary"):

        logs = [
            line.strip()
            for line in log_input.splitlines()
            if line.strip()
        ]

        if not logs:
            st.warning("Please enter at least one log entry.")

        else:

            payload = {
                "logs": logs,
                "include_ai_analysis": include_ai_analysis
            }

            try:

                with st.spinner("Analyzing logs... Please wait."):

                    response = requests.post(
                        f"{API_BASE_URL}/analyze-logs",
                        json=payload,
                        timeout=180
                    )

                if response.ok:

                    result = response.json()

                    st.markdown(
                        """
                        <div style="
                            background-color: #064E3B;
                            color: #FFFFFF !important;
                            padding: 15px;
                            border-radius: 10px;
                            font-weight: 600;
                            margin-bottom: 20px;
                        ">
                            ✓ Log analysis completed successfully!
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    st.subheader("Analysis Results")
                    st.json(result)

                else:

                    st.error(
                        f"API Error: HTTP {response.status_code}"
                    )
                    st.code(response.text)

            except requests.exceptions.ConnectionError:

                st.error(
                    "Cannot connect to FastAPI. "
                    "Please ensure the backend is running."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "The analysis request timed out. "
                    "Please check the backend."
                )

            except requests.exceptions.RequestException as error:

                st.error(f"Request failed: {error}")


# ==================================================
# INCIDENT MANAGEMENT
# ==================================================

elif page == "Incident Management":

    st.title("📋 Incident Management")

    st.write(
        "View incident history, inspect incident details, "
        "and update incident status."
    )

    # Fetch incidents from FastAPI

    with st.spinner("Loading incidents..."):
        incidents_data, error = fetch_incidents()

    if error:

        st.error(error)

    elif not isinstance(incidents_data, dict):

        st.error("Unexpected response received from FastAPI.")

    elif incidents_data.get("status") != "success":

        st.error(
            incidents_data.get(
                "message",
                "Unable to retrieve incidents."
            )
        )

    else:

        incidents = incidents_data.get("incidents", [])

        if incidents:

            # ---------------- INCIDENT HISTORY ----------------

            st.subheader("Incident History")

            incident_rows = []

            for incident in incidents:

                incident_rows.append({
                    "Incident ID": incident.get("incident_id", "N/A"),
                    "Service": incident.get("service", "N/A"),
                    "Host": incident.get("host", "N/A"),
                    "Severity": incident.get("severity", "N/A"),
                    "Status": incident.get("status", "N/A"),
                    "Occurrences": incident.get("occurrence_count", 1),
                    "Timestamp": incident.get("timestamp", "N/A")
                })

            st.dataframe(
                incident_rows,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            # ---------------- INCIDENT SELECTION ----------------

            st.subheader("Update Incident Status")

            incident_options = {}

            for index, incident in enumerate(incidents):

                document_id = incident.get(
                    "_id",
                    incident.get("document_id")
                )

                if not document_id:
                    continue

                label = (
                    f"{incident.get('incident_id', 'N/A')} | "
                    f"{incident.get('host', 'N/A')} | "
                    f"{incident.get('status', 'N/A')} | "
                    f"Record {index + 1}"
                )

                incident_options[label] = (
                    str(document_id),
                    incident
                )

            if incident_options:

                selected_label = st.selectbox(
                    "Select an incident",
                    options=list(incident_options.keys())
                )

                selected_document_id, selected_incident = (
                    incident_options[selected_label]
                )

                st.divider()

                # ---------------- INCIDENT DETAILS ----------------

                st.subheader("Selected Incident Details")

                st.json({
                    "document_id": selected_document_id,
                    "incident_id": selected_incident.get("incident_id"),
                    "service": selected_incident.get("service"),
                    "host": selected_incident.get("host"),
                    "severity": selected_incident.get("severity"),
                    "status": selected_incident.get("status"),
                    "message": selected_incident.get("message"),
                    "occurrence_count": selected_incident.get(
                        "occurrence_count"
                    )
                })

                current_status = str(
                    selected_incident.get("status", "OPEN")
                ).upper()

                # ---------------- STATUS UPDATE ----------------

                if current_status == "RESOLVED":

                    st.markdown(
                        """
                        <div style="
                            background-color: #164B35;
                            color: #FFFFFF;
                            padding: 12px 16px;
                            border-radius: 8px;
                            border: 1px solid #238653;
                            font-weight: 600;
                        ">
                            ✓ This incident is already resolved.
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                else:

                    if current_status == "INVESTIGATING":
                        status_options = ["RESOLVED"]
                    else:
                        status_options = [
                            "INVESTIGATING",
                            "RESOLVED"
                        ]

                    new_status = st.selectbox(
                        "Choose new status",
                        options=status_options
                    )

                    resolution_notes = ""

                    if new_status == "RESOLVED":

                        resolution_notes = st.text_area(
                            "Resolution Notes",
                            placeholder=(
                                "Describe how this incident was resolved..."
                            )
                        )

                    if st.button(
                        "Update Incident Status",
                        type="primary"
                    ):

                        if (
                            new_status == "RESOLVED"
                            and not resolution_notes.strip()
                        ):

                            st.markdown(
                                """
                                <div style="
                                    background-color: #854D0E;
                                    color: #FFFFFF !important;
                                    padding: 15px;
                                    border-radius: 10px;
                                    font-weight: 600;
                                    margin-top: 15px;
                                ">
                                    ⚠ Please enter resolution notes before resolving the incident.
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                        else:

                            try:

                                response = requests.patch(
                                    f"{API_BASE_URL}/incidents/"
                                    f"{selected_document_id}/status",
                                    json={
                                        "status": new_status,
                                        "resolution_notes": (
                                            resolution_notes or None
                                        )
                                    },
                                    timeout=15
                                )

                                if response.status_code == 200:

                                    st.success(
                                        f"Incident status updated to "
                                        f"{new_status} successfully!"
                                    )
                                    st.rerun()

                                else:

                                    st.error(
                                        "Failed to update incident: "
                                        f"{response.text}"
                                    )

                            except requests.exceptions.RequestException as error:

                                st.error(
                                    f"API connection error: {error}"
                                )

            else:

                st.warning(
                    "Incident records were returned without document IDs. "
                    "Please check the FastAPI /incidents response."
                )

        else:

            st.info("No incidents found in the database.")


# ==================================================
# AI INVESTIGATION
# ==================================================

elif page == "AI Investigation":

    st.title("AI Investigation")

    st.markdown(
        "Explore AI-generated root cause analysis, "
        "technical evidence, troubleshooting steps, "
        "and RAG knowledge sources."
    )

    st.divider()

    # Step 1: Fetch incident history

    incidents_data, error = fetch_incidents()

    if error:

        st.error(error)

    elif incidents_data and incidents_data.get("status") == "success":

        incidents = incidents_data.get("incidents", [])

        # Prepare incidents with valid document IDs

        incident_options = {}

        for incident in incidents:

            document_id = str(
                incident.get("_id")
                or incident.get("document_id")
                or ""
            )

            if document_id:

                label = (
                    f"{incident.get('incident_id', 'Unknown')} | "
                    f"{incident.get('host', 'Unknown host')} | "
                    f"{incident.get('severity', 'Unknown')} | "
                    f"{incident.get('status', 'Unknown')}"
                )

                incident_options[document_id] = label

        if not incident_options:

            st.warning("No incidents with valid document IDs were found.")

        else:

            # Step 2: Select an incident

            st.subheader("Select an Incident")

            selected_document_id = st.selectbox(
                "Choose an incident to investigate",
                options=list(incident_options.keys()),
                format_func=lambda document_id: (
                    incident_options[document_id]
                ),
                key="ai_investigation_incident"
            )

            # Step 3: Retrieve complete incident details

            if selected_document_id:

                try:

                    response = requests.get(
                        f"{API_BASE_URL}/incidents/"
                        f"{selected_document_id}",
                        timeout=15
                    )

                    response.raise_for_status()

                    result = response.json()

                    if result.get("status") != "success":

                        st.error(
                            result.get(
                                "message",
                                "Unable to retrieve incident details."
                            )
                        )

                    else:

                        incident = result.get("incident", {})

                        investigation = incident.get(
                            "ai_investigation"
                        )

                        st.divider()
                        st.subheader("Incident Overview")

                        col1, col2, col3, col4 = st.columns(4)

                        with col1:
                            st.metric(
                                "Incident ID",
                                incident.get("incident_id", "N/A")
                            )

                        with col2:
                            st.metric(
                                "Severity",
                                incident.get("severity", "N/A")
                            )

                        with col3:
                            st.metric(
                                "Status",
                                incident.get("status", "N/A")
                            )

                        with col4:
                            st.metric(
                                "Occurrences",
                                incident.get("occurrence_count", 1)
                            )

                        st.write(
                            f"**Service:** "
                            f"{incident.get('service', 'N/A')}"
                        )

                        st.write(
                            f"**Host:** "
                            f"{incident.get('host', 'N/A')}"
                        )

                        st.write(
                            f"**Message:** "
                            f"{incident.get('message', 'N/A')}"
                        )

                        st.divider()
                        st.subheader("AI Investigation Report")

                        if not investigation:

                            st.warning(
                                "No AI investigation report is saved "
                                "for this incident. Enable AI Investigation "
                                "when analyzing logs to generate a report."
                            )

                        elif investigation.get("status") != "success":

                            st.error(
                                "AI investigation was unsuccessful."
                            )
                            st.json(investigation)

                        else:

                            # AI model and RAG information

                            col1, col2, col3 = st.columns(3)

                            with col1:
                                st.metric(
                                    "AI Model",
                                    investigation.get(
                                        "ai_model",
                                        "N/A"
                                    )
                                )

                            with col2:
                                st.metric(
                                    "RAG Enabled",
                                    (
                                        "Yes"
                                        if investigation.get("rag_enabled")
                                        else "No"
                                    )
                                )

                            with col3:
                                st.metric(
                                    "Retrieved Chunks",
                                    investigation.get(
                                        "retrieved_chunks_count",
                                        0
                                    )
                                )

                            report = investigation.get(
                                "investigation_report",
                                {}
                            )

                            st.divider()

                            st.markdown("### Incident Summary")
                            st.write(
                                report.get(
                                    "incident_summary",
                                    "Not available"
                                )
                            )

                            # ---------------- POSSIBLE ROOT CAUSE ----------------

                            st.markdown(
                                """
                                <div style="
                                    background-color: #1e293b;
                                    color: #ffffff;
                                    padding: 10px 14px;
                                    border-radius: 7px;
                                    font-size: 18px;
                                    font-weight: 650;
                                    margin: 12px 0;
                                ">
                                    Possible Root Cause
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                            possible_root_cause = escape(str(
                                report.get(
                                    "possible_root_cause",
                                    "Not available"
                                )
                            ))

                            st.markdown(
                                f"""
                                <div style="
                                    background-color: #164B35;
                                    color: #FFFFFF;
                                    padding: 12px 16px;
                                    border-radius: 8px;
                                    line-height: 1.6;
                                    white-space: pre-wrap;
                                ">
                                    {possible_root_cause}
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                            st.markdown("### Technical Evidence")
                            st.write(
                                report.get(
                                    "technical_evidence",
                                    "Not available"
                                )
                            )

                            st.markdown("### Business Impact")
                            st.write(
                                report.get(
                                    "business_impact",
                                    "Not available"
                                )
                            )

                            st.divider()

                            st.markdown(
                                "### Recommended Troubleshooting Steps"
                            )

                            troubleshooting_steps = report.get(
                                "recommended_troubleshooting_steps",
                                []
                            )

                            if troubleshooting_steps:

                                for index, step in enumerate(
                                    troubleshooting_steps,
                                    start=1
                                ):
                                    st.write(f"{index}. {step}")

                            else:
                                st.info(
                                    "No troubleshooting steps available."
                                )

                            # ---------------- SUGGESTED RESOLUTION ----------------

                            st.markdown(
                                """
                                <div style="
                                    background-color: #1e293b;
                                    color: #ffffff;
                                    padding: 10px 14px;
                                    border-radius: 7px;
                                    font-size: 18px;
                                    font-weight: 650;
                                    margin: 18px 0 12px 0;
                                ">
                                    Suggested Resolution
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                            suggested_resolution = escape(str(
                                report.get(
                                    "suggested_resolution",
                                    "Not available"
                                )
                            ))

                            st.markdown(
                                f"""
                                <div style="
                                    background-color: #164B35;
                                    color: #FFFFFF;
                                    padding: 12px 16px;
                                    border-radius: 8px;
                                    line-height: 1.6;
                                    white-space: pre-wrap;
                                ">
                                    {suggested_resolution}
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                            st.markdown("### Prevention Measures")
                            st.write(
                                report.get(
                                    "prevention_measures",
                                    "Not available"
                                )
                            )

                            # ---------------- REMEDIATION ACTION ----------------

                            st.markdown(
                                """
                                <div style="
                                    background-color: #1e293b;
                                    color: #ffffff;
                                    padding: 10px 14px;
                                    border-radius: 7px;
                                    font-size: 18px;
                                    font-weight: 650;
                                    margin: 18px 0 12px 0;
                                ">
                                    Remediation Action
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                            remediation_action = escape(str(
                                report.get(
                                    "remediation_action",
                                    investigation.get(
                                        "remediation_action",
                                        "Not available"
                                    )
                                )
                            ))

                            st.markdown(
                                f"""
                                <div style="
                                    background-color: #78350f;
                                    color: #FFFFFF;
                                    padding: 12px 16px;
                                    border-radius: 8px;
                                    line-height: 1.6;
                                    white-space: pre-wrap;
                                ">
                                    {remediation_action}
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                            st.divider()
                            st.subheader("Retrieved Knowledge Sources")

                            sources = investigation.get(
                                "retrieved_sources",
                                []
                            )

                            if sources:

                                st.dataframe(
                                    sources,
                                    use_container_width=True,
                                    hide_index=True
                                )

                            else:
                                st.info(
                                    "No RAG knowledge sources were returned."
                                )

                            with st.expander(
                                "View Complete AI Investigation JSON"
                            ):
                                st.json(investigation)

                except requests.exceptions.Timeout:

                    st.error(
                        "The AI investigation request timed out."
                    )

                except requests.exceptions.RequestException as error:

                    st.error(
                        f"Unable to retrieve investigation: {error}"
                    )

    else:

        st.warning(
            "No incident records are currently available."
        )


# ==================================================
# APPROVAL TRACKING
# ==================================================



elif page == "Approval Tracking":

    st.title("Approval Tracking")

    st.markdown(
        "Monitor human approval requests, review remediation "
        "actions, and track approval decisions."
    )

    st.divider()

    # Step 1: Fetch incident records

    incidents_data, error = fetch_incidents()

    if error:

        st.error(error)

    elif incidents_data and incidents_data.get("status") == "success":

        incidents = incidents_data.get("incidents", [])

        if not incidents:

            st.info("No incidents found in the database.")

        else:

            # Step 2: Calculate approval statistics

            approval_counts = {
                "PENDING": 0,
                "APPROVED": 0,
                "REJECTED": 0,
                "NOT_REQUESTED": 0,
                "REQUEST_FAILED": 0
            }

            for incident in incidents:

                approval_status = str(
                    incident.get(
                        "approval_status",
                        "NOT_REQUESTED"
                    )
                ).upper()

                if approval_status in approval_counts:
                    approval_counts[approval_status] += 1

            # Step 3: Display approval metrics

            st.subheader("Approval Overview")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Pending", approval_counts["PENDING"])

            with col2:
                st.metric("Approved", approval_counts["APPROVED"])

            with col3:
                st.metric("Rejected", approval_counts["REJECTED"])

            with col4:
                st.metric(
                    "Not Requested",
                    approval_counts["NOT_REQUESTED"]
                )

            st.divider()

            # Step 4: Build approval history table

            st.subheader("Approval History")

            approval_records = []
            incident_options = {}

            for incident in incidents:

                document_id = str(
                    incident.get("_id")
                    or incident.get("document_id")
                    or ""
                )

                if not document_id:
                    continue

                incident_id = incident.get("incident_id", "Unknown")
                host = incident.get("host", "Unknown")
                severity = incident.get("severity", "Unknown")

                approval_status = str(
                    incident.get(
                        "approval_status",
                        "NOT_REQUESTED"
                    )
                ).upper()

                requested_at = incident.get("approval_requested_at")
                responded_at = incident.get("approval_responded_at")
                remediation_action = incident.get("remediation_action")

                approval_records.append({
                    "Incident ID": incident_id,
                    "Host": host,
                    "Severity": severity,
                    "Approval Status": approval_status,
                    "Requested At": str(requested_at or "N/A"),
                    "Responded At": str(responded_at or "N/A")
                })

                label = (
                    f"{incident_id} | {host} | "
                    f"{approval_status}"
                )

                incident_options[document_id] = {
                    "label": label,
                    "incident_id": incident_id,
                    "host": host,
                    "severity": severity,
                    "approval_status": approval_status,
                    "requested_at": requested_at,
                    "responded_at": responded_at,
                    "remediation_action": remediation_action
                }

            if approval_records:

                st.dataframe(
                    approval_records,
                    use_container_width=True,
                    hide_index=True
                )

                st.divider()
                st.subheader("Approval Details")

                selected_document_id = st.selectbox(
                    "Select an incident to inspect",
                    options=list(incident_options.keys()),
                    format_func=lambda document_id: (
                        incident_options[document_id]["label"]
                    ),
                    key="approval_tracking_incident"
                )

                if selected_document_id:

                    selected = incident_options[selected_document_id]

                    # White text on dark backgrounds for these headings.
                    st.markdown(
                        """
                        <div style="
                            background-color: #1e293b;
                            color: #ffffff;
                            padding: 10px 14px;
                            border-radius: 7px;
                            font-size: 18px;
                            font-weight: 650;
                            margin: 8px 0 12px 0;
                        ">
                            Incident Information
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.write(
                            f"**Incident ID:** "
                            f"{selected['incident_id']}"
                        )

                    with col2:
                        st.write(f"**Host:** {selected['host']}")

                    with col3:
                        st.write(
                            f"**Severity:** {selected['severity']}"
                        )

                    st.markdown(
                        """
                        <div style="
                            background-color: #1e293b;
                            color: #ffffff;
                            padding: 10px 14px;
                            border-radius: 7px;
                            font-size: 18px;
                            font-weight: 650;
                            margin: 18px 0 12px 0;
                        ">
                            Approval Decision
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    approval_status = str(selected["approval_status"])

                    approval_messages = {
                        "APPROVED": "Approval granted by human reviewer.",
                        "REJECTED": "Approval rejected by human reviewer.",
                        "PENDING": "Waiting for human approval.",
                        "REQUEST_FAILED": "Approval request failed.",
                        "NOT_REQUESTED": "No approval request has been submitted."
                    }
                    approval_message = approval_messages.get(
                        approval_status,
                        "Approval status is unavailable."
                    )

                    approval_status_safe = escape(approval_status)
                    approval_message_safe = escape(approval_message)
                    requested_at_safe = escape(str(selected["requested_at"] or "N/A"))
                    responded_at_safe = escape(str(selected["responded_at"] or "N/A"))

                    st.markdown(
                        f"""
                        <div style="background:#ffffff; border:1px solid #cbd5e1;
                                    border-left:5px solid #2563eb; border-radius:9px;
                                    padding:16px 18px; margin:8px 0 14px 0;">
                            <div style="color:#111827 !important; font-size:15px;
                                        font-weight:600; margin-bottom:12px;">
                                {approval_message_safe}
                            </div>
                            <div style="color:#111827 !important; line-height:2;">
                                <b style="color:#111827 !important;">Approval Status:</b>
                                <span style="color:#111827 !important;">{approval_status_safe}</span><br>
                                <b style="color:#111827 !important;">Approval Requested At:</b>
                                <span style="color:#111827 !important;">{requested_at_safe}</span><br>
                                <b style="color:#111827 !important;">Approval Responded At:</b>
                                <span style="color:#111827 !important;">{responded_at_safe}</span>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    st.markdown(
                        """
                        <div style="
                            background-color: #1e293b;
                            color: #ffffff;
                            padding: 10px 14px;
                            border-radius: 7px;
                            font-size: 18px;
                            font-weight: 650;
                            margin: 18px 0 12px 0;
                        ">
                            Requested Remediation Action
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    remediation_action = selected["remediation_action"]

                    remediation_text = (
                        str(remediation_action)
                        if remediation_action
                        else "No remediation action is recorded."
                    )
                    remediation_text_safe = escape(remediation_text)
                    document_id_safe = escape(str(selected_document_id))

                    st.markdown(
                        f"""
                        <div style="background:#ffffff; border:1px solid #cbd5e1;
                                    border-radius:9px; padding:16px 18px;
                                    margin:8px 0 10px 0;">
                            <div style="color:#111827 !important; line-height:1.65;
                                        white-space:pre-wrap;">
                                {remediation_text_safe}
                            </div>
                        </div>
                        <div style="color:#475569 !important; font-size:12px;
                                    margin-top:4px;">
                            Document ID: {document_id_safe}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            else:

                st.info(
                    "No incidents with valid document IDs were found."
                )

    else:

        st.warning(
            "Unable to retrieve approval records from the database."
        )
