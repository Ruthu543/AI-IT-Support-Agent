# 🛡️ AI IT Support Agent

### AI-Powered IT Incident Management and Investigation System

An AI-powered IT Support Agent that automates IT incident detection, classification, investigation, notification, and human approval tracking using Generative AI, Retrieval-Augmented Generation (RAG), and workflow automation.

The system analyzes application logs, identifies incidents, investigates possible root causes using Gemini AI and knowledge retrieved from Pinecone, stores incident records in MongoDB Atlas, and automates notifications and human approval workflows through n8n.

---

## 🚀 Project Overview

Traditional IT support teams often spend considerable time identifying errors, investigating incidents, notifying stakeholders, and tracking resolution progress.

The AI IT Support Agent helps streamline this process through an integrated incident management platform.

It combines log analysis, AI-powered investigation, knowledge retrieval, database management, workflow automation, and a Streamlit dashboard into one system.

## ✨ Key Features

### 1. Intelligent Log Analysis
- Accepts application and system log entries.
- Identifies error codes and incident patterns.
- Classifies incidents into categories such as Database, Server, Network, Authentication, and Application.
- Assigns severity levels: CRITICAL, HIGH, MEDIUM, and LOW.
- Identifies non-incident informational events.

### 2. AI-Powered Incident Investigation
- Uses Google Gemini (`gemini-3.5-flash-lite`) for incident investigation.
- Analyzes incident details and relevant troubleshooting knowledge.
- Identifies possible root causes.
- Generates technical evidence and business impact assessments.
- Recommends troubleshooting steps, suggested resolutions, and prevention measures.

### 3. Retrieval-Augmented Generation (RAG)
- Uses Pinecone as the vector database.
- Retrieves relevant troubleshooting knowledge using semantic search.
- Supplies retrieved knowledge as context to Gemini.
- Displays retrieved knowledge sources and relevance information.
- Uses a knowledge base containing IT troubleshooting documentation.

### 4. Incident Management
- Stores incident records in MongoDB Atlas.
- Tracks incident lifecycle states:
  - OPEN
  - INVESTIGATING
  - RESOLVED
- Prevents invalid incident status transitions.
- Tracks repeated occurrences of active incidents.
- Maintains incident history and resolution notes.

### 5. Automated Notifications
- Integrates with n8n using webhooks.
- Routes incident notifications based on severity.
- Sends automated email notifications using Gmail SMTP.
- Supports separate incident notification and approval workflows.

### 6. Human Approval Workflow
- Requests human approval for eligible CRITICAL and HIGH severity incidents.
- Sends proposed remediation actions through n8n.
- Supports APPROVED and REJECTED decisions.
- Tracks PENDING, APPROVED, REJECTED, NOT_REQUESTED, and REQUEST_FAILED states.
- Stores approval request and response timestamps in MongoDB.

**Important:** The system records human approval decisions and proposed remediation actions. It does not automatically execute remediation commands.

### 7. Interactive Streamlit Dashboard

The application provides five dashboard pages:

| Page | Functionality |
|---|---|
| Dashboard | Incident statistics, severity overview, and approval metrics |
| Log Analyzer | Submit logs and analyze detected incidents |
| Incident Management | View incident history and update incident status |
| AI Investigation | Inspect AI investigation reports and retrieved knowledge |
| Approval Tracking | Monitor approval requests, decisions, and remediation actions |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Application / System Logs] --> B[FastAPI Backend]
    B --> C[Log Analyzer]
    C --> D[Incident Classification]
    D --> E[MongoDB Atlas]
    D --> F[Gemini AI Investigation]
    F <--> G[Pinecone Vector Database]
    F --> H[Investigation Report]
    H --> E
    E --> I[n8n Workflow Automation]
    I --> J[Gmail Notifications]
    I --> K[Human Approval]
    K --> L[Approval Callback]
    L --> B
    E --> M[Streamlit Dashboard]
    M --> N[Incident and Approval Monitoring]
```

## 🧰 Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| FastAPI | Backend REST API |
| Streamlit | Interactive frontend dashboard |
| Google Gemini | Generative AI investigation |
| Pinecone | Vector database and semantic retrieval |
| RAG | Context-aware AI investigation |
| MongoDB Atlas | Incident and approval data storage |
| n8n | Workflow automation |
| Gmail SMTP | Email notifications |
| Pydantic | Request validation |
| HTTPX | HTTP communication with n8n |

---

## 📂 Project Structure

```text
AI-IT-Support-Agent/
│
├── app.py
│
├── database/
│   └── mongodb.py
│
├── frontend/
│   ├── streamlit_app.py
│   └── style.css
│
├── src/
│   ├── __init__.py
│   ├── ai_investigator.py
│   ├── document_processor.py
│   ├── log_analyzer.py
│   ├── n8n_client.py
│   ├── retriever.py
│   └── vector_store.py
│
├── data/
│   ├── knowledge_base/
│   │   └── auth_service_troubleshooting.md
│   └── logs/
│       └── sample_logs.txt
│
├── test_ai_investigator.py
├── test_duplicate_incident.py
├── test_get_incident.py
├── test_incident_lifecycle.py
├── test_log_analyzer.py
├── test_mongodb_insert.py
├── test_n8n_client.py
├── test_rag_investigator.py
├── check_pinecone.py
│
├── .gitignore
├── README.md
└── LICENSE
```

## ⚙️ Installation and Setup

### Prerequisites

Install the following before running the project:

- Python 3.11 or later
- Git
- MongoDB Atlas account
- Google Gemini API key
- Pinecone account and configured index
- Docker Desktop (for local n8n deployment)
- Gmail account configured for SMTP access

### 1. Clone the Repository

```bash
git clone https://github.com/Ruthu543/AI-IT-Support-Agent.git
```

Navigate into the project directory:

```bash
cd AI-IT-Support-Agent
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate
```

### 3. Install Dependencies

```bash
pip install fastapi "uvicorn[standard]" streamlit requests python-dotenv google-genai pinecone pymongo tenacity httpx
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following configuration using your own credentials:

```env
# Google Gemini
GEMINI_API_KEY=your_gemini_api_key

# Pinecone
PINECONE_API_KEY=your_pinecone_api_key

# MongoDB Atlas
MONGODB_URI=your_mongodb_connection_string
MONGODB_DATABASE=it_support_db
MONGODB_COLLECTION=incidents

# n8n Workflows
N8N_WEBHOOK_URL=your_incident_notification_webhook
N8N_APPROVAL_WEBHOOK_URL=your_approval_webhook

# Approval Callback Security
N8N_APPROVAL_CALLBACK_TOKEN=your_secure_callback_token
```

<<<<<<< HEAD
Never commit your actual `.env` file or expose API keys, database credentials, webhook secrets, or passwords.
=======
>>>>>>> 0e8808e653567ac0db3652dc4f301473b8b47948

### 5. Configure Pinecone

Create and configure the Pinecone index used by the application:

- Index name: `it-support-knowledge`
- Namespace: `it-support-kb`
- Integrated embedding model: `llama-text-embed-v2`
- Embedding dimension: `1024`

The project uses this index for semantic retrieval of troubleshooting knowledge.

### 6. Configure MongoDB Atlas

Create a MongoDB Atlas database and configure:

- Database: `it_support_db`
- Collection: `incidents`

Add your MongoDB connection string to the `.env` file.

### 7. Configure n8n Automation

Start n8n using Docker Desktop and configure the required workflows:

- Incident notification workflow.
- Severity-based email notification routing.
- Human remediation approval workflow.
- Approval callback to the FastAPI backend.

Configure Gmail SMTP credentials in n8n for email notifications.

For local Docker-based integration, the n8n HTTP Request node can reach the host backend using:

```text
http://host.docker.internal:8000/approval-callback
```

Configure the approval callback authentication header using the same secure token as the backend.

---

## ▶️ Running the Application

Start the backend and frontend in separate terminals.

### 1. Start FastAPI Backend

Activate the virtual environment and run:

```bash
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

### 2. Start Streamlit Frontend

Open another terminal:

```bash
.venv\Scripts\Activate
```

Run:

```bash
streamlit run frontend/streamlit_app.py
```

Frontend URL:

```text
http://localhost:8501
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome endpoint |
| GET | `/health` | Backend health check |
| POST | `/analyze-logs` | Analyze application logs |
| GET | `/incidents` | Retrieve incident records |
| GET | `/incidents/{document_id}` | Retrieve a specific incident |
| PATCH | `/incidents/{document_id}/status` | Update incident lifecycle status |
| POST | `/approval-callback` | Receive human approval decisions from n8n |

Interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

---

## 🔄 Incident Processing Workflow

1. Application logs are submitted to the FastAPI backend.
2. The log analyzer identifies and classifies incidents.
3. Incident details are stored in MongoDB Atlas.
4. Gemini AI investigates eligible incidents using retrieved Pinecone knowledge.
5. The investigation report includes possible root causes, technical evidence, business impact, troubleshooting recommendations, and proposed remediation.
6. n8n receives incident details and triggers severity-based email notifications.
7. Eligible CRITICAL and HIGH severity incidents are sent for human approval.
8. The human reviewer approves or rejects the proposed remediation.
9. n8n sends the decision to the FastAPI approval callback.
10. MongoDB records the approval decision and timestamps.
11. The Streamlit dashboard displays incident and approval information.

---

## 🧪 Testing

The repository includes test scripts for:

- Log analysis.
- AI investigation.
- RAG-based investigation.
- MongoDB incident insertion.
- Duplicate incident handling.
- Incident retrieval.
- Incident lifecycle management.
- n8n integration.

Configure the required environment variables and external services before running integration tests.

---

## 🔐 Security Considerations

- API keys and credentials are stored in environment variables.
- `.env` files are excluded using `.gitignore`.
- Approval callbacks use token-based authentication.
- Proposed remediation actions require human approval.
- The application does not automatically execute remediation actions.

---

## 💡 Future Enhancements

- Cloud deployment of the FastAPI backend and Streamlit frontend.
- Improved incident analytics and reporting.
- Additional troubleshooting knowledge sources.
- Role-based access control.
- Enhanced monitoring and observability.
- Automated test coverage and CI/CD integration.

---

## 👩‍💻 Author

**Ruthu Madhavi Kola**

GitHub: [@Ruthu543](https://github.com/Ruthu543)

Project Repository: [AI-IT-Support-Agent](https://github.com/Ruthu543/AI-IT-Support-Agent)

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

<<<<<<< HEAD
⭐ If you find this project useful, consider giving the repository a star!
=======
⭐ If you find this project useful, consider giving the repository a star!
>>>>>>> 0e8808e653567ac0db3652dc4f301473b8b47948
