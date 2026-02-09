"""
Inference Client - Wrapper for Ollama API
Provides clean interface for local LLM inference
"""
import httpx
from typing import Generator, Optional, Dict, Any, List
from dataclasses import dataclass
import json

from config import inference_config


@dataclass
class Message:
    """Chat message structure"""
    role: str  # "user", "assistant", or "system"
    content: str


@dataclass
class InferenceResponse:
    """Response from inference server"""
    content: str
    model: str
    total_duration: Optional[int] = None
    eval_count: Optional[int] = None
    done: bool = True


class OllamaClient:
    """
    Client for Ollama inference server
    
    Usage:
        client = OllamaClient()
        response = client.generate("What is Python?")
        print(response.content)
    """
    
    def __init__(
        self,
        base_url: str = None,
        model: str = None,
        timeout: int = None
    ):
        self.base_url = base_url or inference_config.base_url
        self.model = model or inference_config.model
        self.timeout = timeout or inference_config.timeout
        self._client = httpx.Client(timeout=self.timeout)
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self._client.close()
    
    def is_available(self) -> bool:
        """Check if Ollama server is running"""
        try:
            response = self._client.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except Exception:
            return False
    
    def list_models(self) -> List[str]:
        """List available models on the server"""
        try:
            response = self._client.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                data = response.json()
                return [m["name"] for m in data.get("models", [])]
        except Exception:
            pass
        return []
    
    def generate(
        self,
        prompt: str,
        system: str = None,
        temperature: float = None,
        max_tokens: int = None,
        **kwargs
    ) -> InferenceResponse:
        """
        Generate text completion
        
        Args:
            prompt: The input prompt
            system: Optional system prompt
            temperature: Sampling temperature (0.0 - 1.0)
            max_tokens: Maximum tokens to generate
            
        Returns:
            InferenceResponse with generated content
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature or inference_config.temperature,
                "num_predict": max_tokens or inference_config.max_tokens,
            }
        }
        
        if system:
            payload["system"] = system
        
        payload.update(kwargs)
        
        response = self._client.post(
            f"{self.base_url}/api/generate",
            json=payload
        )
        response.raise_for_status()
        data = response.json()
        
        return InferenceResponse(
            content=data.get("response", ""),
            model=data.get("model", self.model),
            total_duration=data.get("total_duration"),
            eval_count=data.get("eval_count"),
            done=data.get("done", True)
        )
    
    def chat(
        self,
        messages: List[Message],
        temperature: float = None,
        max_tokens: int = None,
        **kwargs
    ) -> InferenceResponse:
        """
        Multi-turn chat completion
        
        Args:
            messages: List of Message objects
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            
        Returns:
            InferenceResponse with assistant's reply
        """
        payload = {
            "model": self.model,
            "messages": [
                {"role": m.role, "content": m.content} for m in messages
            ],
            "stream": False,
            "options": {
                "temperature": temperature or inference_config.temperature,
                "num_predict": max_tokens or inference_config.max_tokens,
            }
        }
        
        payload.update(kwargs)
        
        response = self._client.post(
            f"{self.base_url}/api/chat",
            json=payload
        )
        response.raise_for_status()
        data = response.json()
        
        return InferenceResponse(
            content=data.get("message", {}).get("content", ""),
            model=data.get("model", self.model),
            total_duration=data.get("total_duration"),
            eval_count=data.get("eval_count"),
            done=data.get("done", True)
        )
    
    def stream_generate(
        self,
        prompt: str,
        system: str = None,
        **kwargs
    ) -> Generator[str, None, None]:
        """
        Stream text generation token by token
        
        Args:
            prompt: The input prompt
            system: Optional system prompt
            
        Yields:
            Generated tokens as they arrive
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": True,
            "options": {
                "temperature": inference_config.temperature,
                "num_predict": inference_config.max_tokens,
            }
        }
        
        if system:
            payload["system"] = system
        
        with self._client.stream(
            "POST",
            f"{self.base_url}/api/generate",
            json=payload
        ) as response:
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    if "response" in data:
                        yield data["response"]
                    if data.get("done"):
                        break


class AsyncOllamaClient:
    """Async version of Ollama client for use with FastAPI"""
    
    def __init__(
        self,
        base_url: str = None,
        model: str = None,
        timeout: int = None
    ):
        self.base_url = base_url or inference_config.base_url
        self.model = model or inference_config.model
        self.timeout = timeout or inference_config.timeout
    
    async def generate(self, prompt: str, **kwargs) -> InferenceResponse:
        """Async text generation"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": inference_config.temperature,
                    "num_predict": inference_config.max_tokens,
                }
            }
            payload.update(kwargs)
            
            response = await client.post(
                f"{self.base_url}/api/generate",
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            
            return InferenceResponse(
                content=data.get("response", ""),
                model=data.get("model", self.model),
                total_duration=data.get("total_duration"),
                eval_count=data.get("eval_count")
            )
    
    async def chat(self, messages: List[Message], **kwargs) -> InferenceResponse:
        """Async chat completion"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            payload = {
                "model": self.model,
                "messages": [
                    {"role": m.role, "content": m.content} for m in messages
                ],
                "stream": False,
                "options": {
                    "temperature": inference_config.temperature,
                    "num_predict": inference_config.max_tokens,
                }
            }
            payload.update(kwargs)
            
            response = await client.post(
                f"{self.base_url}/api/chat",
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            
            return InferenceResponse(
                content=data.get("message", {}).get("content", ""),
                model=data.get("model", self.model),
                total_duration=data.get("total_duration"),
                eval_count=data.get("eval_count")
            )


# Quick test
if __name__ == "__main__":
    from rich.console import Console
    console = Console()
    
    console.print("[bold blue]Testing Ollama Inference Client[/bold blue]")
    
    client = OllamaClient()
    
    if not client.is_available():
        console.print("[red]Error: Ollama server is not running![/red]")
        console.print("Start it with: ollama serve")
        exit(1)
    
    console.print(f"[green]✓ Connected to {client.base_url}[/green]")
    
    models = client.list_models()
    if models:
        console.print(f"[green]✓ Available models: {', '.join(models)}[/green]")
    else:
        console.print("[yellow]No models found. Pull one with: ollama pull llama3.2:3b[/yellow]")
        exit(1)
    
    console.print(f"\n[cyan]Testing generation with {client.model}...[/cyan]")
    response = client.generate("What is 2 + 2? Reply in one word.")
    console.print(f"[green]Response: {response.content}[/green]")
