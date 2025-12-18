# Agentic Onboarding System (MCP + FastAPI)

A beginner-friendly but fully functional **agentic AI onboarding system** built using:

- **FastAPI** for API + UI serving
- **Model Context Protocol (MCP)** for tool-based agent actions
- **LangChain MCP adapters** for orchestration
- **Plain HTML + Tailwind (CDN)** frontend for visualization

This project demonstrates how an agent can:
- Accept user input
- Validate data
- Persist records
- Trigger downstream actions
- Maintain state and execution trace
- Present results in a clean UI

---

## Features

- Agent-based onboarding workflow
- MCP tool servers (stdio-based)
  - Validation service
  - CRM persistence service
  - Communications service
- Idempotent customer creation
- Execution trace & raw JSON output
- Clean, minimal frontend dashboard
- Beginner-scope, production-minded architecture

---

## Tech Stack

- Python 3.11+
- FastAPI
- MCP (`mcp`)
- LangChain MCP Adapters
- Pydantic
- HTML + Tailwind CSS (CDN)

---

## Project Architecture

Frontend (HTML)
↓
FastAPI (/onboard)
↓
Onboarding Agent (state + orchestration)
↓
MCP Tools (stdio subprocesses)
├── validate
├── crm
└── comms

pgsql
Copy code

The agent **does not perform business logic directly**.  
All actions are delegated to MCP tools.

---

## Setup Instructions (Windows)

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/agentic-onboarding.git
cd agentic-onboarding
2. Create and activate virtual environment
bash
Copy code
python -m venv venv
venv\Scripts\activate
3. Install dependencies
bash
Copy code
pip install -r requirements.txt
pip install email-validator
email-validator is required for Pydantic's EmailStr validation.

Running the Project
Start the server (IMPORTANT: use venv Python)
bash
Copy code
venv\Scripts\python.exe -m uvicorn app:app --reload
Open the UI
cpp
Copy code
http://127.0.0.1:8000/
API Docs (Swagger)
arduino
Copy code
http://127.0.0.1:8000/docs
Example Test Payload
json
Copy code
{
  "full_name": "John Cena",
  "email": "john@example.com",
  "company": "WWE enterprise",
  "plan": "starter",
  "country": "IN"
}
Submitting the same email twice will not create a duplicate customer.