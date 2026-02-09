# Demo Script for Tomorrow

## Pre-Demo Checklist (5 minutes before)

```powershell
# Terminal 1 - Start Ollama
ollama serve

# Terminal 2 - Navigate to agent folder
cd d:\Downloads\agent
.\venv\Scripts\Activate.ps1

# Terminal 3 (optional) - Keep for live testing
cd d:\Downloads\agent
.\venv\Scripts\Activate.ps1
```

---

## Demo Flow (10-15 minutes)

### Part 1: Show the Architecture (2 min)
```
"We built a complete local AI system with three components:
1. Ollama - the inference engine (no external APIs)
2. Agent - reasoning engine that can use tools
3. API - REST interface for integration"

Show: README.md architecture diagram
```

### Part 2: Interactive Agent Demo (5 min)

**In Terminal 2:**
```powershell
python agent.py
```

**Demo queries (in order):**

1. **Simple math** (shows tool use):
```
You: What is 15% of 240?
[Agent thinks, uses calculator, returns 36]
```

2. **Multiple operations**:
```
You: What is sqrt(144) + 8*3?
[Agent uses calculator: 12 + 24 = 36]
```

3. **Current time** (different tool):
```
You: What time is it right now?
[Agent uses datetime tool]
```

4. **File operations**:
```
You: List all files in the current directory
[Agent uses list_directory tool, shows files]
```

5. **Complex reasoning**:
```
You: I have 100 dollars. If I spend 30%, then earn 50%, how much do I have?
[Agent: Step 1: 100 * 0.30 = 30 (spent)
         Step 2: 100 - 30 = 70 (remaining)
         Step 3: 70 * 1.50 = 105 (after earning 50%)]
```

**Exit**: Type `quit` when done

---

### Part 3: API Demo (3-4 min)

**In new Terminal:**
```powershell
cd d:\Downloads\agent
.\venv\Scripts\Activate.ps1
python api_server.py
```

**Then in browser:**
- Open: `http://localhost:8000/docs`
- Show the Swagger UI
- Click `/chat` endpoint
- Send test request:
```json
{
  "message": "What is 25 * 4?",
  "use_tools": true
}
```
- Click "Try it out" → Show response

**Or via PowerShell:**
```powershell
curl -X POST http://localhost:8000/chat `
  -H "Content-Type: application/json" `
  -d '{"message":"Calculate 10 squared","use_tools":true}'
```

---

### Part 4: Code Walkthrough (2-3 min)

Show these files briefly:

1. **config.py** - "All settings are configurable"
```python
# Quick to customize
inference_config.model = "llama3.2:3b"
agent_config.max_iterations = 10
```

2. **tools.py** - "Easy to add new tools"
```python
# Just implement a class with .run() method
class MyTool:
    name = "my_tool"
    @staticmethod
    def run(input_text):
        return ToolResult(...)
```

3. **agent.py** - "The reasoning engine"
```python
# Print shows thinking process
agent = Agent(verbose=True)
response = agent.run("What is 5+5?")
```

---

## Expected Scrutiny Questions & Answers

### **Question 1: "Why local inference instead of cloud APIs?"**

**Answer:**
- No data leaves the machine (privacy/security)
- No API costs or rate limits
- Works completely offline
- Auditable - code is right here
- Good for sensitive/regulated use cases

---

### **Question 2: "How does the agent actually 'think'?"**

**Answer:**
"It uses the ReAct pattern - Reasoning + Acting:
1. LLM generates a thought about what to do
2. If needed, it chooses a tool and runs it
3. It sees the result (observation)
4. Repeats until it has a final answer

It's the same pattern used by Claude, ChatGPT agents, etc."

*Show the verbose output from agent.py*

---

### **Question 3: "What happens if a tool fails?"**

**Answer:**
"The agent sees the error in the observation and:
- Tries a different approach
- Or explains why it can't complete the task
- Has up to 10 iterations to solve it (configurable)"

*Demo: Ask an impossible question to show graceful failure*

---

### **Question 4: "Is this production-ready?"**

**Answer:**
"The core architecture is production-ready. For production deployment, you'd add:
- Authentication/API keys
- Rate limiting
- Better error handling
- Tool sandboxing
- Monitoring/logging
- Caching

But the foundation is solid - used by real AI systems."

---

### **Question 5: "How does it compare to [ChatGPT/Claude/LLaMA]?"**

**Answer:**
"You're comparing different things:
- ChatGPT/Claude: Closed-source, API-based, very capable
- This system: Open-source, local, transparent, customizable

Trade-offs:
- Our models: Smaller, faster, but less capable
- OpenAI models: More powerful, but proprietary

We chose local for: auditability, control, no data sharing"

---

### **Question 6: "How fast is it?"**

**Answer:**
"Depends on query and model size:
- Simple math: <1 second
- Complex reasoning: 5-30 seconds
- API response: ~same as agent
- First call: 2-5 seconds (model loading)
- Subsequent calls: Faster (caching)"

*Do a live demo to show timing*

---

### **Question 7: "Can you add more tools?"**

**Answer:**
"Yes, very easily. To add a tool:
1. Create a class in tools.py
2. Implement: name, description, run() method
3. Add to AVAILABLE_TOOLS dictionary
4. Agent can immediately use it

I can show you an example - [point to tools.py]"

---

### **Question 8: "What if the model gives wrong answers?"**

**Answer:**
"A few approaches:
1. Use a larger/better model (e.g., llama3.2:8b)
2. Improve the system prompt
3. Add more specific tools for the domain
4. Use chain-of-thought prompting

Current model (3B) is good for logic/tools but not expert knowledge."

---

### **Question 9: "How do you know what the agent is doing?"**

**Answer:**
"Complete transparency. You can see:
1. Every thought (reasoning)
2. Every action (tool used)
3. Every observation (tool output)
4. The final answer

That's the ReAct pattern - explainable and auditable."

*Show verbose output example*

---

### **Question 10: "Can this handle multi-turn conversations?"**

**Answer:**
"Yes! The agent keeps conversation history. Each turn:
1. Includes previous messages as context
2. Maintains consistency across turns
3. Can reference earlier in conversation

You can see it in action - ask a follow-up question in demo"

---

## Difficult Scenarios & How to Handle Them

### **If Ollama won't start:**
```powershell
# Kill any existing process
taskkill /f /im ollama.exe
# Restart
ollama serve
```

### **If model is slow:**
```powershell
# Switch to faster model
ollama pull llama3.2:1b
# Update config.py:
# inference_config.model = "llama3.2:1b"
```

### **If agent gives bad answer:**
- Explain it's a small model (3B params)
- Show it works for logic/tools
- Offer to try with larger model (8B)
- Don't oversell capabilities

### **If someone asks about training:**
- Model is pre-trained by Meta
- We're just using it (inference only)
- No fine-tuning in this setup
- Could add fine-tuning as extension

### **If denied internet/network access during demo:**
- Everything still works (fully local)
- Web search tool won't work
- Everything else works offline

---

## Backup Plans

**If agent crashes:**
```powershell
# Restart it
python agent.py
```

**If API crashes:**
```powershell
# Restart it
python api_server.py
```

**If no time for full demo:**
- Skip API Swagger demo
- Focus on agent reasoning
- Show code structure

**If asked for live coding:**
- Be ready to add a simple tool
- Keep tools.py open
- Add a tool that does something obvious
- Restart agent to show it works

---

## Talking Points to Emphasize

1. **"Fully Local"** - No external APIs, no data shared
2. **"Transparent"** - See every step of reasoning
3. **"Modular"** - Easy to add tools and extend
4. **"Fast to Setup"** - 30 minutes from zero
5. **"Production Foundation"** - Good architecture for scaling
6. **"Open Source"** - All code visible and auditable

---

## Time Management

```
0-2 min: Architecture overview
2-7 min: Agent demo (3-4 queries)
7-10 min: API demo
10-13 min: Code walkthrough
13-15 min: Q&A
```

**Adjust based on audience interest**

---

## Final Tips

- **Be honest**: "This model is 3B params, good for logic but not expert"
- **Show limitations**: Web search needs internet, no training capability yet
- **Offer extensions**: "We could add caching, monitoring, authentication..."
- **Keep it simple**: If they ask technical questions, slow down and explain
- **Stay confident**: You built this - you know it well!

Good luck! 🎤
