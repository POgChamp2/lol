"""
AI Agent - Main agent logic with tool use and reasoning
Uses local Ollama inference server
"""
import re
import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

from config import inference_config, agent_config
from inference_client import OllamaClient, Message
from tools import AVAILABLE_TOOLS, run_tool, list_tools, ToolResult


@dataclass
class AgentStep:
    """Record of a single agent action"""
    thought: str
    action: Optional[str] = None
    action_input: Optional[str] = None
    observation: Optional[str] = None


@dataclass
class AgentResponse:
    """Final agent response"""
    output: str
    steps: List[AgentStep] = field(default_factory=list)
    total_tokens: int = 0


class Agent:
    """
    ReAct-style AI Agent with tool use
    
    The agent follows this pattern:
    1. Thought - reason about what to do
    2. Action - choose a tool to use
    3. Action Input - provide input for the tool
    4. Observation - see the tool result
    5. Repeat until task is complete
    6. Final Answer - provide the response
    
    Usage:
        agent = Agent()
        response = agent.run("What is the weather like?")
        print(response.output)
    """
    
    AGENT_PROMPT = """You are a helpful AI assistant with access to the following tools:

{tools}

To use a tool, respond EXACTLY in this format:
Thought: [your reasoning about what to do next]
Action: [the tool name to use]
Action Input: [the input for the tool]

After receiving observation, continue reasoning until you have a final answer.

When you have the final answer, respond EXACTLY:
Thought: [final reasoning]
Final Answer: [your complete response to the user]

IMPORTANT:
- Always start with a Thought
- Use tools when needed to gather information
- Be concise but thorough
- If a tool fails, try alternative approaches

Current conversation:
{history}

User: {input}

Begin:"""
    
    def __init__(
        self,
        model: str = None,
        max_iterations: int = None,
        verbose: bool = None
    ):
        self.model = model or inference_config.model
        self.max_iterations = max_iterations or agent_config.max_iterations
        self.verbose = verbose if verbose is not None else agent_config.verbose
        self.client = OllamaClient(model=self.model)
        self.history: List[Dict[str, str]] = []
    
    def _format_tools(self) -> str:
        """Format tool descriptions for the prompt"""
        lines = []
        for tool in list_tools():
            lines.append(f"- {tool['name']}: {tool['description']}")
        return "\n".join(lines)
    
    def _format_history(self) -> str:
        """Format conversation history"""
        if not self.history:
            return ""
        lines = []
        for msg in self.history[-6:]:  # Keep last 6 messages
            lines.append(f"{msg['role'].title()}: {msg['content']}")
        return "\n".join(lines)
    
    def _parse_response(self, response: str) -> Dict[str, Any]:
        """Parse agent response to extract thought, action, and final answer"""
        result = {
            "thought": "",
            "action": None,
            "action_input": "",
            "final_answer": None
        }
        
        # Extract thought
        thought_match = re.search(r'Thought:\s*(.+?)(?=Action:|Final Answer:|$)', response, re.DOTALL)
        if thought_match:
            result["thought"] = thought_match.group(1).strip()
        
        # Check for final answer
        final_match = re.search(r'Final Answer:\s*(.+?)$', response, re.DOTALL)
        if final_match:
            result["final_answer"] = final_match.group(1).strip()
            return result
        
        # Extract action
        action_match = re.search(r'Action:\s*(\w+)', response)
        if action_match:
            result["action"] = action_match.group(1).strip()
        
        # Extract action input
        input_match = re.search(r'Action Input:\s*(.+?)(?=Thought:|Action:|Final Answer:|$)', response, re.DOTALL)
        if input_match:
            result["action_input"] = input_match.group(1).strip()
        
        return result
    
    def _log(self, message: str, color: str = "white"):
        """Print log message if verbose"""
        if self.verbose:
            from rich.console import Console
            console = Console()
            console.print(f"[{color}]{message}[/{color}]")
    
    def run(self, user_input: str) -> AgentResponse:
        """
        Run the agent on user input
        
        Args:
            user_input: The user's question or task
            
        Returns:
            AgentResponse with output and reasoning steps
        """
        # Check server availability
        if not self.client.is_available():
            return AgentResponse(
                output="Error: Ollama server is not running. Start it with: ollama serve",
                steps=[]
            )
        
        steps: List[AgentStep] = []
        scratchpad = ""  # Accumulated reasoning
        total_tokens = 0
        
        self._log(f"🤖 Agent starting with model: {self.model}", "cyan")
        self._log(f"📝 User input: {user_input}", "blue")
        
        for iteration in range(self.max_iterations):
            self._log(f"\n--- Iteration {iteration + 1}/{self.max_iterations} ---", "yellow")
            
            # Build prompt
            prompt = self.AGENT_PROMPT.format(
                tools=self._format_tools(),
                history=self._format_history(),
                input=user_input
            )
            
            if scratchpad:
                prompt += "\n" + scratchpad
            
            # Get LLM response
            try:
                response = self.client.generate(
                    prompt,
                    temperature=inference_config.temperature
                )
                llm_output = response.content
                if response.eval_count:
                    total_tokens += response.eval_count
            except Exception as e:
                return AgentResponse(
                    output=f"Error calling inference server: {e}",
                    steps=steps
                )
            
            self._log(f"🧠 LLM Response:\n{llm_output}", "dim")
            
            # Parse response
            parsed = self._parse_response(llm_output)
            
            step = AgentStep(thought=parsed["thought"])
            
            # Check for final answer
            if parsed["final_answer"]:
                self._log(f"✅ Final Answer: {parsed['final_answer']}", "green")
                
                # Update history
                self.history.append({"role": "user", "content": user_input})
                self.history.append({"role": "assistant", "content": parsed["final_answer"]})
                
                return AgentResponse(
                    output=parsed["final_answer"],
                    steps=steps,
                    total_tokens=total_tokens
                )
            
            # Execute tool if specified
            if parsed["action"]:
                step.action = parsed["action"]
                step.action_input = parsed["action_input"]
                
                self._log(f"🔧 Action: {parsed['action']}", "magenta")
                self._log(f"📥 Input: {parsed['action_input']}", "magenta")
                
                # Run the tool
                tool_result = run_tool(parsed["action"], parsed["action_input"])
                
                observation = tool_result.output if tool_result.success else f"Error: {tool_result.error}"
                step.observation = observation
                
                self._log(f"👁 Observation: {observation[:200]}...", "cyan")
                
                # Add to scratchpad
                scratchpad += f"\nThought: {parsed['thought']}"
                scratchpad += f"\nAction: {parsed['action']}"
                scratchpad += f"\nAction Input: {parsed['action_input']}"
                scratchpad += f"\nObservation: {observation}"
            else:
                # No action specified, might be confused
                scratchpad += f"\nThought: {parsed['thought']}"
                scratchpad += "\nYou must either use a tool (Action + Action Input) or provide a Final Answer."
            
            steps.append(step)
        
        # Max iterations reached
        self._log("⚠️ Max iterations reached", "red")
        return AgentResponse(
            output="I was unable to complete the task within the allowed steps. Here's what I found:\n" + 
                   (steps[-1].observation if steps and steps[-1].observation else "No final result"),
            steps=steps,
            total_tokens=total_tokens
        )
    
    def chat(self, message: str) -> str:
        """Simple chat interface without tool use"""
        messages = [Message(role="system", content=agent_config.system_prompt)]
        
        for h in self.history[-10:]:
            messages.append(Message(role=h["role"], content=h["content"]))
        
        messages.append(Message(role="user", content=message))
        
        response = self.client.chat(messages)
        
        self.history.append({"role": "user", "content": message})
        self.history.append({"role": "assistant", "content": response.content})
        
        return response.content
    
    def clear_history(self):
        """Clear conversation history"""
        self.history = []


def main():
    """Interactive agent demo"""
    from rich.console import Console
    from rich.panel import Panel
    from rich.markdown import Markdown
    
    console = Console()
    
    console.print(Panel.fit(
        "[bold cyan]AI Agent Demo[/bold cyan]\n"
        "Type your questions or tasks. The agent will use tools as needed.\n"
        "Commands: 'quit' to exit, 'clear' to reset history",
        title="🤖 Local AI Agent"
    ))
    
    agent = Agent(verbose=True)
    
    # Check server
    if not agent.client.is_available():
        console.print("[red]Error: Ollama is not running![/red]")
        console.print("Start it with: [cyan]ollama serve[/cyan]")
        console.print(f"Then pull a model: [cyan]ollama pull {agent.model}[/cyan]")
        return
    
    console.print(f"[green]✓ Connected to Ollama, using model: {agent.model}[/green]\n")
    
    while True:
        try:
            user_input = console.input("[bold blue]You:[/bold blue] ")
        except (KeyboardInterrupt, EOFError):
            break
        
        if not user_input.strip():
            continue
        
        if user_input.lower() == 'quit':
            break
        
        if user_input.lower() == 'clear':
            agent.clear_history()
            console.print("[dim]History cleared[/dim]\n")
            continue
        
        response = agent.run(user_input)
        
        console.print("\n[bold green]Agent:[/bold green]")
        console.print(Markdown(response.output))
        console.print()


if __name__ == "__main__":
    main()
