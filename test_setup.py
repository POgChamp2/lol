"""
Test script to verify setup is working correctly
Run this after setup to confirm everything is configured
"""
import sys

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    try:
        from config import inference_config, agent_config, api_config
        print("  ✓ config.py")
        
        from inference_client import OllamaClient, Message, InferenceResponse
        print("  ✓ inference_client.py")
        
        from tools import AVAILABLE_TOOLS, run_tool, list_tools
        print("  ✓ tools.py")
        
        from agent import Agent, AgentResponse
        print("  ✓ agent.py")
        
        return True
    except ImportError as e:
        print(f"  ✗ Import error: {e}")
        return False


def test_ollama_connection():
    """Test connection to Ollama server"""
    print("\nTesting Ollama connection...")
    from inference_client import OllamaClient
    
    client = OllamaClient()
    if client.is_available():
        print("  ✓ Ollama server is running")
        
        models = client.list_models()
        if models:
            print(f"  ✓ Models available: {', '.join(models[:3])}")
            return True
        else:
            print("  ✗ No models found. Run: ollama pull llama3.2:3b")
            return False
    else:
        print("  ✗ Cannot connect to Ollama server")
        print("    Start it with: ollama serve")
        return False


def test_tools():
    """Test that tools work"""
    print("\nTesting tools...")
    from tools import run_tool
    
    # Test calculator
    result = run_tool("calculator", "2 + 2")
    if result.success and result.output == "4":
        print("  ✓ Calculator tool working")
    else:
        print(f"  ✗ Calculator failed: {result.error}")
        return False
    
    # Test datetime
    result = run_tool("datetime", "now")
    if result.success:
        print("  ✓ DateTime tool working")
    else:
        print(f"  ✗ DateTime failed: {result.error}")
        return False
    
    # Test directory listing
    result = run_tool("list_directory", ".")
    if result.success:
        print("  ✓ Directory listing working")
    else:
        print(f"  ✗ Directory listing failed: {result.error}")
        return False
    
    return True


def test_inference():
    """Test basic inference"""
    print("\nTesting inference...")
    from inference_client import OllamaClient
    
    client = OllamaClient()
    if not client.is_available():
        print("  ⊘ Skipped (Ollama not available)")
        return None
    
    try:
        response = client.generate("Say 'test passed' and nothing else.")
        if response.content and len(response.content) > 0:
            print(f"  ✓ Inference working: '{response.content[:50]}...'")
            return True
        else:
            print("  ✗ Empty response from model")
            return False
    except Exception as e:
        print(f"  ✗ Inference error: {e}")
        return False


def test_agent():
    """Test agent functionality"""
    print("\nTesting agent...")
    from agent import Agent
    
    agent = Agent(verbose=False)
    
    if not agent.client.is_available():
        print("  ⊘ Skipped (Ollama not available)")
        return None
    
    try:
        # Simple test that uses calculator tool
        response = agent.run("What is 5 times 7? Use the calculator tool.")
        
        if response.output and "35" in response.output:
            print(f"  ✓ Agent working with tools")
            return True
        elif response.output:
            print(f"  ⚠ Agent responded but may not have used tools correctly")
            print(f"    Response: {response.output[:100]}...")
            return True
        else:
            print("  ✗ Agent returned empty response")
            return False
    except Exception as e:
        print(f"  ✗ Agent error: {e}")
        return False


def main():
    print("=" * 50)
    print("AI Agent Setup Verification")
    print("=" * 50)
    
    results = {}
    
    # Run tests
    results["imports"] = test_imports()
    results["tools"] = test_tools()
    results["ollama"] = test_ollama_connection()
    results["inference"] = test_inference()
    results["agent"] = test_agent()
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    
    passed = 0
    failed = 0
    skipped = 0
    
    for name, result in results.items():
        if result is True:
            status = "✓ PASS"
            passed += 1
        elif result is False:
            status = "✗ FAIL"
            failed += 1
        else:
            status = "⊘ SKIP"
            skipped += 1
        print(f"  {name}: {status}")
    
    print()
    print(f"Passed: {passed}, Failed: {failed}, Skipped: {skipped}")
    
    if failed == 0:
        print("\n🎉 All tests passed! Your setup is ready.")
        return 0
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
