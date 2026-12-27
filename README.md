## Live Demo

| Service | Link |
|---|---|
| Frontend | https://twiggy-genie-ecru-ten.vercel.app/ |
| Commerce API | https://twiggy-genie-r71t.onrender.com |
| API Documentation | https://twiggy-genie-r71t.onrender.com/docs |
| MCP Server | https://twiggy-genie-r71t.onrender.com/mcp |

## Connect an External MCP Client

Twiggy exposes an authenticated Streamable HTTP MCP server.

### Generate an evaluation token

Send a POST request to:

https://twiggy-genie-r71t.onrender.com/api/eval/token

Request body:

```json
{
  "diet": "veg",
  "allergens": ["peanut"],
  "city": "Bengaluru",
  "budget": 300
}
```

Use the returned token in the authentication header:

```text
Authorization: Bearer YOUR_TOKEN
```

Connect through MCP Inspector using Streamable HTTP
and the public MCP endpoint.

## Demo Prompt

> Order something spicy under ₹300 that arrives within
> 30 minutes. I'm vegetarian and allergic to peanuts.
>
## Limitations

- Groq API rate limits can increase response latency.
- Render free-tier hosting may experience cold starts.
- SQLite data may reset when the cloud service restarts.
- Agent task success was 32% across 25 evaluated intents.
- Zero constraint violations were detected during this run,
  but this does not establish universal safety.
- LLM API cost has not yet been measured.
- Order tracking currently supports manual status refresh.
- Some evaluation intents reference unavailable catalogue
  items, such as paneer biryani in Pune.
  
 ## Screenshots

  screenshots/
├── landing-page.png
├── genie-workspace.png
├── cart-preview.png
├── order-tracking.png
└── mcp-inspector.png

## Product Preview

![Landing Page](screenshots/landing-page.png)

![Genie Workspace](screenshots/genie-workspace.png)

![MCP Inspector](screenshots/mcp-inspector.png)
