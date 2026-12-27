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
