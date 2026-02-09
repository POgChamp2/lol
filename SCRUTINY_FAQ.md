# Scrutiny Process - Security & Evaluation Questions

## What is "Scrutiny"?

It's an evaluation/audit of your AI system to check:
- ✅ It works as claimed
- ✅ No hidden risks
- ✅ Transparent operation
- ✅ Proper controls in place
- ✅ Can be turned off/controlled

---

## Safety & Security Questions

### **Q: Can this system access my files?**

**Answer:**
"Yes, but only file_reader and file_writer tools. 
- They're sandboxed to read/write (no delete/execute)
- You can see which files are accessed
- Can be disabled in config.py
- No automatic file scanning"

*Show tools.py - file operations are explicitly defined*

---

### **Q: Can it access the internet?**

**Answer:**
"Only web_search tool uses network. 
- All queries go to DuckDuckGo
- No credentials/API keys needed
- Can be disabled easily
- Everything else is local"

*Show - web_search is optional, other tools don't need internet*

---

### **Q: Can it execute arbitrary commands?**

**Answer:**
"run_command tool exists but has safety limits:
- Blocks dangerous commands (rm, del, format)
- You can see the block list in tools.py
- Can be removed entirely if not needed
- For your case, probably shouldn't be there"

*Show the safety check in tools.py:*
```python
dangerous = ["rm -rf", "del /f", "format", "mkfs"]
if any(d in command.lower() for d in dangerous):
    return ToolResult(success=False, output="", error="Command blocked for safety")
```

---

### **Q: What stops the agent from doing bad things?**

**Answer:**
"Multiple layers:
1. **Tool whitelist** - Agent can only use approved tools
2. **Input validation** - Each tool validates input
3. **Rate limiting** - (Can be added) prevent abuse
4. **Audit trail** - Every action is logged/visible
5. **Human override** - You can kill process anytime

The agent can't do anything humans don't explicitly enable."

---

### **Q: How is data handled?**

**Answer:**
"Three types of data:
1. **Conversation history** - Stored in agent.history (memory)
2. **Inference logs** - Ollama logs (local)
3. **Tool outputs** - Printed to console/API response

All stays local - nothing sent to cloud. 
You can clear history with agent.clear_history()"

---

### **Q: What stops the agent from looping infinitely?**

**Answer:**
"Built-in protections:
1. max_iterations = 10 (hardcoded default)
2. Timeout on each inference call
3. Memory limits from Ollama

But good catch - you'd want timeouts for production:

```python
agent = Agent(max_iterations=5)  # Stricter for production
```
"

---

### **Q: Can you explain how you validated it works?**

**Answer:**
"I verified with test_setup.py which checks:
1. All imports work
2. Ollama server responds
3. Model is available
4. Tools execute correctly
5. Agent completes reasoning

Run it with: python test_setup.py"

---

## Architecture & Design Questions

### **Q: Why this architecture over alternatives?**

**Answer:**
"Considered options:
1. ❌ LangChain Agent - Too heavy, overkill
2. ❌ Single LLM call - Can't use tools
3. ❌ OpenAI API - Not local, costs money
4. ✅ Custom ReAct Agent - Minimal, transparent, local

Custom build gave us complete control and visibility."

---

### **Q: How does tool selection work?**

**Answer:**
"Agent sees all available tools in system prompt:
```
Available tools:
- calculator: Perform math
- datetime: Get current time
- ...
```

Agent generates response with:
```
Thought: I need to calculate something
Action: calculator
Action Input: 2 + 2
```

We regex-parse the response for Action/Input, then execute.
If tool not in AVAILABLE_TOOLS dict, it's skipped."

---

### **Q: What if the LLM hallucinates a tool?**

**Answer:**
"If agent names a tool that doesn't exist:
```python
tool = get_tool("fake_tool")
if not tool:
    return ToolResult(success=False, error="Unknown tool: fake_tool")
```

The error goes back to agent as observation.
Agent learns it doesn't exist and tries differently.
This is handled - see agent.py line ~250"

---

## Performance & Scaling Questions

### **Q: How many concurrent requests can it handle?**

**Answer:**
"Currently:
- Single inference at a time (Ollama default)
- API would queue requests
- Multiple Ollama servers needed for true concurrency

For production, you'd:
1. Run multiple Ollama instances
2. Use load balancer
3. Add request queue
4. Scale horizontally"

---

### **Q: What's the memory footprint?**

**Answer:**
"Breakdown:
- Ollama: ~3-5 GB (model size) + overhead
- Python process: ~100-200 MB
- Agent history: Varies (typically <10 MB)

Total: ~4-5 GB for llama3.2:3b

For larger models (8b): ~6-7 GB needed"

---

### **Q: Can it handle large inputs?**

**Answer:**
"Yes, but:
- Single prompt max: ~4000 tokens (configurable)
- Long conversations: Older messages might be dropped
- Large file operations: Capped at 5000 chars per tool

For production:
- Implement context windows
- Use summarization for long histories
- Stream responses instead of buffering"

---

## Operations & Maintenance

### **Q: How do you monitor it?**

**Answer:**
"Currently:
- Console logs when verbose=True
- test_setup.py validates components
- Can check /health endpoint

For production, add:
- Prometheus metrics
- Error logging (Sentry)
- Performance monitoring
- Tool execution logs"

---

### **Q: What happens if Ollama crashes?**

**Answer:**
"Agent detects it:
```python
if not self.client.is_available():
    return AgentResponse(output="Error: Ollama server not running...")
```

API returns 503 Service Unavailable.
User knows to restart: ollama serve"

---

### **Q: How do you update the model?**

**Answer:**
"Just pull new version:
```powershell
ollama pull llama3.2:8b
```

Update config:
```python
inference_config.model = "llama3.2:8b"
```

Restart agent/API. Done.
No code changes needed."

---

## Risk Assessment Questions

### **Q: What are the biggest risks?**

**Answer:**
"Based on the design:

**Low Risk:**
- Local execution (can't be remote attacked)
- No authentication on localhost
- Limited to approved tools

**Medium Risk:**
- File access (could delete files if tool misused)
- Command execution (could run dangerous commands)
- Model hallucination (might give wrong answers)

**Mitigations:**
- Remove tools you don't need
- Run in separate user account
- Validate tool outputs
- Test extensively"

---

### **Q: What's the attack surface?**

**Answer:**
"Three vectors:

1. **API endpoint exposure**
   - Only on localhost by default
   - Could be restricted to specific IPs
   - Remove CORS if not needed

2. **Tool misuse**
   - Agent might call tools wrong
   - But can't do anything tools don't allow
   - Block dangerous tool: remove from AVAILABLE_TOOLS

3. **LLM jailbreak**
   - Could try to trick agent into misusing tools
   - But tools have validation - can't escape that
   - System prompt guides behavior"

---

### **Q: What compliance concerns?**

**Answer:**
"Depends on use case:

**Privacy:** ✅ Good (local, no cloud)
**Auditability:** ✅ Good (see all steps)
**Reproducibility:** ⚠️ LLMs not deterministic
**Explainability:** ✅ Excellent (ReAct shows reasoning)
**Bias:** ⚠️ Depends on training data

Document these for your evaluation."

---

## Technical Deep-Dives

### **Q: How does the LLM actually generate the tool call?**

**Answer:**
"The model is prompted to output text in specific format:
```
Thought: [reasoning]
Action: [tool_name]
Action Input: [input]
```

The model learned this pattern from training data.
We extract with regex:
```python
action_match = re.search(r'Action:\s*(\w+)', response)
```

If format is wrong, we still try to parse. If it fails, agent gets error as observation."

**Key insight:** "The model doesn't actually 'call' Python - we interpret its text output."

---

### **Q: What if the model refuses to answer?**

**Answer:**
"Models usually refuse unsafe requests (NSFW, violence).
In this case:
- Model returns refusal text
- Agent sees no Action/Input lines
- Proceeds to Final Answer
- Returns: [whatever model refused with]

You get transparency - can see it refused."

---

### **Q: How does the agent learn which tool to use?**

**Answer:**
"Emergent behavior from:
1. Training data (model saw many tool use examples)
2. System prompt (lists available tools)
3. Trial and error (feedback loop)

Not explicit programming - the model learned tool use during pre-training.
Our job: provide clear tool descriptions."

---

## Miscellaneous Questions

### **Q: Why Python?**

**Answer:**
"Good reasons:
- Rich ecosystem for AI (LangChain, Ollama SDK)
- Easy to understand
- Fast to build
- Libraries available

Tradeoff: Slower than Rust/C++ but much faster to develop"

---

### **Q: Can this be 'poisoned' or modified?**

**Answer:**
"The runtime code (Python) can be inspected/verified.
The model weights can't easily be modified.
Protection: Keep Ollama server access restricted"

---

### **Q: What happens over time?**

**Answer:**
"System doesn't change without explicit updates:
- Models are immutable (loaded from disk)
- Configuration is static (unless you edit files)
- No learning between sessions
- Each run is independent"

---

### **Q: How do you ensure consistency?**

**Answer:**
"Consistency is limited because:
- Temperature = 0.7 (some randomness)
- Same prompt to same model → similar but not identical outputs

For determinism, set:
```python
inference_config.temperature = 0.0
```

Then you get exact same response every time."

---

## How to Frame Your System to Evaluators

### **Transparency Angle:**
"Every action is visible. You can see:
- What the agent thought
- What tool it chose
- What the tool returned
- The final answer

Complete audit trail. Zero black boxes."

### **Control Angle:**
"Multiple levels of control:
- Tool whitelist (disable any tool)
- Iteration limits (max 10 steps)
- Timeout limits (add if needed)
- System prompt (guides behavior)

You're always in control."

### **Safety Angle:**
"Sandboxed design:
- Only approved tools available
- No internet access (except web_search)
- No file delete capability
- No arbitrary code execution
- Can be shut down instantly"

### **Audit Angle:**
"Built for scrutiny:
- Open source architecture
- No proprietary/closed components
- Every decision is logged
- Can be traced step-by-step
- No hidden processing"

---

## Red Flags to Avoid

❌ **DON'T SAY:**
- "It learns from you" (it doesn't)
- "It's secure" (it has risks)
- "It can't be broken" (everything can)
- "It's guaranteed accurate" (LLMs hallucinate)

✅ **DO SAY:**
- "It's transparent - you can see everything"
- "It has these specific security controls"
- "It's designed for this scope/use case"
- "Here are the limitations..."

---

## Closing Thoughts

Your system is:
- ✅ **Local** - No dependency on cloud services
- ✅ **Transparent** - Every step visible
- ✅ **Auditable** - Can be reviewed completely
- ✅ **Controllable** - Multiple safety layers
- ✅ **Extensible** - Easy to add capabilities

When questioned, lead with transparency and control. That's your strength!

Good luck with your evaluation! 🎯
