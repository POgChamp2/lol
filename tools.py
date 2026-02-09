"""
Agent Tools - Capabilities for the AI Agent
Add custom tools here to extend agent functionality
"""
import os
import json
import math
from datetime import datetime
from typing import Optional, Dict, Any, List
from dataclasses import dataclass


@dataclass
class ToolResult:
    """Standard result format for tools"""
    success: bool
    output: str
    error: Optional[str] = None


class Calculator:
    """Mathematical calculation tool"""
    
    name = "calculator"
    description = "Perform mathematical calculations. Input should be a mathematical expression."
    
    @staticmethod
    def run(expression: str) -> ToolResult:
        """
        Evaluate a mathematical expression safely
        
        Args:
            expression: Math expression like "2 + 2" or "sin(3.14)"
        """
        try:
            # Safe math functions
            safe_dict = {
                "abs": abs, "round": round, "min": min, "max": max,
                "sum": sum, "pow": pow, "len": len,
                "sin": math.sin, "cos": math.cos, "tan": math.tan,
                "sqrt": math.sqrt, "log": math.log, "log10": math.log10,
                "exp": math.exp, "pi": math.pi, "e": math.e,
                "floor": math.floor, "ceil": math.ceil,
            }
            
            result = eval(expression, {"__builtins__": {}}, safe_dict)
            return ToolResult(success=True, output=str(result))
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))


class FileReader:
    """File reading tool"""
    
    name = "file_reader"
    description = "Read contents of a file. Input should be the file path."
    
    @staticmethod
    def run(file_path: str) -> ToolResult:
        """Read a file and return its contents"""
        try:
            if not os.path.exists(file_path):
                return ToolResult(success=False, output="", error=f"File not found: {file_path}")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Truncate if too long
            if len(content) > 5000:
                content = content[:5000] + "\n... [truncated]"
            
            return ToolResult(success=True, output=content)
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))


class FileWriter:
    """File writing tool"""
    
    name = "file_writer"
    description = "Write content to a file. Input should be JSON with 'path' and 'content' keys."
    
    @staticmethod
    def run(input_json: str) -> ToolResult:
        """Write content to a file"""
        try:
            data = json.loads(input_json)
            path = data.get("path")
            content = data.get("content")
            
            if not path or content is None:
                return ToolResult(success=False, output="", error="Missing 'path' or 'content'")
            
            # Create directory if needed
            os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
            
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return ToolResult(success=True, output=f"Successfully wrote to {path}")
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))


class DirectoryLister:
    """Directory listing tool"""
    
    name = "list_directory"
    description = "List files and folders in a directory. Input should be the directory path."
    
    @staticmethod
    def run(dir_path: str = ".") -> ToolResult:
        """List contents of a directory"""
        try:
            if not os.path.exists(dir_path):
                return ToolResult(success=False, output="", error=f"Directory not found: {dir_path}")
            
            items = os.listdir(dir_path)
            result = []
            for item in items[:50]:  # Limit to 50 items
                full_path = os.path.join(dir_path, item)
                item_type = "📁" if os.path.isdir(full_path) else "📄"
                result.append(f"{item_type} {item}")
            
            if len(items) > 50:
                result.append(f"... and {len(items) - 50} more items")
            
            return ToolResult(success=True, output="\n".join(result))
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))


class WebSearch:
    """Web search tool using DuckDuckGo"""
    
    name = "web_search"
    description = "Search the web for information. Input should be the search query."
    
    @staticmethod
    def run(query: str, max_results: int = 5) -> ToolResult:
        """Search the web using DuckDuckGo"""
        try:
            from ddgs import DDGS
            
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
            
            if not results:
                return ToolResult(success=True, output="No results found")
            
            output = []
            for r in results:
                output.append(f"**{r['title']}**")
                output.append(f"{r['body']}")
                output.append(f"URL: {r['href']}\n")
            
            return ToolResult(success=True, output="\n".join(output))
        except ImportError:
            return ToolResult(
                success=False, output="",
                error="ddgs not installed. Run: pip install ddgs"
            )
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))


class DateTime:
    """Date and time tool"""
    
    name = "datetime"
    description = "Get current date and time information. Input can be 'now', 'date', or 'time'."
    
    @staticmethod
    def run(query: str = "now") -> ToolResult:
        """Get date/time information"""
        try:
            now = datetime.now()
            
            if query.lower() == "date":
                output = now.strftime("%Y-%m-%d")
            elif query.lower() == "time":
                output = now.strftime("%H:%M:%S")
            else:
                output = now.strftime("%Y-%m-%d %H:%M:%S")
            
            return ToolResult(success=True, output=output)
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))


class CommandRunner:
    """Execute shell commands (use with caution!)"""
    
    name = "run_command"
    description = "Execute a shell command. Input should be the command to run. Use carefully!"
    
    @staticmethod
    def run(command: str) -> ToolResult:
        """Execute a shell command"""
        import subprocess
        
        # Safety: prevent dangerous commands
        dangerous = ["rm -rf", "del /f", "format", "mkfs", ":(){", "fork bomb"]
        if any(d in command.lower() for d in dangerous):
            return ToolResult(success=False, output="", error="Command blocked for safety")
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = result.stdout
            if result.stderr:
                output += f"\nSTDERR: {result.stderr}"
            
            return ToolResult(
                success=result.returncode == 0,
                output=output[:5000],  # Truncate if too long
                error=None if result.returncode == 0 else f"Exit code: {result.returncode}"
            )
        except subprocess.TimeoutExpired:
            return ToolResult(success=False, output="", error="Command timed out after 30s")
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))


class JSONParser:
    """JSON parsing and manipulation tool"""
    
    name = "json_parser"
    description = "Parse and query JSON data. Input should be JSON with 'data' and optional 'query' (JSONPath-like)."
    
    @staticmethod
    def run(input_str: str) -> ToolResult:
        """Parse JSON and optionally query it"""
        try:
            data = json.loads(input_str)
            
            if isinstance(data, dict) and "data" in data:
                json_data = data["data"]
                query = data.get("query")
                
                if query:
                    # Simple key access
                    for key in query.split("."):
                        if isinstance(json_data, dict):
                            json_data = json_data.get(key)
                        elif isinstance(json_data, list) and key.isdigit():
                            json_data = json_data[int(key)]
                        else:
                            return ToolResult(success=False, output="", error=f"Invalid path: {query}")
                
                return ToolResult(success=True, output=json.dumps(json_data, indent=2))
            
            return ToolResult(success=True, output=json.dumps(data, indent=2))
        except json.JSONDecodeError as e:
            return ToolResult(success=False, output="", error=f"Invalid JSON: {e}")
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))


# Tool registry
AVAILABLE_TOOLS = {
    "calculator": Calculator,
    "file_reader": FileReader,
    "file_writer": FileWriter,
    "list_directory": DirectoryLister,
    "web_search": WebSearch,
    "datetime": DateTime,
    "run_command": CommandRunner,
    "json_parser": JSONParser,
}


def get_tool(name: str):
    """Get a tool by name"""
    return AVAILABLE_TOOLS.get(name)


def list_tools() -> List[Dict[str, str]]:
    """List all available tools with descriptions"""
    return [
        {"name": tool.name, "description": tool.description}
        for tool in AVAILABLE_TOOLS.values()
    ]


def run_tool(name: str, input_str: str) -> ToolResult:
    """Run a tool by name with given input"""
    tool = get_tool(name)
    if not tool:
        return ToolResult(success=False, output="", error=f"Unknown tool: {name}")
    return tool.run(input_str)


# Test tools
if __name__ == "__main__":
    from rich.console import Console
    from rich.table import Table
    
    console = Console()
    
    console.print("[bold blue]Available Agent Tools[/bold blue]\n")
    
    table = Table(title="Tools")
    table.add_column("Name", style="cyan")
    table.add_column("Description", style="green")
    
    for tool in list_tools():
        table.add_row(tool["name"], tool["description"])
    
    console.print(table)
    
    console.print("\n[bold]Testing tools:[/bold]")
    
    # Test calculator
    result = run_tool("calculator", "2 + 2 * 3")
    console.print(f"calculator('2 + 2 * 3') = {result.output}")
    
    # Test datetime
    result = run_tool("datetime", "now")
    console.print(f"datetime('now') = {result.output}")
    
    # Test directory
    result = run_tool("list_directory", ".")
    console.print(f"list_directory('.'):\n{result.output[:200]}...")
