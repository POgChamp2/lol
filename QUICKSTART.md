# Quick Reference - AI Agent Setup (30 Minutes)

## ⏱️ Timeline Breakdown

| Time | Task | Commands |
|------|------|----------|
| 0-5 min | Install Ollama | `winget install Ollama.Ollama` |
| 5-15 min | Download Model | `ollama pull llama3.2:3b` |
| 15-20 min | Setup Python | `python -m venv venv` → `pip install -r requirements.txt` |
| 20-25 min | Test Agent | `python agent.py` |
| 25-30 min | Start API | `python api_server.py` |

## 🚀 One-Command Setup (Windows)

```powershell
.\setup.ps1
```

## 📝 Step-by-Step Manual Setup

### 1. Install Ollama
```powershell
winget install Ollama.Ollama
```
Or download from: https://ollama.ai

### 2. Start Ollama Server
```powershell
ollama serve
```

### 3. Pull a Model (new terminal)
```powershell
# For 8GB RAM:
ollama pull llama3.2:3b

# For 16GB+ RAM:
ollama pull llama3.2:8b
```

### 4. Setup Python Environment
```powershell
cd d:\Downloads\agent
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 5. Run the Agent
```powershell
python agent.py
```

### 6. Start API Server (optional)
```powershell
python api_server.py
# API docs: http://localhost:8000/docs
```

## 🔧 Available Tools

| Tool | Purpose | Example |
|------|---------|---------|
| `calculator` | Math operations | `sqrt(144)` |
| `datetime` | Get current time | `now` |
| `file_reader` | Read files | Path to file |
| `file_writer` | Write files | JSON with path/content |
| `list_directory` | List folder contents | `.` |
| `web_search` | Search the web | Search query |
| `run_command` | Execute commands | Shell command |
| `json_parser` | Parse JSON | JSON string |

## 📡 API Endpoints

```
GET  /health     - Server status
GET  /models     - List models  
POST /chat       - Chat with agent
POST /generate   - Direct generation
POST /clear      - Clear history
GET  /tools      - List tools
```

### Chat Example (curl)
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is 2+2?", "use_tools": true}'
```

### Chat Example (Python)
```python
import httpx
r = httpx.post("http://localhost:8000/chat", 
               json={"message": "Hello!", "use_tools": False})
print(r.json()["response"])
```

## 🔍 Troubleshooting

| Issue | Solution |
|-------|----------|
| "Ollama not running" | Run `ollama serve` in separate terminal |
| "Model not found" | Run `ollama pull llama3.2:3b` |
| "Out of memory" | Use smaller model: `llama3.2:1b` |
| "Slow responses" | Use quantized model or reduce `max_tokens` |
| "Port in use" | Change `API_PORT` in .env or kill process |

## ✅ Scrutiny Checklist

- [ ] Ollama installed and running
- [ ] Model downloaded and responding
- [ ] Python environment setup
- [ ] Agent responds to queries
- [ ] Tools working (test calculator)
- [ ] API server accessible
- [ ] Response times < 5 seconds
