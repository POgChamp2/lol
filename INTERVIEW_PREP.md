# AI Agent Setup - Interview Preparation Guide

## Quick Recap: What You Built

A complete **local AI Agent system** with:
- **Ollama** - Local LLM inference server (no cloud/API calls)
- **Python Agent** - Reasoning engine with tool use (ReAct pattern)
- **FastAPI** - REST API server
- **8 Built-in Tools** - Calculator, file I/O, web search, datetime, etc.

**Setup Time:** ~30 minutes | **No external API keys needed**

---

## Likely Questions & Answers

### 1. **Architecture & Design**

**Q: What's the overall architecture?**
```
User Input (CLI or API)
    ↓
Agent (Python) - Thinks & reasons
    ├─→ Calls Tools (calculator, files, etc.)
    ├─→ Gets Observations
    └─→ Repeats until answer found
    ↓
Ollama (Local LLM Server)
    ↓
Response to User
```

**Q: Why use Ollama instead of OpenAI/Claude API?**
A: 
- Fully local, no data leaving your machine
- No API costs or rate limits
- Works offline
- Good for scrutiny/security review (no external dependencies)

**Q: What's the ReAct pattern?**
A: Reasoning + Acting
```
Thought: (reasoning) → 
Action: (choose tool) → 
Action Input: (provide input) → 
Observation: (see result) → 
[Repeat until Final Answer]
```

---

### 2. **How the Agent Works**

**Q: How does the agent decide when to use a tool?**
A: 
- LLM responds with structured format
- Agent parses for `Action:` and `Action Input:` lines
- If found, runs tool; otherwise concludes with `Final Answer:`
- Repeats for max 10 iterations (configurable)

**Q: What happens if a tool fails?**
A: Agent sees error in Observation → tries again with different approach or explains why it couldn't help

**Q: Can the agent learn/remember?**
A: Yes! It keeps conversation history (`agent.history`) and includes previous messages in context for multi-turn conversations

---

### 3. **Tools & Capabilities**

**Q: Which tools are available?**

| Tool | Purpose | Example |
|------|---------|---------|
| calculator | Math expressions | `sqrt(144)`, `2**8` |
| datetime | Current date/time | Returns timestamp |
| file_reader | Read any file | Path to file |
| file_writer | Write files | JSON with path/content |
| list_directory | List folder contents | Folder path |
| web_search | Search web (DuckDuckGo) | Search query |
| run_command | Execute shell commands | Any safe command |
| json_parser | Parse/query JSON | JSON data |

**Q: How to add a new tool?**
A:
1. Create class in `tools.py` with `name`, `description`, `run()` method
2. Add to `AVAILABLE_TOOLS` dict
3. Done! Agent can immediately use it

**Q: Are there security limits?**
A: 
- `run_command` blocks dangerous operations (rm, del, format)
- File operations are not sandboxed (use carefully)
- Consider adding path restrictions for production

---

### 4. **Ollama & Models**

**Q: How do I switch models?**
A:
```powershell
ollama list                    # See installed
ollama pull llama3.2:8b       # Download new one
# Then update config.py or .env
```

**Q: What's the difference between model sizes?**

| Model | Size | RAM | Speed | Quality |
|-------|------|-----|-------|---------|
| llama3.2:1b | 650MB | 4GB | Very Fast | Okay |
| llama3.2:3b | 2GB | 8GB | Fast | Good |
| llama3.2:8b | 4.5GB | 16GB | Medium | Excellent |
| mistral:7b | 3.8GB | 12GB | Medium | Very Good |
| phi3:mini | 2.7GB | 8GB | Very Fast | Good |

**Q: Where are models stored?**
A: `C:\Users\Parinitha\.ollama\models\`

**Q: How long does inference take?**
A: Depends on query complexity and model size
- Simple math: <1 second
- Complex reasoning: 5-30 seconds
- First run might be slower (model loading)

---

### 5. **API Usage**

**Q: How to use the API?**
A:
```python
import httpx

# Chat with agent (uses tools)
r = httpx.post("http://localhost:8000/chat",
    json={"message": "What is 25% of 400?", "use_tools": True})
response = r.json()
print(response["response"])

# Direct generation (no tools)
r = httpx.post("http://localhost:8000/generate",
    json={"prompt": "Hello, what's your name?"})
print(r.json()["content"])
```

**Q: What endpoints exist?**

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Check server status |
| `/models` | GET | List available models |
| `/chat` | POST | Chat with agent |
| `/generate` | POST | Direct LLM generation |
| `/clear` | POST | Clear conversation history |
| `/tools` | GET | List available tools |
| `/docs` | GET | Swagger UI (try endpoints) |

**Q: Can I deploy this as a service?**
A: Yes! FastAPI runs with `uvicorn`. For production:
- Add authentication/API keys
- Add rate limiting
- Use proper CORS settings
- Deploy with Docker
- Separate API from inference server

---

### 6. **Performance & Optimization**

**Q: How to speed up responses?**
A:
1. Use smaller model (`llama3.2:1b` instead of `:8b`)
2. Reduce `max_tokens` in config
3. Disable verbose logging
4. Use quantized models (end in `:q4`, `:q5`)

**Q: How much GPU acceleration helps?**
A: Ollama auto-detects GPU (Nvidia, AMD, Metal on Mac)
- With GPU: 10-50x faster
- Without GPU: CPU only (slower)

**Q: Can I run multiple agents in parallel?**
A: Yes - create separate `Agent()` instances or use thread pool

---

### 7. **Common Issues & Fixes**

**Q: "Port 11434 already in use"**
A: Ollama is already running (good!) or kill process:
```powershell
taskkill /f /im ollama.exe
ollama serve
```

**Q: "Model not found"**
A: 
```powershell
ollama pull llama3.2:3b
```

**Q: "Out of memory"**
A:
- Use smaller model
- Reduce `max_tokens`: `"max_tokens": 500`
- Close other apps

**Q: Agent keeps giving wrong answers**
A:
- Model might be too small for task
- Try larger model or more explicit prompt
- Simplify the question

**Q: API returns 503 (service unavailable)**
A: Ollama server isn't running:
```powershell
ollama serve
```

**Q: Response is very slow on first call**
A: Normal - model is loading into memory. Subsequent calls are faster.

---

### 8. **Configuration Details**

**Q: How do I configure settings?**
A: Edit `config.py`:

```python
# Inference settings
inference_config.model = "llama3.2:3b"
inference_config.temperature = 0.7        # 0=deterministic, 1=creative
inference_config.max_tokens = 2048

# Agent settings
agent_config.max_iterations = 10          # Stop after 10 steps
agent_config.verbose = True               # Show reasoning

# API settings
api_config.port = 8000
api_config.cors_origins = ["*"]
```

**Q: What's temperature?**
A: Controls randomness
- 0.0 = Always most likely word (deterministic)
- 0.5 = Balanced
- 1.0+ = More creative/random

---

### 9. **Extending the System**

**Q: How to add a custom tool?**
A: In `tools.py`:

```python
class MyTool:
    name = "my_tool"
    description = "Does something useful"
    
    @staticmethod
    def run(input_text: str) -> ToolResult:
        result = "Processing: " + input_text
        return ToolResult(success=True, output=result)

# Add to registry
AVAILABLE_TOOLS["my_tool"] = MyTool
```

**Q: How to add memory/context?**
A: Agent already keeps conversation history in `agent.history`. To persist:

```python
import json

# Save
with open("memory.json", "w") as f:
    json.dump(agent.history, f)

# Load
with open("memory.json") as f:
    agent.history = json.load(f)
```

**Q: How to use with different LLMs?**
A:
- **Llama**: Use Ollama (current)
- **Mistral**: Use Ollama
- **OpenAI**: Replace `OllamaClient` with OpenAI SDK
- **Local LLaMA**: Use Ollama
- **Hugging Face**: Use `transformers` library

---

### 10. **Tomorrow's Presentation Tips**

**Before starting:**
- [ ] Cold start Ollama: `ollama serve`
- [ ] Pull model: `ollama pull llama3.2:3b`
- [ ] Activate venv: `.\venv\Scripts\Activate.ps1`
- [ ] Test agent: `python agent.py`
- [ ] Or test API: `python api_server.py`

**Demo sequence:**
1. Show agent with simple math
2. Show file listing tool
3. Show web search (if available)
4. Show API in browser (`/docs`)
5. Explain ReAct pattern

**Key talking points:**
- "Fully local - no external APIs"
- "Modular tool system - easy to extend"
- "Reasoning chain visible - explainable AI"
- "Production-ready architecture"

---

## Quick Reference: File Structure

```
agent/
├── config.py            ← EDIT THIS to change settings
├── inference_client.py  ← Ollama wrapper (done)
├── tools.py            ← ADD TOOLS HERE
├── agent.py            ← Main logic (done)
├── api_server.py       ← FastAPI server (done)
├── test_setup.py       ← Verify installation
├── requirements.txt    ← Dependencies
├── README.md           ← Full documentation
└── examples/
    └── chat_example.py ← Usage examples
```

## Key Commands

```powershell
# Setup
ollama serve                           # Start inference server
ollama pull llama3.2:3b               # Download model
python -m venv venv                   # Create env
.\venv\Scripts\Activate.ps1           # Activate
pip install -r requirements.txt       # Install deps

# Run
python agent.py                       # Interactive agent
python api_server.py                  # API server
python test_setup.py                  # Verify setup
python examples/chat_example.py       # Examples

# Test API (in PowerShell)
curl -X POST http://localhost:8000/chat `
  -H "Content-Type: application/json" `
  -d '{"message":"What is 10*10?"}'
```

---

## Bonus: Advanced Concepts

**Q: What's a ReAct agent vs. standard chatbot?**
A: 
- **Chatbot**: Just responds to user
- **Agent**: Thinks → Acts (uses tools) → Observes → Repeats

**Q: How does prompt engineering affect performance?**
A: System prompt in `config.py` guides agent behavior. Better prompt = better reasoning

**Q: Can this scale to production?**
A: Yes! With:
- Authentication
- Rate limiting
- Error handling
- Monitoring
- Load balancing
- Caching responses
- Better tool sandbox

---

## Last-Minute Notes

- The agent is stateless between restarts (unless you save history)
- Tools run synchronously (API blocks while tool runs)
- Temperature affects reasoning - lower is better for logic, higher for creativity
- First inference call loads model (~2-5s), subsequent calls faster
- You can test any endpoint at `http://localhost:8000/docs`

Good luck tomorrow! 🚀
