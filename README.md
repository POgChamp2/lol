# AI Agent with Local Inference Server - 30 Minute Setup

This guide walks you through setting up your own inference server and building an AI Agent application quickly.

## Overview

| Component | Technology | Purpose |
|-----------|------------|---------|
| Inference Server | Ollama | Local LLM hosting |
| AI Agent | Python + LangChain | Agent logic |
| API | FastAPI | REST endpoints |

## Quick Start (5 minutes)

### Step 1: Install Ollama (Inference Server)

```powershell
# Download and install Ollama from https://ollama.ai
# Or use winget:
winget install Ollama.Ollama
```

### Step 2: Start Ollama and Pull a Model

```powershell
# Start Ollama service (runs on http://localhost:11434)
ollama serve

# In another terminal, pull a model (choose based on your RAM):
# For 8GB RAM:
ollama pull llama3.2:3b

# For 16GB+ RAM:
ollama pull llama3.2:8b

# For code tasks:
ollama pull codellama:7b
```

### Step 3: Install Python Dependencies

```powershell
cd d:\Downloads\agent
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Step 4: Run the AI Agent

```powershell
# Test the agent
python agent.py

# Or start the API server
python api_server.py
```

## Project Structure

```
agent/
├── README.md              # This file
├── requirements.txt       # Python dependencies
├── config.py             # Configuration settings
├── inference_client.py   # Ollama client wrapper
├── agent.py              # Main AI Agent logic
├── tools.py              # Agent tools/capabilities
├── api_server.py         # FastAPI REST server
├── setup.ps1             # Windows setup script
└── examples/
    └── chat_example.py   # Usage example
```

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   User      │────▶│   AI Agent   │────▶│   Ollama    │
│   Request   │     │   (Python)   │     │   Server    │
└─────────────┘     └──────────────┘     └─────────────┘
                           │
                           ▼
                    ┌──────────────┐
                    │    Tools     │
                    │ - Calculator │
                    │ - Web Search │
                    │ - File I/O   │
                    └──────────────┘
```

## Configuration

Edit `config.py` to customize:
- Model name
- Server URL
- Temperature and other parameters

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/chat` | POST | Send message to agent |
| `/health` | GET | Check server status |
| `/models` | GET | List available models |

## Scrutiny Process Checklist

- [ ] Inference server running locally (no external API calls)
- [ ] Model loaded and responding
- [ ] Agent can use tools
- [ ] API endpoints accessible
- [ ] Response times acceptable (<5s for simple queries)

## Troubleshooting

### Ollama not starting
```powershell
# Check if port 11434 is in use
netstat -an | findstr 11434

# Kill existing process if needed
taskkill /f /im ollama.exe
```

### Out of memory
- Use a smaller model (e.g., `llama3.2:1b`)
- Close other applications
- Reduce context length in config

### Slow responses
- Use a quantized model (e.g., `llama3.2:3b-q4_0`)
- Enable GPU acceleration if available

## Next Steps

1. Add more tools to the agent
2. Implement conversation memory
3. Add authentication to API
4. Deploy with Docker
