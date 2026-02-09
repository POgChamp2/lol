"""
Example: Using the AI Agent
Demonstrates various capabilities of the local AI agent
"""
import sys
sys.path.insert(0, '..')

from agent import Agent
from inference_client import OllamaClient
from tools import run_tool


def main():
    print("=" * 50)
    print("AI Agent Examples")
    print("=" * 50)
    
    # Initialize client and check connection
    client = OllamaClient()
    
    if not client.is_available():
        print("\n❌ Error: Ollama server is not running!")
        print("\nTo start:")
        print("  1. Open a new terminal")
        print("  2. Run: ollama serve")
        print("  3. In another terminal: ollama pull llama3.2:3b")
        return
    
    print(f"\n✅ Connected to Ollama")
    print(f"📦 Available models: {', '.join(client.list_models())}")
    
    # Example 1: Simple generation
    print("\n" + "-" * 50)
    print("Example 1: Simple Text Generation")
    print("-" * 50)
    
    response = client.generate(
        "Explain what an AI agent is in 2 sentences."
    )
    print(f"Response: {response.content}")
    
    # Example 2: Using tools directly
    print("\n" + "-" * 50)
    print("Example 2: Using Tools Directly")
    print("-" * 50)
    
    # Calculator
    result = run_tool("calculator", "(10 * 5) + (3 ** 2)")
    print(f"Calculator: (10 * 5) + (3 ** 2) = {result.output}")
    
    # DateTime
    result = run_tool("datetime", "now")
    print(f"DateTime: {result.output}")
    
    # List directory
    result = run_tool("list_directory", ".")
    print(f"Files in current directory:\n{result.output[:300]}...")
    
    # Example 3: Agent with tool use
    print("\n" + "-" * 50)
    print("Example 3: Agent with Reasoning & Tools")
    print("-" * 50)
    
    agent = Agent(verbose=True)
    
    # Task that requires calculation
    response = agent.run("What is 15% of 250, and what day is today?")
    print(f"\nFinal Answer: {response.output}")
    print(f"Steps taken: {len(response.steps)}")
    
    # Example 4: Multi-turn conversation
    print("\n" + "-" * 50)
    print("Example 4: Multi-turn Chat")
    print("-" * 50)
    
    agent.clear_history()
    
    queries = [
        "My name is Alex.",
        "What's my name?",
        "Can you calculate 42 * 3 for me?"
    ]
    
    for query in queries:
        print(f"\nUser: {query}")
        response = agent.chat(query)
        print(f"Agent: {response}")
    
    # Example 5: Using the API (if server is running)
    print("\n" + "-" * 50)
    print("Example 5: API Usage (requires running api_server.py)")
    print("-" * 50)
    print("""
import httpx

# Send a chat message
response = httpx.post(
    "http://localhost:8000/chat",
    json={"message": "What time is it?", "use_tools": True}
)
print(response.json())

# Direct generation
response = httpx.post(
    "http://localhost:8000/generate", 
    json={"prompt": "Hello, how are you?"}
)
print(response.json())
""")
    
    print("\n" + "=" * 50)
    print("Examples complete!")
    print("=" * 50)


if __name__ == "__main__":
    main()
