# Northstar Homes AI Sales Agent

An AI-powered conversational sales agent for **Project Northstar One**, Sector 79, Gurugram — built with FastAPI (Python) and Google Gemini.

The agent, named **Priya**, handles natural multilingual conversations (English, Hindi, Hinglish), qualifies leads, answers questions about the project, simulates site-visit bookings, handles objections and DNC requests, and generates structured CRM analytics from each conversation.

---

## Project Structure

```
AI_Sales_agent/
├── backend/
│   ├── .env                  # Your actual API key (never commit this)
│   ├── agent.py              # Core chat logic with session memory and Gemini integration
│   ├── analytics.py          # Post-conversation CRM analytics extraction
│   ├── booking.py            # Simulated site-visit booking (80% success rate)
│   ├── main.py               # FastAPI application and route definitions
│   ├── models.py             # Pydantic request/response models
│   ├── prompt.py             # System prompt for Priya (the AI agent)
│   ├── requirements.txt      # Python dependencies
│   └── test_cases.py         # Automated test scenarios
├── .env.example              # Template for environment variables
└── README.md
```

---

## Prerequisites

- **Python 3.9 or higher** (tested on Python 3.13)
- A **Google AI Studio API key** — get one free at [aistudio.google.com](https://aistudio.google.com/app/apikey)

---

## Setup and Installation

### Step 1 — Clone the repository

```bash
git clone <your-repo-url>
cd AI_Sales_agent
```

### Step 2 — Create a virtual environment

Run this from the **project root** (`AI_Sales_agent/` folder):

```powershell
python -m venv venv
```

Activate it:

```powershell
# On Windows (PowerShell)
.\venv\Scripts\activate

# On Mac/Linux
source venv/bin/activate
```

You should see `(venv)` appear at the start of your terminal prompt.

### Step 3 — Install dependencies

```powershell
pip install -r backend\requirements.txt
```

### Step 4 — Configure your API key

Create a `.env` file inside the `backend` folder:

```powershell
# From the project root
copy .env.example backend\.env
```

Open `backend\.env` in any text editor and replace the placeholder with your actual key:

```
GEMINI_API_KEY=your-actual-google-ai-studio-api-key-here
```

> **Note:** Never commit the `.env` file. It is already listed in `.gitignore`.

### Step 5 — Run the server

Navigate into the `backend` directory and start the FastAPI server:

```powershell
cd backend
uvicorn main:app --reload
```

The server will start on `http://localhost:8000`.

---

## Using the API

Since there is no frontend, all testing is done via the **Swagger UI** or automated test scripts.

### Swagger UI (Interactive API Docs)

Open your browser and go to:

```
http://localhost:8000/docs
```

You will see all available endpoints. Click **"Try it out"** on any endpoint to send live requests and see real responses from the AI.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check — confirms the server is running |
| `POST` | `/chat` | Send a message and get a reply from Priya |
| `POST` | `/book-visit` | Simulate a site-visit booking (80% success rate) |
| `POST` | `/analytics` | Generate structured CRM analytics from a conversation |
| `POST` | `/reset` | Clear conversation history for a session |

### Example: `/chat` request body

```json
{
  "session_id": "user_123",
  "message": "Hello, I'm looking for a 2 BHK in Gurgaon."
}
```

### Example: `/book-visit` request body

```json
{
  "session_id": "user_123",
  "customer_name": "Rahul Sharma",
  "phone": "9876543210",
  "preferred_date": "2026-08-25",
  "preferred_time": "11:00 AM"
}
```

### Example: `/analytics` request body

```json
{
  "session_id": "user_123"
}
```

> **Tip:** Use the same `session_id` string across `/chat`, `/book-visit`, and `/analytics` calls to keep the conversation in one session. Use `/reset` to start a fresh conversation for the same session ID.

---

## Running Automated Test Cases

A test script is included to demonstrate the bot's behavior across different scenarios. Make sure the virtual environment is active, then run from inside the `backend` directory:

```powershell
python test_cases.py
```

This script covers:
1. **Basic inquiry and lead qualification** — natural conversation and budget qualification
2. **Hinglish language and unknown info** — language matching and honest handling of unknown data
3. **DNC (Do Not Contact)** — agent immediately honors the stop request and ends the conversation
4. **Site-visit booking** — booking success and failure scenarios
5. **Analytics generation** — structured JSON output from the conversation transcript

---

## AI Models Used

The project uses the **Google Gemini API** (free tier via Google AI Studio). Models are tried in priority order, with automatic fallback if a model is under high demand:

```
gemini-3.6-flash → gemini-3.5-flash → gemini-3.5-flash-lite → gemini-3.1-flash-lite
```

---

## Key Assumptions

1. **No frontend required** — all API interactions are tested via Swagger UI (`/docs`) and the `test_cases.py` script.
2. **In-memory session storage** — conversation history is stored in memory per session. If the server restarts, history is lost. For production, this would be backed by Redis or a database.
3. **Simulated booking** — the `/book-visit` endpoint randomly succeeds 80% of the time to demonstrate how the agent handles both success and booking failure scenarios.
4. **Single language auto-detection** — language detection (English/Hindi/Hinglish) is handled entirely by the system prompt and model; no external NLP library is used.

---

## Known Limitations

- **No persistent storage** — session data lives only in memory during the server's uptime.
- **Synchronous API calls** — calls to the Gemini API are synchronous. For high-traffic production use, async calls with streaming would be preferred.
- **Retry on high demand** — the agent includes automatic retry logic with exponential backoff and model fallback to handle occasional `503` responses from the Gemini API during peak demand.

---

## AI Tools Used

- **Google Gemini (gemini-3.6-flash and fallbacks)** — core conversational AI and CRM analytics extraction
- **Gemini-based AI coding assistant** — used to assist with scaffolding, debugging, and code refinement during development

---

## Submission

- **GitHub Repository**: `https://github.com/gt951436/AI_sales_agent`
- **Demo Video**: `<your-loom-or-youtube-link>`
