# Project Synopsis

## Purpose
- Run a fully local AI agent that talks to an Ollama-hosted LLM, executes tools, and can be served over REST in under 30 minutes.

## Core Components
- **Inference layer:** Ollama models such as `llama3.2` or `codellama`, running on http://localhost:11434.
- **Agent runtime:** Python + LangChain logic in `agent.py`, with tool routing logic in `tools.py` and configuration in `config.py`.
- **Access layer:** FastAPI server (`api_server.py`) that exposes chat, generation, model inspection, health, tool listing, and history management endpoints.

## Typical Flow
1. User installs and starts Ollama, then pulls an LLM that matches available RAM.
2. Python virtual environment is created, requirements are installed, and either `agent.py` is executed for CLI testing or `api_server.py` is launched for REST access.
3. Requests hit the agent, which can invoke calculator, datetime, file I/O, directory listing, JSON parsing, shell command, or web search tools before responding.
4. Responses are streamed back to either the terminal user or HTTP client.

## Minimum Setup Checklist
- Ollama installed and `ollama serve` running.
- Desired model pulled (e.g., `ollama pull llama3.2:3b`).
- Python deps installed via `pip install -r requirements.txt` inside an activated venv.
- Agent validated locally (`python agent.py`) before optionally starting the FastAPI service.

## Key Files to Know
- `agent.py`: orchestrates prompts, tool calls, and LLM conversations.
- `inference_client.py`: lightweight wrapper around Ollama HTTP API.
- `tools.py`: declarative list of built-in utilities the agent can call.
- `api_server.py`: FastAPI routes including `/chat`, `/generate`, `/health`, `/models`, `/tools`, and `/clear`.
- `setup.ps1`: one-command Windows bootstrap for Ollama + Python environment.

## Operational Considerations
- Keep latency under ~5 seconds by choosing right-sized models or quantized variants.
- Monitor memory usage; downshift to `llama3.2:1b` on constrained hardware.
- Ensure port 11434 (Ollama) and 8000 (FastAPI default) are free, or update config/environment variables accordingly.

## Suggested Next Enhancements
- Extend `tools.py` with custom internal APIs or knowledge base lookups.
- Add conversation memory or retrieval-augmented generation in `agent.py`.
- Secure the FastAPI layer (auth, rate limits) before exposing beyond localhost.
