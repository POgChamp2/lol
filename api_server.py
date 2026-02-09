"""
API Server - FastAPI REST interface for the AI Agent
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import uvicorn

from config import api_config, inference_config
from agent import Agent, AgentResponse
from inference_client import OllamaClient, AsyncOllamaClient


# Pydantic models for API
class ChatRequest(BaseModel):
    """Request body for chat endpoint"""
    message: str = Field(..., description="User message", min_length=1)
    use_tools: bool = Field(True, description="Whether to enable tool use")
    model: Optional[str] = Field(None, description="Override model name")


class ChatResponse(BaseModel):
    """Response from chat endpoint"""
    response: str
    model: str
    steps: List[Dict[str, Any]] = []
    tokens_used: int = 0


class GenerateRequest(BaseModel):
    """Request for direct generation"""
    prompt: str = Field(..., min_length=1)
    system: Optional[str] = None
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(None, ge=1, le=4096)


class GenerateResponse(BaseModel):
    """Response from generate endpoint"""
    content: str
    model: str


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    ollama_available: bool
    model: str
    models_available: List[str]


class ModelsResponse(BaseModel):
    """Available models response"""
    models: List[str]
    current: str


# Create FastAPI app
app = FastAPI(
    title="AI Agent API",
    description="REST API for local AI Agent with Ollama inference",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=api_config.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global agent instance (per-request would be better for production)
agent = Agent(verbose=False)


@app.get("/", tags=["info"])
async def root():
    """API root - shows basic info"""
    return {
        "name": "AI Agent API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["info"])
async def health_check():
    """Check API and inference server health"""
    client = OllamaClient()
    available = client.is_available()
    models = client.list_models() if available else []
    
    return HealthResponse(
        status="healthy" if available else "degraded",
        ollama_available=available,
        model=inference_config.model,
        models_available=models
    )


@app.get("/models", response_model=ModelsResponse, tags=["info"])
async def list_models():
    """List available models on Ollama server"""
    client = OllamaClient()
    if not client.is_available():
        raise HTTPException(status_code=503, detail="Ollama server not available")
    
    models = client.list_models()
    return ModelsResponse(
        models=models,
        current=inference_config.model
    )


@app.post("/chat", response_model=ChatResponse, tags=["agent"])
async def chat(request: ChatRequest):
    """
    Chat with the AI agent
    
    - **message**: Your question or task
    - **use_tools**: Enable tool use (default: true)
    - **model**: Override the default model
    """
    # Update model if specified
    if request.model:
        agent.model = request.model
        agent.client = OllamaClient(model=request.model)
    
    if not agent.client.is_available():
        raise HTTPException(
            status_code=503,
            detail="Ollama server not available. Start with: ollama serve"
        )
    
    try:
        if request.use_tools:
            response = agent.run(request.message)
            return ChatResponse(
                response=response.output,
                model=agent.model,
                steps=[{
                    "thought": s.thought,
                    "action": s.action,
                    "action_input": s.action_input,
                    "observation": s.observation
                } for s in response.steps],
                tokens_used=response.total_tokens
            )
        else:
            response = agent.chat(request.message)
            return ChatResponse(
                response=response,
                model=agent.model,
                steps=[],
                tokens_used=0
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate", response_model=GenerateResponse, tags=["inference"])
async def generate(request: GenerateRequest):
    """
    Direct text generation without agent logic
    
    - **prompt**: The input prompt
    - **system**: Optional system prompt
    - **temperature**: Sampling temperature (0.0-2.0)
    - **max_tokens**: Maximum tokens to generate
    """
    client = AsyncOllamaClient()
    
    try:
        response = await client.generate(
            request.prompt,
            system=request.system,
            options={
                "temperature": request.temperature or inference_config.temperature,
                "num_predict": request.max_tokens or inference_config.max_tokens,
            }
        )
        return GenerateResponse(
            content=response.content,
            model=response.model
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/clear", tags=["agent"])
async def clear_history():
    """Clear agent conversation history"""
    agent.clear_history()
    return {"status": "history cleared"}


@app.get("/tools", tags=["agent"])
async def get_tools():
    """List available agent tools"""
    from tools import list_tools
    return {"tools": list_tools()}


def start_server(host: str = None, port: int = None, reload: bool = None):
    """Start the API server"""
    uvicorn.run(
        "api_server:app",
        host=host or api_config.host,
        port=port or api_config.port,
        reload=reload if reload is not None else api_config.reload
    )


if __name__ == "__main__":
    from rich.console import Console
    console = Console()
    
    console.print("[bold cyan]Starting AI Agent API Server[/bold cyan]")
    console.print(f"Server URL: http://localhost:{api_config.port}")
    console.print(f"API Docs: http://localhost:{api_config.port}/docs")
    console.print(f"Model: {inference_config.model}")
    console.print()
    
    start_server()
