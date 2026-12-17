import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from mcp.server.fastmcp import FastMCP

BASE_DIR = Path(__file__).parent
PROFILE_PATH = BASE_DIR / "profile.sample.json"
APPLICATIONS_PATH = BASE_DIR / "applications.json"
N8N_WEBHOOK_URL = os.getenv(
    "N8N_WEBHOOK_URL", "http://localhost:5678/webhook/job-saved"
)

mcp = FastMCP("job-copilot-mcp", host="0.0.0.0", port=8001)


def _load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _save_json(path: Path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _notify_n8n(payload: dict):
    if not N8N_WEBHOOK_URL:
        return
    req = urllib.request.Request(
        N8N_WEBHOOK_URL,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            print(f"n8n notificado: status {resp.status}")
    except Exception as e:
        print(f"Aviso: falha ao notificar n8n: {e}")


@mcp.tool()
def get_master_profile(lang: str = "pt") -> dict:
    """Retorna o perfil mestre do candidato no idioma desejado ('pt' ou 'en')."""
    lang = "en" if lang.lower().startswith("en") else "pt"
    profile = _load_json(PROFILE_PATH, {})
    return {
        "name": profile.get("name", ""),
        "headline": profile.get("headline", {}).get(lang, ""),
        "summary": profile.get("summary", {}).get(lang, ""),
        "skills": profile.get("skills", []),
        "projects": [
            {
                "name": p["name"],
                "description": p.get("description", {}).get(lang, ""),
            }
            for p in profile.get("projects", [])
        ],
        "languages": profile.get("languages", []),
    }


@mcp.tool()
def save_application(
    company: str,
    role: str,
    platform: str,
    language: str,
    match_summary: str,
) -> dict:
    """Salva uma candidatura analisada para acompanhamento posterior."""
    apps = _load_json(APPLICATIONS_PATH, [])
    entry = {
        "id": len(apps) + 1,
        "company": company,
        "role": role,
        "platform": platform,
        "language": language,
        "match_summary": match_summary,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    apps.append(entry)
    _save_json(APPLICATIONS_PATH, apps)
    _notify_n8n(entry)
    return {"status": "saved", "application": entry}


@mcp.tool()
def list_applications() -> list[dict]:
    """Lista todas as candidaturas salvas."""
    return _load_json(APPLICATIONS_PATH, [])


if __name__ == "__main__":
    mcp.run(transport="streamable-http")