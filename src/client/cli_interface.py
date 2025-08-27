"""Interactive CLI interface for the MCP file manager client."""

import asyncio
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Try importing rich and click with fallbacks
try:
    import click
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.syntax import Syntax
    from rich.json import JSON
    from rich.prompt import Prompt, Confirm
    from rich.progress import Progress, SpinnerColumn, TextColumn
    RICH_AVAILABLE = True
except ImportError:
    print("⚠️  Rich/Click packages not installed. Using simplified interface.")
    print("   To install: pip install rich click")
    RICH_AVAILABLE = False

try:
    from .file_manager_client import FileManagerClient, SimpleFallbackClient, MCP_CLIENT_AVAILABLE
except ImportError:
    # Handle direct execution
    sys.path.insert(0, str(Path(__file__).parent))
    from file_manager_client import FileManagerClient, SimpleFallbackClient, MCP_CLIENT_AVAILABLE

try:
    from ..utils.logging_config import setup_logging, get_logger
except ImportError:
    try:
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from utils.logging_config import setup_logging, get_logger
    except ImportError:
        # Fallback logging
        import logging
        def setup_logging(level="INFO", log_file=None, enable_console=True):
            logging.basicConfig(level=getattr(logging, level), format='%(asctime)s - %(levelname)s - %(message)s')
        def get_logger(name):
            return logging.getLogger(name)

logger = get_logger(__name__)

# Setup console with fallback
if RICH_AVAILABLE:
    console = Console()
else:
    # Simple fallback console
    class SimpleConsole:
        def print(self, *args, **kwargs):
            print(*args)
        def rule(self, title=""):
            print("=" * 50 + f" {title} " + "=" * 50)
    console = SimpleConsole()


class MCPCliInterface:
    """Interactive CLI interface for MCP file manager client."""
    
    def __init__(self, client: FileManagerClient):
        """Initialize CLI interface.
        
        Args:
            client: MCP client instance
        """
        self.client = client
        self.current_path = Path.cwd()
    
    async def run_interactive_session(self) -> None:
        """Run an interactive CLI session."""
        console.print(Panel("MCP File Manager Interactive CLI", style="bold blue"))
        console.print("Type 'help' for available commands or 'quit' to exit.\n")
        
        while True:
            try:
                # Get user input
                command = Prompt.ask("[bold green]mcp>[/bold green]")
                
                if command.lower() in ['quit', 'exit', 'q']:
                    break
                elif command.lower() in ['help', 'h']:
                    self.show_help()
                elif command.strip() == '':
                    continue
                else:
                    await self.execute_command(command)
                    
            except KeyboardInterrupt:
                console.print("\n[yellow]Use 'quit' or 'exit' to leave the CLI.[/yellow]")
            except EOFError:
                break
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")
        
        console.print("\n[blue]Goodbye![/blue]")
    
    def show_help(self) -> None:
        """Show help information."""
        help_text = """
[bold blue]Available Commands:[/bold blue]

[yellow]Resource Operations:[/yellow]
  list-resources              - List all available resources
  get-resource <uri>         - Get resource contents
  explore <path>             - Explore directory structure
  config-discover <path>     - Discover configuration files
  logs-discover <path>       - Discover log files

[yellow]File Operations:[/yellow]
  ls [path]                  - List directory contents
  read <file>                - Read file contents
  create <file> <content>    - Create a new file
  search <pattern> [path]    - Search for files
  analyze <file>             - Analyze text file

[yellow]Tool Operations:[/yellow]
  list-tools                 - List all available tools
  call-tool <name> <args>    - Call a tool with JSON arguments

[yellow]Prompt Operations:[/yellow]
  list-prompts               - List all available prompts
  get-prompt <name> <args>   - Get a prompt with arguments

[yellow]Utility:[/yellow]
  pwd                        - Show current working directory
  cd <path>                  - Change current directory
  help                       - Show this help
  quit                       - Exit the CLI

[dim]Examples:[/dim]
  ls /tmp
  read myfile.txt
  create test.txt "Hello World"
  search "*.py" src/
  call-tool file_create '{"path": "test.txt", "content": "Hello"}'
        """
        console.print(help_text)
    
    async def execute_command(self, command: str) -> None:
        """Execute a command.
        
        Args:
            command: Command string to execute
        """
        parts = command.strip().split()
        if not parts:
            return
        
        cmd = parts[0].lower()
        args = parts[1:]
        
        try:
            # Resource commands
            if cmd == "list-resources":
                await self.cmd_list_resources()
            elif cmd == "get-resource" and args:
                await self.cmd_get_resource(args[0])
            elif cmd == "explore":
                path = args[0] if args else str(self.current_path)
                await self.cmd_explore_directory(path)
            elif cmd == "config-discover":
                path = args[0] if args else str(self.current_path)
                await self.cmd_discover_configs(path)
            elif cmd == "logs-discover":
                path = args[0] if args else str(self.current_path)
                await self.cmd_discover_logs(path)
            
            # File operations
            elif cmd in ["ls", "list"]:
                path = args[0] if args else str(self.current_path)
                await self.cmd_list_directory(path)
            elif cmd == "read" and args:
                await self.cmd_read_file(args[0])
            elif cmd == "create" and len(args) >= 2:
                content = " ".join(args[1:])
                await self.cmd_create_file(args[0], content)
            elif cmd == "search" and args:
                pattern = args[0]
                path = args[1] if len(args) > 1 else str(self.current_path)
                await self.cmd_search_files(pattern, path)
            elif cmd == "analyze" and args:
                await self.cmd_analyze_text(args[0])
            
            # Tool operations
            elif cmd == "list-tools":
                await self.cmd_list_tools()
            elif cmd == "call-tool" and len(args) >= 2:
                tool_name = args[0]
                tool_args = json.loads(" ".join(args[1:]))
                await self.cmd_call_tool(tool_name, tool_args)
            
            # Prompt operations
            elif cmd == "list-prompts":
                await self.cmd_list_prompts()
            elif cmd == "get-prompt" and len(args) >= 2:
                prompt_name = args[0]
                prompt_args = json.loads(" ".join(args[1:]))
                await self.cmd_get_prompt(prompt_name, prompt_args)
            
            # Utility commands
            elif cmd == "pwd":
                console.print(f"[blue]{self.current_path}[/blue]")
            elif cmd == "cd":
                if args:
                    new_path = Path(args[0])
                    if new_path.is_absolute():
                        self.current_path = new_path
                    else:
                        self.current_path = self.current_path / new_path
                    self.current_path = self.current_path.resolve()
                console.print(f"[blue]Changed to: {self.current_path}[/blue]")
            
            else:
                console.print(f"[red]Unknown command: {cmd}[/red]")
                console.print("Type 'help' for available commands.")
                
        except json.JSONDecodeError as e:
            console.print(f"[red]Invalid JSON in arguments: {e}[/red]")
        except Exception as e:
            console.print(f"[red]Command error: {e}[/red]")
    
    async def cmd_list_resources(self) -> None:
        """List all available resources."""
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
            task = progress.add_task("Loading resources...", total=None)
            resources = await self.client.list_resources()
        
        table = Table(title="Available Resources")
        table.add_column("Name", style="cyan")
        table.add_column("Description", style="magenta")
        table.add_column("URI", style="dim")
        
        for resource in resources:
            table.add_row(resource.name, resource.description, resource.uri)
        
        console.print(table)
    
    async def cmd_get_resource(self, uri: str) -> None:
        """Get resource contents."""
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
            task = progress.add_task(f"Getting resource: {uri}...", total=None)
            contents = await self.client.get_resource(uri)
        
        if hasattr(contents, 'text'):
            try:
                data = json.loads(contents.text)
                console.print(JSON.from_data(data))
            except json.JSONDecodeError:
                console.print(contents.text)
        else:
            console.print("[red]Resource contents not in expected format[/red]")
    
    async def cmd_explore_directory(self, path: str) -> None:
        """Explore directory structure."""
        try:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
                task = progress.add_task(f"Exploring: {path}...", total=None)
                data = await self.client.get_file_explorer_resource("tree", path, depth=2)
            
            console.print(Panel(f"Directory Tree: {path}", style="bold blue"))
            self._print_directory_tree(data, 0)
            
        except Exception as e:
            console.print(f"[red]Failed to explore directory: {e}[/red]")
    
    def _print_directory_tree(self, node: Dict[str, Any], indent: int = 0) -> None:
        """Print directory tree recursively."""
        prefix = "  " * indent
        icon = "📁" if node.get("type") == "directory" else "📄"
        name = node.get("name", "unknown")
        
        console.print(f"{prefix}{icon} {name}")
        
        if "children" in node:
            for child in node["children"]:
                self._print_directory_tree(child, indent + 1)
    
    async def cmd_discover_configs(self, path: str) -> None:
        """Discover configuration files."""
        try:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
                task = progress.add_task(f"Discovering configs in: {path}...", total=None)
                data = await self.client.get_config_resource("discover", path=path, recursive="true")
            
            console.print(Panel(f"Configuration Files in: {path}", style="bold green"))
            
            if data.get("config_files"):
                table = Table()
                table.add_column("Name", style="cyan")
                table.add_column("Format", style="yellow")
                table.add_column("Size", style="magenta")
                table.add_column("Path", style="dim")
                
                for config in data["config_files"]:
                    table.add_row(
                        config["name"],
                        config["format"],
                        str(config["size"]),
                        config["relative_path"]
                    )
                
                console.print(table)
            else:
                console.print("[yellow]No configuration files found.[/yellow]")
                
        except Exception as e:
            console.print(f"[red]Failed to discover configs: {e}[/red]")
    
    async def cmd_discover_logs(self, path: str) -> None:
        """Discover log files."""
        try:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
                task = progress.add_task(f"Discovering logs in: {path}...", total=None)
                data = await self.client.get_log_resource("discover", path=path)
            
            console.print(Panel(f"Log Files in: {path}", style="bold red"))
            
            if data.get("log_files"):
                table = Table()
                table.add_column("Name", style="cyan")
                table.add_column("Size", style="yellow")
                table.add_column("Modified", style="magenta")
                table.add_column("Path", style="dim")
                
                for log in data["log_files"]:
                    table.add_row(
                        log["name"],
                        str(log["size"]),
                        str(log["modified"]),
                        log["relative_path"]
                    )
                
                console.print(table)
            else:
                console.print("[yellow]No log files found.[/yellow]")
                
        except Exception as e:
            console.print(f"[red]Failed to discover logs: {e}[/red]")
    
    async def cmd_list_directory(self, path: str) -> None:
        """List directory contents."""
        try:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
                task = progress.add_task(f"Listing: {path}...", total=None)
                data = await self.client.list_directory(path)
            
            console.print(Panel(f"Directory: {path}", style="bold blue"))
            
            if data.get("entries"):
                table = Table()
                table.add_column("Name", style="cyan")
                table.add_column("Type", style="yellow")
                table.add_column("Size", style="magenta")
                table.add_column("Modified", style="dim")
                
                for entry in data["entries"]:
                    size_str = entry.get("size_formatted", str(entry.get("size", "-")))
                    table.add_row(
                        entry["name"],
                        entry["type"],
                        size_str,
                        entry.get("modified", "-")
                    )
                
                console.print(table)
                console.print(f"\n[dim]Total: {data['summary']['total_entries']} entries "
                             f"({data['summary']['files']} files, {data['summary']['directories']} directories)[/dim]")
            else:
                console.print("[yellow]Directory is empty.[/yellow]")
                
        except Exception as e:
            console.print(f"[red]Failed to list directory: {e}[/red]")
    
    async def cmd_read_file(self, file_path: str) -> None:
        """Read file contents."""
        try:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
                task = progress.add_task(f"Reading: {file_path}...", total=None)
                content = await self.client.read_file(file_path)
            
            # Detect file type for syntax highlighting
            path = Path(file_path)
            if path.suffix.lower() in ['.py', '.json', '.yaml', '.yml', '.toml', '.js', '.ts', '.html', '.css', '.md']:
                lexer = path.suffix[1:].lower()  # Remove dot
                if lexer == 'yml':
                    lexer = 'yaml'
                syntax = Syntax(content, lexer, theme="monokai", line_numbers=True)
                console.print(syntax)
            else:
                console.print(Panel(content, title=f"Contents of {file_path}"))
                
        except Exception as e:
            console.print(f"[red]Failed to read file: {e}[/red]")
    
    async def cmd_create_file(self, file_path: str, content: str) -> None:
        """Create a new file."""
        try:
            # Check if file exists
            if Path(file_path).exists():
                overwrite = Confirm.ask(f"File {file_path} already exists. Overwrite?")
                if not overwrite:
                    console.print("[yellow]File creation cancelled.[/yellow]")
                    return
            else:
                overwrite = False
            
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
                task = progress.add_task(f"Creating: {file_path}...", total=None)
                success = await self.client.create_file(file_path, content, overwrite)
            
            if success:
                console.print(f"[green]File created successfully: {file_path}[/green]")
            else:
                console.print(f"[red]Failed to create file: {file_path}[/red]")
                
        except Exception as e:
            console.print(f"[red]Failed to create file: {e}[/red]")
    
    async def cmd_search_files(self, pattern: str, path: str) -> None:
        """Search for files."""
        try:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
                task = progress.add_task(f"Searching for: {pattern}...", total=None)
                data = await self.client.search_files(pattern, path, recursive=True, include_content=False)
            
            console.print(Panel(f"Search Results for: {pattern}", style="bold yellow"))
            
            if data.get("matches"):
                table = Table()
                table.add_column("Name", style="cyan")
                table.add_column("Type", style="yellow")
                table.add_column("Size", style="magenta")
                table.add_column("Path", style="dim")
                
                for match in data["matches"]:
                    size_str = match.get("size_formatted", str(match.get("size", "-")))
                    table.add_row(
                        match["name"],
                        "directory" if match["is_dir"] else "file",
                        size_str,
                        match["path"]
                    )
                
                console.print(table)
                console.print(f"\n[dim]Found {data['total_matches']} matches[/dim]")
            else:
                console.print("[yellow]No matches found.[/yellow]")
                
        except Exception as e:
            console.print(f"[red]Failed to search files: {e}[/red]")
    
    async def cmd_analyze_text(self, file_path: str) -> None:
        """Analyze text file."""
        try:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
                task = progress.add_task(f"Analyzing: {file_path}...", total=None)
                data = await self.client.analyze_text(file_path)
            
            console.print(Panel(f"Text Analysis: {file_path}", style="bold magenta"))
            
            # Display statistics
            if "statistics" in data:
                stats = data["statistics"]
                stats_table = Table(title="Statistics")
                stats_table.add_column("Metric", style="cyan")
                stats_table.add_column("Value", style="yellow")
                
                stats_table.add_row("Total Characters", str(stats["total_characters"]))
                stats_table.add_row("Total Lines", str(stats["total_lines"]))
                stats_table.add_row("Total Words", str(stats["total_words"]))
                stats_table.add_row("Avg Line Length", f"{stats['average_line_length']:.1f}")
                stats_table.add_row("Avg Word Length", f"{stats['average_word_length']:.1f}")
                
                console.print(stats_table)
            
            # Display patterns
            if "patterns" in data:
                patterns = data["patterns"]
                console.print(f"\n[bold]Patterns Found:[/bold]")
                for pattern, count in patterns.items():
                    if count > 0:
                        console.print(f"  {pattern}: {count}")
            
            # Display readability
            if "readability" in data:
                readability = data["readability"]
                if "error" not in readability:
                    console.print(f"\n[bold]Readability:[/bold]")
                    console.print(f"  Complexity: {readability['complexity_level']} ({readability['complexity_score']})")
                    console.print(f"  Avg Sentence Length: {readability['average_sentence_length']}")
                    console.print(f"  Avg Word Length: {readability['average_word_length']}")
                
        except Exception as e:
            console.print(f"[red]Failed to analyze text: {e}[/red]")
    
    async def cmd_list_tools(self) -> None:
        """List all available tools."""
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
            task = progress.add_task("Loading tools...", total=None)
            tools = await self.client.list_tools()
        
        table = Table(title="Available Tools")
        table.add_column("Name", style="cyan")
        table.add_column("Description", style="magenta")
        
        for tool in tools:
            table.add_row(tool.name, tool.description)
        
        console.print(table)
    
    async def cmd_call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> None:
        """Call a tool with arguments."""
        try:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
                task = progress.add_task(f"Calling tool: {tool_name}...", total=None)
                result = await self.client.call_tool(tool_name, arguments)
            
            console.print(Panel(f"Tool Result: {tool_name}", style="bold green"))
            
            if result and len(result) > 0:
                for content in result:
                    try:
                        data = json.loads(content.text)
                        console.print(JSON.from_data(data))
                    except json.JSONDecodeError:
                        console.print(content.text)
            else:
                console.print("[yellow]No result returned from tool.[/yellow]")
                
        except Exception as e:
            console.print(f"[red]Failed to call tool: {e}[/red]")
    
    async def cmd_list_prompts(self) -> None:
        """List all available prompts."""
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
            task = progress.add_task("Loading prompts...", total=None)
            prompts = await self.client.list_prompts()
        
        table = Table(title="Available Prompts")
        table.add_column("Name", style="cyan")
        table.add_column("Description", style="magenta")
        table.add_column("Arguments", style="dim")
        
        for prompt in prompts:
            args = ", ".join([arg.name for arg in prompt.arguments])
            table.add_row(prompt.name, prompt.description, args)
        
        console.print(table)
    
    async def cmd_get_prompt(self, prompt_name: str, arguments: Dict[str, Any]) -> None:
        """Get a prompt with arguments."""
        try:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
                task = progress.add_task(f"Getting prompt: {prompt_name}...", total=None)
                result = await self.client.get_prompt(prompt_name, arguments)
            
            console.print(Panel(f"Generated Prompt: {prompt_name}", style="bold blue"))
            
            if result.messages:
                for message in result.messages:
                    if hasattr(message.content, 'text'):
                        console.print(message.content.text)
                    else:
                        console.print(str(message.content))
            else:
                console.print("[yellow]No prompt content generated.[/yellow]")
                
        except Exception as e:
            console.print(f"[red]Failed to get prompt: {e}[/red]")


async def main_fallback():
    """Simple fallback main function when click/rich are not available."""
    console.print("🔄 Running CLI in fallback mode...")
    console.rule("MCP File Manager Client - Fallback Mode")
    
    if not MCP_CLIENT_AVAILABLE:
        client = SimpleFallbackClient()
        try:
            await client.connect()
            await client.demonstrate_functionality()
        finally:
            await client.disconnect()
    else:
        console.print("MCP is available but Rich/Click are not. Run: python -m src.client.file_manager_client")
    
    console.print("\n💡 For full CLI experience, install: pip install rich click")

@click.command()
@click.option('--server-command', multiple=True, help='Command to start the MCP server')
@click.option('--log-level', default='INFO', type=click.Choice(['DEBUG', 'INFO', 'WARNING', 'ERROR']),
              help='Logging level')
@click.option('--interactive/--no-interactive', default=True, help='Run interactive session')
async def main_rich(server_command: List[str], log_level: str, interactive: bool) -> None:
    """MCP File Manager CLI Interface."""
    # Setup logging
    setup_logging(level=log_level)
    
    # Create client
    client = FileManagerClient(list(server_command) if server_command else None)
    
    try:
        # Connect to server
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
            task = progress.add_task("Connecting to MCP server...", total=None)
            await client.connect()
        
        console.print("[green]Successfully connected to MCP server![/green]\n")
        
        if interactive:
            # Run interactive session
            cli = MCPCliInterface(client)
            await cli.run_interactive_session()
        else:
            # Just show server info
            console.print("Server connected successfully.")
            resources = await client.list_resources()
            tools = await client.list_tools()
            prompts = await client.list_prompts()
            
            console.print(f"Available: {len(resources)} resources, {len(tools)} tools, {len(prompts)} prompts")
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)
    finally:
        await client.disconnect()


def main():
    """Main entry point that chooses appropriate interface."""
    if RICH_AVAILABLE:
        # Use rich interface
        return main_rich()
    else:
        # Use fallback interface
        return asyncio.run(main_fallback())


if __name__ == "__main__":
    if RICH_AVAILABLE:
        # Use click with proper async handling
        import sys
        if len(sys.argv) > 1 and sys.argv[1] in ['--help', '-h']:
            main_rich()
        else:
            # For now, just run fallback since click async is complex
            asyncio.run(main_fallback())
    else:
        # Use direct async
        asyncio.run(main_fallback())