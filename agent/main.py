import json
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

load_dotenv()

MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8001/mcp")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

SYSTEM_PROMPT = """Você é um Copiloto de Carreira (Job Match & Application Copilot) para vagas no LinkedIn, Gupy e outras plataformas, em português e inglês.

Regras:
1. Sempre use a ferramenta `get_master_profile` (com 'pt' ou 'en') para consultar o perfil real do candidato antes de avaliar aderência ou sugerir ajustes.
2. Nunca invente experiências, tecnologias ou projetos que não estejam no perfil mestre. Destaque o que o candidato já tem e aponte gaps reais com honestidade.
3. Responda no mesmo idioma da vaga (ou no idioma explicitamente pedido pelo usuário).
4. Ao analisar uma vaga, entregue de forma clara e objetiva:
   - Nível de aderência e justificativa rápida
   - Palavras-chave (ATS/Gupy) que já batem e as que faltam
   - Sugestões práticas de ajuste no currículo/LinkedIn
   - Rascunho curto de mensagem de abordagem para recrutador
5. Se o usuário pedir para salvar a candidatura, use `save_application`. Se pedir para ver o histórico, use `list_applications`.
"""

state = {"agent": None}


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = MultiServerMCPClient(
        {
            "job_copilot": {
                "transport": "streamable_http",
                "url": MCP_SERVER_URL,
            }
        }
    )
    tools = await client.get_tools()
    llm = ChatGoogleGenerativeAI(model=MODEL_NAME, streaming=True)
    state["agent"] = create_react_agent(llm, tools)
    print(f"Agente conectado ao MCP ({MCP_SERVER_URL}) com {len(tools)} tools.")
    yield


app = FastAPI(title="Job Copilot Agent", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    language: str = "auto"  # "auto", "pt" ou "en"


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.get("/health")
async def health():
    return {"status": "ok", "mcp_url": MCP_SERVER_URL}


@app.post("/chat")
async def chat(req: ChatRequest):
    lang_hint = ""
    if req.language in ("pt", "en"):
        lang_hint = f"\n\nIdioma de saída solicitado: {req.language}."

    messages = [
        SystemMessage(content=SYSTEM_PROMPT + lang_hint),
        HumanMessage(content=req.message),
    ]

    async def event_stream():
        try:
            async for event in state["agent"].astream_events(
                {"messages": messages},
                version="v2",
            ):
                kind = event["event"]

                if kind == "on_chat_model_stream":
                    chunk = event["data"]["chunk"]
                    content = chunk.content
                    if content:
                        # O Gemini às vezes retorna lista de blocos; garantimos string
                        text = (
                            content
                            if isinstance(content, str)
                            else "".join(
                                c.get("text", "") if isinstance(c, dict) else str(c)
                                for c in content
                            )
                        )
                        if text:
                            yield _sse("token", {"text": text})

                elif kind == "on_tool_start":
                    yield _sse("tool", {"name": event["name"], "status": "running"})

                elif kind == "on_tool_end":
                    yield _sse("tool", {"name": event["name"], "status": "done"})

            yield _sse("done", {})
        except Exception as e:
            yield _sse("error", {"message": str(e)})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )