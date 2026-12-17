# Job Match & Application Copilot

[English](#english) | [Português](#português)

---

## English

Full-stack AI copilot to analyze job descriptions (LinkedIn/Gupy), evaluate fit against a Master Profile, suggest ATS keywords, and draft recruiter messages in PT/EN.

### Architecture
- **`mcp-server/`** — FastMCP server exposing `get_master_profile`, `save_application`, and `list_applications` (Streamable HTTP on `:8001`) + n8n webhook integration.
- **`agent/`** — LangGraph + FastAPI agent using Gemini 2.5 Flash connected to MCP tools, with SSE streaming (`:8000`).
- **`gateway/`** — Go HTTP gateway handling CORS and unbuffered SSE proxying (`:8080`).
- **`web-angular/`** — Main Angular 20 app (`:4200`).
- **`web-vue/`** — Compact Vue 3 chat widget with quick prompts (`:5173`).
- **`n8n`** — Automation workflows (`:5678`).

### Running with Docker Compose
1. Copy `agent/.env.example` to `agent/.env` and set your `GOOGLE_API_KEY`.
2. Start backend services and n8n:
   ```bash
   docker compose up --build -d