"""Main MCP server implementation for file management and task automation."""

import asyncio
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

# Try importing MCP with fallback
try:
    from mcp import types
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    MCP_AVAILABLE = True
except ImportError:
    print("⚠️  MCP package not installed. Using fallback mode.")
    print("   To install: pip install mcp")
    print("   Running simplified server instead...")
    MCP_AVAILABLE = False

try:
    from ..utils.logging_config import setup_logging, get_logger
except ImportError:
    try:
        # Handle direct execution
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from utils.logging_config import setup_logging, get_logger
    except ImportError:
        # Fallback logging setup
        import logging
        def setup_logging(level="INFO", log_file=None, enable_console=True):
            logging.basicConfig(
                level=getattr(logging, level), 
                format='%(asctime)s - %(levelname)s - %(message)s'
            )
        def get_logger(name):
            return logging.getLogger(name)
# Try to import MCP components, but handle missing dependencies
COMPONENTS_AVAILABLE = False
try:
    try:
        from .resources.file_explorer import FileExplorerResource
        from .resources.config_reader import ConfigReaderResource
        from .resources.log_monitor import LogMonitorResource
        from .tools.file_operations import FileOperationsTools
        from .tools.directory_operations import DirectoryOperationsTools
        from .tools.text_processing import TextProcessingTools
        from .prompts.templates import PromptTemplates
        COMPONENTS_AVAILABLE = True
    except ImportError:
        # Handle direct execution
        from resources.file_explorer import FileExplorerResource
        from resources.config_reader import ConfigReaderResource
        from resources.log_monitor import LogMonitorResource
        from tools.file_operations import FileOperationsTools
        from tools.directory_operations import DirectoryOperationsTools
        from tools.text_processing import TextProcessingTools
        from prompts.templates import PromptTemplates
        COMPONENTS_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Components not available due to missing dependencies: {e}")
    COMPONENTS_AVAILABLE = False

logger = get_logger(__name__)


class FileManagerServer:
    """MCP Server for file management and task automation.
    
    This server provides comprehensive file system operations, configuration
    management, log monitoring, and text processing capabilities through the
    Model Context Protocol (MCP).
    """
    
    def __init__(self, base_path: Optional[Path] = None, config: Optional[Dict[str, Any]] = None):
        """Initialize the file manager server.
        
        Args:
            base_path: Base path to restrict operations to (None for no restriction)
            config: Server configuration dictionary
        """
        self.base_path = base_path or Path.cwd()
        self.config = config or {}
        
        # Initialize server
        self.server = Server("file-manager-server")
        
        # Initialize resources and tools only if components are available
        if COMPONENTS_AVAILABLE:
            # Initialize resources
            self.file_explorer = FileExplorerResource(self.base_path)
            self.config_reader = ConfigReaderResource(
                self.config.get("config_paths", [])
            )
            self.log_monitor = LogMonitorResource(
                self.config.get("log_paths", [])
            )
            
            # Initialize tools
            self.file_ops = FileOperationsTools(self.base_path)
            self.dir_ops = DirectoryOperationsTools(self.base_path)
            self.text_ops = TextProcessingTools(self.base_path)
            
            # Initialize prompts
            self.prompt_templates = PromptTemplates()
        else:
            # Set to None when components not available
            self.file_explorer = None
            self.config_reader = None 
            self.log_monitor = None
            self.file_ops = None
            self.dir_ops = None
            self.text_ops = None
            self.prompt_templates = None
        
        # Register handlers
        self._register_handlers()
        
        logger.info(f"File Manager Server initialized with base path: {self.base_path}")
    
    def _register_handlers(self) -> None:
        """Register MCP protocol handlers."""
        
        @self.server.list_resources()
        async def list_resources() -> List[types.Resource]:
            """List all available resources.
            
            Returns:
                List of available resources from all resource providers
            """
            try:
                resources = []
                
                # Get resources from all providers (if available)
                if COMPONENTS_AVAILABLE:
                    if self.file_explorer:
                        resources.extend(await self.file_explorer.list_resources())
                    if self.config_reader:
                        resources.extend(await self.config_reader.list_resources())
                    if self.log_monitor:
                        resources.extend(await self.log_monitor.list_resources())
                
                logger.info(f"Listed {len(resources)} resources")
                return resources
                
            except Exception as e:
                logger.error(f"Error listing resources: {e}")
                raise
        
        @self.server.read_resource()
        async def read_resource(uri: str) -> types.ResourceContents:
            """Get the contents of a specific resource.
            
            Args:
                uri: Resource URI
                
            Returns:
                Resource contents
                
            Raises:
                ValueError: If resource URI is invalid or resource not found
            """
            try:
                logger.info(f"Getting resource: {uri}")
                
                # Route to appropriate resource handler based on URI scheme (if available)
                if not COMPONENTS_AVAILABLE:
                    raise ValueError("Components not available - missing dependencies")
                
                if uri.startswith("file://explorer"):
                    if self.file_explorer:
                        return await self.file_explorer.get_resource(uri)
                    else:
                        raise ValueError("File explorer not available")
                elif uri.startswith("config://reader"):
                    if self.config_reader:
                        return await self.config_reader.get_resource(uri)
                    else:
                        raise ValueError("Config reader not available")
                elif uri.startswith("logs://monitor"):
                    if self.log_monitor:
                        return await self.log_monitor.get_resource(uri)
                    else:
                        raise ValueError("Log monitor not available")
                else:
                    raise ValueError(f"Unknown resource URI scheme: {uri}")
                    
            except Exception as e:
                logger.error(f"Error getting resource {uri}: {e}")
                raise
        
        @self.server.list_tools()
        async def list_tools() -> List[types.Tool]:
            """List all available tools.
            
            Returns:
                List of available tools from all tool providers
            """
            try:
                tools = []
                
                # Get tools from all providers (if available)
                if COMPONENTS_AVAILABLE:
                    if self.file_ops:
                        tools.extend(self.file_ops.tools)
                    if self.dir_ops:
                        tools.extend(self.dir_ops.tools)
                    if self.text_ops:
                        tools.extend(self.text_ops.tools)
                
                logger.info(f"Listed {len(tools)} tools")
                return tools
                
            except Exception as e:
                logger.error(f"Error listing tools: {e}")
                raise
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> Sequence[types.TextContent]:
            """Call a specific tool with given arguments.
            
            Args:
                name: Tool name
                arguments: Tool arguments
                
            Returns:
                Tool execution results
                
            Raises:
                ValueError: If tool is unknown or arguments are invalid
            """
            try:
                logger.info(f"Calling tool: {name} with args: {arguments}")
                
                # Route to appropriate tool handler (if available)
                if not COMPONENTS_AVAILABLE:
                    raise ValueError("Tools not available - missing dependencies")
                
                # File operations
                if name in ["file_create", "file_read", "file_update", "file_delete", "file_search"]:
                    if self.file_ops:
                        return await self.file_ops.call_tool(name, arguments)
                    else:
                        raise ValueError("File operations not available")
                
                # Directory operations
                elif name in ["directory_create", "directory_list", "directory_remove", "directory_copy", "directory_move"]:
                    if self.dir_ops:
                        return await self.dir_ops.call_tool(name, arguments)
                    else:
                        raise ValueError("Directory operations not available")
                
                # Text processing
                elif name in ["text_analyze", "text_search", "text_replace", "text_transform", "execute_command"]:
                    if self.text_ops:
                        return await self.text_ops.call_tool(name, arguments)
                    else:
                        raise ValueError("Text processing not available")
                
                else:
                    raise ValueError(f"Unknown tool: {name}")
                    
            except Exception as e:
                logger.error(f"Error calling tool {name}: {e}")
                raise
        
        @self.server.list_prompts()
        async def list_prompts() -> List[types.Prompt]:
            """List all available prompt templates.
            
            Returns:
                List of available prompt templates
            """
            try:
                if COMPONENTS_AVAILABLE and self.prompt_templates:
                    logger.info(f"Listed {len(self.prompt_templates.prompts)} prompts")
                    return self.prompt_templates.prompts
                else:
                    logger.info("Listed 0 prompts - components not available")
                    return []
                
            except Exception as e:
                logger.error(f"Error listing prompts: {e}")
                raise
        
        @self.server.get_prompt()
        async def get_prompt(name: str, arguments: Dict[str, Any]) -> types.GetPromptResult:
            """Get a prompt template with arguments filled in.
            
            Args:
                name: Prompt template name
                arguments: Arguments to fill in the template
                
            Returns:
                Generated prompt
                
            Raises:
                ValueError: If prompt name is unknown
            """
            try:
                logger.info(f"Getting prompt: {name} with args: {arguments}")
                
                if not COMPONENTS_AVAILABLE or not self.prompt_templates:
                    raise ValueError("Prompts not available - missing dependencies")
                
                prompt_text = self.prompt_templates.get_prompt_template(name, arguments)
                
                return types.GetPromptResult(
                    description=f"Generated prompt: {name}",
                    messages=[
                        types.PromptMessage(
                            role="user",
                            content=types.TextContent(
                                type="text",
                                text=prompt_text
                            )
                        )
                    ]
                )
                
            except Exception as e:
                logger.error(f"Error getting prompt {name}: {e}")
                raise
    
    async def run(self) -> None:
        """Run the MCP server using stdio transport."""
        try:
            logger.info("Starting File Manager MCP Server...")
            
            async with stdio_server() as (read_stream, write_stream):
                await self.server.run(
                    read_stream,
                    write_stream,
                    self.server.create_initialization_options()
                )
                
        except Exception as e:
            logger.error(f"Server error: {e}")
            raise


def load_config(config_path: Optional[Path] = None) -> Dict[str, Any]:
    """Load server configuration from file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Configuration dictionary
    """
    if not config_path or not config_path.exists():
        return {}
    
    try:
        import json
        with open(config_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        logger.warning(f"Could not load config from {config_path}: {e}")
        return {}


async def main() -> None:
    """Main entry point for the MCP server."""
    import argparse
    
    # If MCP or components are not available, run simple server instead
    if not MCP_AVAILABLE or not COMPONENTS_AVAILABLE:
        try:
            # Try relative import first, then direct
            try:
                from .simple_server import run_stdio_server, run_demo_mode
            except ImportError:
                sys.path.insert(0, str(Path(__file__).parent))
                from simple_server import run_stdio_server, run_demo_mode
            
            parser = argparse.ArgumentParser(description="Simple MCP Server (Fallback Mode)")
            parser.add_argument("--demo", action="store_true", help="Run in demo mode")
            args = parser.parse_args()
            
            print("🔄 Running in fallback mode with simplified functionality...")
            if args.demo:
                await run_demo_mode()
            else:
                print("📡 Starting simple MCP server in stdio mode...")
                print("   Send JSON-RPC requests via stdin to interact with the server.")
                await run_stdio_server()
            return
        except ImportError as e:
            print(f"❌ Could not load simple server fallback: {e}")
            print("   Please install MCP dependencies or check your installation.")
            return
    
    parser = argparse.ArgumentParser(description="File Manager MCP Server")
    parser.add_argument(
        "--base-path",
        type=Path,
        help="Base path to restrict operations to"
    )
    parser.add_argument(
        "--config",
        type=Path,
        help="Path to configuration file"
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level"
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        help="Log file path"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(
        level=args.log_level,
        log_file=args.log_file,
        enable_console=True
    )
    
    # Load configuration
    config = load_config(args.config)
    
    # Initialize and run server
    server = FileManagerServer(
        base_path=args.base_path,
        config=config
    )
    
    try:
        await server.run()
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())