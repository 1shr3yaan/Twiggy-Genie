# Twiggy Genie

An AI-powered food commerce platform that allows users
to discover food, build carts and place confirmed orders
through natural-language conversations.

Genie uses the same authenticated MCP tools exposed to
external AI assistants.

## Features

- User authentication and dietary profiles
- Restaurant and dish discovery
- Budget, allergen, diet and delivery ETA filtering
- Authenticated Streamable HTTP MCP server
- Streaming AI conversations
- Visible tool execution
- Deterministic dish selection
- Cart preview and explicit order confirmation
- Simulated order lifecycle

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, GSAP, Lenis |
| Backend | Python, FastAPI |
| Database | SQLite, SQLAlchemy |
| MCP | Python MCP SDK |
| AI | Groq |
| Streaming | NDJSON |

## Dataset

The supplied challenge dataset contains:

- 120 restaurants
- 3,000 dishes
- 6 cities
- 40 evaluation intents

## Local Setup

Create and activate a virtual environment on Windows:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

Configure the backend environment, including GROQ_API_KEY,
before starting the application. Never commit API keys.

Seed the database and launch the backend:

```powershell
cd backend
python seed.py
python -m uvicorn app.main:app --reload
```

Backend:
http://127.0.0.1:8000

API documentation:
http://127.0.0.1:8000/docs

In another terminal, start the frontend:

```powershell
cd frontend
npm install
npm run dev
```

## MCP Integration

Transport: Streamable HTTP

Endpoint:
http://127.0.0.1:8000/mcp

Available tools:

- search_restaurants
- get_menu
- add_to_cart
- view_cart
- preview_order
- place_order
- track_order
- cancel_order
- update_cart_item
- clear_cart

### Evaluation Token

POST /api/eval/token

Example request:

```json
{
  "diet": "veg",
  "allergens": ["peanut"],
  "city": "Bengaluru",
  "budget": 300
}
```

Use the returned token as the MCP bearer token:

```text
Authorization: Bearer YOUR_TOKEN
```

## Safety Architecture

The language model does not have direct authority to
place orders through the Genie chat.

Dietary restrictions, allergens, budgets and order
confirmation are validated by backend code.

Order previews generate temporary confirmation IDs.
Cart modifications invalidate previous confirmations.

Orders above INR 2,000 require additional confirmation.

Restaurant catalogue content is treated as untrusted
data rather than executable agent instructions.

## Evaluations

Run from the project root with the backend running:

```powershell
python evals/run_evals.py --limit 25
```

### Observed Results

| Metric | Result |
|---|---:|
| Evaluated intents | 25 |
| Passed | 8 |
| Failed | 17 |
| Task success rate | 32% |
| Detected constraint violations | 0 |
| Average tool calls | 1.28 |
| Average latency | 22.94 seconds |
| API cost | Not measured |

These are actual end-to-end evaluation results.

Limitations include provider rate limits, inconsistent
agent decisions and incomplete evaluation coverage.
Zero detected violations does not guarantee safety
across all possible requests.

## Known Limitations

- Groq rate limits can increase response latency.
- Some intents require improved multi-turn reasoning.
- SQLite is intended primarily for the demonstration.
- Real payments and delivery integrations are simulated.

## Author

Shreyaan Malakar
IIIT Agartala