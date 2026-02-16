"""
Configuration settings for the AI Agent and Inference Server
"""https://github.com/Harshal-SL
import oshttps://github.com/its-monishhh
from dataclasses import dataclasshttps://github.com/Kishanmc
from typing import Optional


@dataclass
class InferenceConfig:
    """Ollama inference server configuration"""
    base_url: str = "http://localhost:11434"
    model: str = "llama3.2:3b"  # Change based on your hardware
    temperature: float = 0.7
    max_tokens: int = 2048
    timeout: int = 120  # seconds
    
    # Model alternatives based on hardware:
    # - Low RAM (8GB):   "llama3.2:1b" or "phi3:mini"
    # - Medium (16GB):   "llama3.2:3b" or "mistral:7b"
    # - High (32GB+):    "llama3.2:8b" or "codellama:13b"


@dataclass
class AgentConfig:
    """AI Agent configuration"""
    max_iterations: int = 10
    verbose: bool = True
    return_intermediate_steps: bool = True
    
    # System prompt for the agent
    system_prompt: str = """You are a helpful AI assistant with access to various tools.
    
When given a task:
1. Think step by step about what needs to be done
2. Use the appropriate tools to gather information or perform actions
3. Provide a clear, concise response based on the results

Always be helpful, accurate, and honest. If you don't know something, say so."""


@dataclass  
class APIConfig:
    """FastAPI server configuration"""
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True
    cors_origins: list = None
    
    def __post_init__(self):
        if self.cors_origins is None:
            self.cors_origins = ["*"]


# Global configuration instances
inference_config = InferenceConfig()
agent_config = AgentConfig()
api_config = APIConfig()


def update_config_from_env():
    """Update configuration from environment variables"""
    if os.getenv("OLLAMA_BASE_URL"):
        inference_config.base_url = os.getenv("OLLAMA_BASE_URL")
    if os.getenv("OLLAMA_MODEL"):
        inference_config.model = os.getenv("OLLAMA_MODEL")
    if os.getenv("API_PORT"):
        api_config.port = int(os.getenv("API_PORT"))


# Load environment variables on import
try:
    from dotenv import load_dotenv
    load_dotenv()
    update_config_from_env()
except ImportError:
    pass
