# Job Match & Application Copilot

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Go](https://img.shields.io/badge/Go-1.25-00ADD8?logo=go&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent-1C3C3C)
![Gemini](https://img.shields.io/badge/Gemini-2.5%20Flash-4285F4?logo=google&logoColor=white)
![Angular](https://img.shields.io/badge/Angular-20-DD0031?logo=angular&logoColor=white)
![Vue](https://img.shields.io/badge/Vue-3-4FC08D?logo=vue.js&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![n8n](https://img.shields.io/badge/n8n-Automation-EA4B71?logo=n8n&logoColor=white)

[🇺🇸 English](#english) | [🇧🇷 Português](#portugues)

---

<a id="english"></a>
## English

Tired of manually tailoring your resume or sending generic messages to recruiters? **Job Match & Application Copilot** is a full-stack AI career copilot built to take the heavy lifting out of job hunting. Paste a job description (LinkedIn, Gupy, etc.), and it cross-references your **Master Profile**, evaluates your real fit, spots missing ATS keywords, and drafts sharp recruiter messages in **PT or EN** — streaming responses in real time. ⚡

### How it flows
```text
Vue 3 (:5173) / Angular 20 (:4200)
          │
          ▼  (SSE Streaming + CORS)
     Go Gateway (:8080)
          │
          ▼
LangGraph + FastAPI Agent (:8000)  ◄── Gemini 2.5 Flash
          │
          ▼  (Streamable HTTP)
    FastMCP Server (:8001)
          │



<a id="portugues"></a>
## Português

Cansado de adaptar o currículo manualmente ou enviar mensagens genéricas para recrutadores? O **Job Match & Application Copilot** é um copiloto de carreira full-stack com IA criado para tirar o trabalho pesado da busca por vagas. Cole a descrição de uma vaga (LinkedIn, Gupy, etc.) e ele cruza tudo com o seu **Perfil Mestre**, avalia sua aderência real, aponta as palavras-chave (ATS) que estão faltando e rascunha mensagens afiadas para recrutadores em **PT ou EN** — com respostas em streaming em tempo real. ⚡

### Como tudo se conecta
```text
Vue 3 (:5173) / Angular 20 (:4200)
          │
          ▼  (Streaming SSE + CORS)
     Go Gateway (:8080)
          │
          ▼
Agente LangGraph + FastAPI (:8000)  ◄── Gemini 2.5 Flash
          │
          ▼  (Streamable HTTP)
    FastMCP Server (:8001)
          │
          ▼  (Webhook)
       n8n (:5678)
