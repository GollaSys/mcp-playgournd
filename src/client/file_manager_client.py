"""MCP client implementation for file management and task automation."""

import asyncio
import json
import sys
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

# Try importing MCP client with fallback
try:
    from mcp import types
    from mcp.client.session import ClientSession
    from mcp.client.stdio import stdio_client, StdioServerParameters
    MCP_CLIENT_AVAILABLE = True
except ImportError:
    print("⚠️  MCP client package not installed. Using fallback mode.")
    print("   To install: pip install mcp")
    MCP_CLIENT_AVAILABLE = False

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

logger = get_logger(__name__)


class FileManagerClient:
    """MCP Client for file management operations.
    
    This client connects to the FileManagerServer and provides a programmatic
    interface to access resources, execute tools, and use prompt templates.
    
    Usage:
        async with FileManagerClient() as client:
            resources = await client.list_resources()
    """
    
    def __init__(self, server_command: Optional[List[str]] = None):
        """Initialize the file manager client.
        
        Args:
            server_command: Command to start the MCP server (if None, uses default)
        """
        self.server_command = server_command or [
            sys.executable, "-m", "src.server.file_manager_server"
        ]
        self.session: Optional[ClientSession] = None
        self.capabilities: Optional[types.ServerCapabilities] = None
        self._stdio_context = None
        
        logger.info("File Manager Client initialized")
    
    async def __aenter__(self):
        """Async context manager entry."""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.disconnect()
    
    async def connect(self) -> None:
        """Connect to the MCP server."""
        try:
            logger.info(f"Connecting to server with command: {' '.join(self.server_command)}")
            
            # Create StdioServerParameters with separate command and args
            # The first element is the executable, the rest are arguments
            executable = self.server_command[0]
            arguments = self.server_command[1:] if len(self.server_command) > 1 else []
            server_params = StdioServerParameters(command=executable, args=arguments)
            
            # Use the stdio_client with proper parameters
            self._stdio_context = stdio_client(server_params)
            read_stream, write_stream = await self._stdio_context.__aenter__()
            
            # Initialize session
            self.session = ClientSession(read_stream, write_stream)
            
            # Initialize the session
            init_result = await self.session.initialize()
            self.capabilities = init_result.capabilities
            
            logger.info("Successfully connected to MCP server")
            logger.info(f"Server capabilities: {self.capabilities}")
            
        except Exception as e:
            logger.error(f"Failed to connect to server: {e}")
            if self._stdio_context:
                try:
                    await self._stdio_context.__aexit__(None, None, None)
                except:
                    pass
                self._stdio_context = None
            raise
    
    async def disconnect(self) -> None:
        """Disconnect from the MCP server."""
        if self.session:
            try:
                await self.session.close()
            except:
                pass
            self.session = None
            
        if self._stdio_context:
            try:
                await self._stdio_context.__aexit__(None, None, None)
            except:
                pass
            self._stdio_context = None
            
        logger.info("Disconnected from MCP server")
    
    async def list_resources(self) -> List[types.Resource]:
        """List all available resources from the server.
        
        Returns:
            List of available resources
            
        Raises:
            RuntimeError: If not connected to server
        """
        if not self.session:
            raise RuntimeError("Not connected to server")
        
        try:
            result = await self.session.list_resources()
            logger.info(f"Retrieved {len(result.resources)} resources")
            return result.resources
        except Exception as e:
            logger.error(f"Failed to list resources: {e}")
            raise
    
    async def get_resource(self, uri: str) -> types.ResourceContents:
        """Get the contents of a specific resource.
        
        Args:
            uri: Resource URI
            
        Returns:
            Resource contents
            
        Raises:
            RuntimeError: If not connected to server
        """
        if not self.session:
            raise RuntimeError("Not connected to server")
        
        try:
            result = await self.session.get_resource(uri)
            logger.info(f"Retrieved resource: {uri}")
            return result.contents
        except Exception as e:
            logger.error(f"Failed to get resource {uri}: {e}")
            raise
    
    async def list_tools(self) -> List[types.Tool]:
        """List all available tools from the server.
        
        Returns:
            List of available tools
            
        Raises:
            RuntimeError: If not connected to server
        """
        if not self.session:
            raise RuntimeError("Not connected to server")
        
        try:
            result = await self.session.list_tools()
            logger.info(f"Retrieved {len(result.tools)} tools")
            return result.tools
        except Exception as e:
            logger.error(f"Failed to list tools: {e}")
            raise
    
    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> List[types.TextContent]:
        """Call a specific tool with given arguments.
        
        Args:
            name: Tool name
            arguments: Tool arguments
            
        Returns:
            Tool execution results
            
        Raises:
            RuntimeError: If not connected to server
        """
        if not self.session:
            raise RuntimeError("Not connected to server")
        
        try:
            result = await self.session.call_tool(name, arguments)
            logger.info(f"Called tool: {name}")
            return result.content
        except Exception as e:
            logger.error(f"Failed to call tool {name}: {e}")
            raise
    
    async def list_prompts(self) -> List[types.Prompt]:
        """List all available prompt templates from the server.
        
        Returns:
            List of available prompts
            
        Raises:
            RuntimeError: If not connected to server
        """
        if not self.session:
            raise RuntimeError("Not connected to server")
        
        try:
            result = await self.session.list_prompts()
            logger.info(f"Retrieved {len(result.prompts)} prompts")
            return result.prompts
        except Exception as e:
            logger.error(f"Failed to list prompts: {e}")
            raise
    
    async def get_prompt(self, name: str, arguments: Dict[str, Any]) -> types.GetPromptResult:
        """Get a prompt template with arguments filled in.
        
        Args:
            name: Prompt template name
            arguments: Arguments to fill in the template
            
        Returns:
            Generated prompt
            
        Raises:
            RuntimeError: If not connected to server
        """
        if not self.session:
            raise RuntimeError("Not connected to server")
        
        try:
            result = await self.session.get_prompt(name, arguments)
            logger.info(f"Retrieved prompt: {name}")
            return result
        except Exception as e:
            logger.error(f"Failed to get prompt {name}: {e}")
            raise
    
    # Convenience methods for common operations
    
    async def read_file(self, file_path: str, encoding: str = "utf-8") -> str:
        """Read a file using the file_read tool.
        
        Args:
            file_path: Path to the file
            encoding: File encoding
            
        Returns:
            File contents
        """
        result = await self.call_tool("file_read", {
            "path": file_path,
            "encoding": encoding
        })
        
        if result and len(result) > 0:
            content = json.loads(result[0].text)
            if content.get("success"):
                return content.get("content", "")
            else:
                raise ValueError(f"Failed to read file: {content.get('error', 'Unknown error')}")
        
        raise ValueError("No result from file_read tool")
    
    async def create_file(self, file_path: str, content: str, overwrite: bool = False) -> bool:
        """Create a file using the file_create tool.
        
        Args:
            file_path: Path where the file should be created
            content: Content to write to the file
            overwrite: Whether to overwrite existing file
            
        Returns:
            True if successful
        """
        result = await self.call_tool("file_create", {
            "path": file_path,
            "content": content,
            "overwrite": overwrite
        })
        
        if result and len(result) > 0:
            response = json.loads(result[0].text)
            return response.get("success", False)
        
        return False
    
    async def list_directory(self, directory_path: str, recursive: bool = False) -> Dict[str, Any]:
        """List directory contents using the directory_list tool.
        
        Args:
            directory_path: Path to the directory
            recursive: Whether to list recursively
            
        Returns:
            Directory listing information
        """
        result = await self.call_tool("directory_list", {
            "path": directory_path,
            "recursive": recursive
        })
        
        if result and len(result) > 0:
            response = json.loads(result[0].text)
            if response.get("success"):
                return response
            else:
                raise ValueError(f"Failed to list directory: {response.get('error', 'Unknown error')}")
        
        raise ValueError("No result from directory_list tool")
    
    async def search_files(self, pattern: str, search_path: str = ".", recursive: bool = True, include_content: bool = False) -> Dict[str, Any]:
        """Search for files using the file_search tool.
        
        Args:
            pattern: Search pattern
            search_path: Directory to search in
            recursive: Whether to search recursively
            include_content: Whether to search file contents
            
        Returns:
            Search results
        """
        result = await self.call_tool("file_search", {
            "pattern": pattern,
            "search_path": search_path,
            "recursive": recursive,
            "include_content": include_content
        })
        
        if result and len(result) > 0:
            response = json.loads(result[0].text)
            if response.get("success"):
                return response
            else:
                raise ValueError(f"Failed to search files: {response.get('error', 'Unknown error')}")
        
        raise ValueError("No result from file_search tool")
    
    async def analyze_text(self, file_path: str) -> Dict[str, Any]:
        """Analyze a text file using the text_analyze tool.
        
        Args:
            file_path: Path to the text file
            
        Returns:
            Text analysis results
        """
        result = await self.call_tool("text_analyze", {
            "path": file_path
        })
        
        if result and len(result) > 0:
            response = json.loads(result[0].text)
            if response.get("success"):
                return response.get("analysis", {})
            else:
                raise ValueError(f"Failed to analyze text: {response.get('error', 'Unknown error')}")
        
        raise ValueError("No result from text_analyze tool")
    
    async def get_file_explorer_resource(self, resource_type: str, path: str, **params) -> Dict[str, Any]:
        """Get a file explorer resource.
        
        Args:
            resource_type: Type of resource (directory, file, tree)
            path: Path parameter
            **params: Additional parameters
            
        Returns:
            Resource contents as dictionary
        """
        # Build URI with parameters
        param_str = "&".join([f"{k}={v}" for k, v in params.items() if v is not None])
        param_str = f"&{param_str}" if param_str else ""
        uri = f"file://explorer/{resource_type}?path={path}{param_str}"
        
        contents = await self.get_resource(uri)
        if hasattr(contents, 'text'):
            return json.loads(contents.text)
        else:
            raise ValueError("Resource contents not in expected format")
    
    async def get_config_resource(self, resource_type: str, **params) -> Dict[str, Any]:
        """Get a configuration resource.
        
        Args:
            resource_type: Type of resource (file, discover, compare)
            **params: Resource parameters
            
        Returns:
            Resource contents as dictionary
        """
        # Build URI with parameters
        param_str = "&".join([f"{k}={v}" for k, v in params.items() if v is not None])
        uri = f"config://reader/{resource_type}"
        if param_str:
            uri += f"?{param_str}"
        
        contents = await self.get_resource(uri)
        if hasattr(contents, 'text'):
            return json.loads(contents.text)
        else:
            raise ValueError("Resource contents not in expected format")
    
    async def get_log_resource(self, resource_type: str, **params) -> Dict[str, Any]:
        """Get a log monitoring resource.
        
        Args:
            resource_type: Type of resource (file, discover, tail, search, summary)
            **params: Resource parameters
            
        Returns:
            Resource contents as dictionary
        """
        # Build URI with parameters
        param_str = "&".join([f"{k}={v}" for k, v in params.items() if v is not None])
        uri = f"logs://monitor/{resource_type}"
        if param_str:
            uri += f"?{param_str}"
        
        contents = await self.get_resource(uri)
        if hasattr(contents, 'text'):
            return json.loads(contents.text)
        else:
            raise ValueError("Resource contents not in expected format")


class SimpleFallbackClient:
    """Simplified fallback client when MCP libraries are not available."""
    
    def __init__(self, server_command: Optional[List[str]] = None):
        """Initialize the fallback client."""
        self.server_command = server_command or [
            sys.executable, "-m", "src.server.file_manager_server"
        ]
        self.server_process = None
        logger.info("Simple Fallback Client initialized")
    
    async def connect(self) -> None:
        """Demonstrate MCP communication using simple JSON-RPC."""
        logger.info("Using simple JSON-RPC communication since full MCP client has issues...")
        print("\n🔄 Demonstrating MCP protocol communication:")
        print("="*70)
        
        # Test JSON-RPC communication like in simple_client_demo.py
        await self._test_mcp_communication()
    
    async def disconnect(self) -> None:
        """Clean up any resources."""
        if self.server_process:
            self.server_process.terminate()
            await self.server_process.wait()
        logger.info("Fallback client disconnected")
    
    async def list_resources(self):
        """Show available resources info."""
        print("📚 Available Resources (in full MCP mode):")
        print("  • File Explorer: Directory trees, file info, metadata")
        print("  • Config Reader: Multi-format support (JSON, YAML, INI, ENV)")
        print("  • Log Monitor: Health scoring, pattern detection, analysis")
        return []
    
    async def list_tools(self):
        """Show available tools info."""
        print("🔧 Available Tools (in full MCP mode):")
        print("  • File Operations: Create, read, update, delete, search")
        print("  • Directory Operations: Create, list, remove, copy, move")
        print("  • Text Processing: Analysis, search, replace, transform")
        return []
    
    async def demonstrate_functionality(self):
        """Demonstrate what the client would do."""
        print("\n🎯 Client Functionality Demonstration:")
        print("="*50)
        
        print("1. 📡 Connect to MCP Server")
        print("   ✅ Would establish JSON-RPC communication via stdio")
        
        print("\n2. 🔍 Discovery Phase")
        await self.list_resources()
        await self.list_tools()
        
        print("\n3. 📂 File Operations")
        print("   ✅ Would create, read, update, delete files")
        print("   ✅ Would list directories with metadata")
        print("   ✅ Would search for files by pattern")
        
        print("\n4. 📊 Text Analysis")
        print("   ✅ Would analyze text content and patterns")
        print("   ✅ Would detect emails, URLs, phone numbers")
        print("   ✅ Would provide statistics and summaries")
        
        print("\n5. ⚙️ Configuration Management")
        print("   ✅ Would parse JSON, YAML, INI, ENV files")
        print("   ✅ Would provide structured configuration access")
        
        print("\n💡 To see full functionality, install dependencies:")
        print("   pip install mcp rich click loguru")
    
    async def _communicate_with_server(self, request):
        """Send a JSON-RPC request to the server and get response."""
        try:
            # Start server process
            process = await asyncio.create_subprocess_exec(
                *self.server_command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Send request
            request_json = json.dumps(request) + "\n"
            stdout, stderr = await process.communicate(input=request_json.encode())
            
            if process.returncode == 0:
                # Parse the last line that should be JSON response
                lines = stdout.decode().strip().split('\n')
                for line in reversed(lines):
                    if line.startswith('{'): 
                        return json.loads(line)
                        
            return None
            
        except Exception as e:
            logger.error(f"Communication error: {e}")
            return None
    
    async def _test_mcp_communication(self):
        """Test basic MCP protocol communication."""
        print("\n1. 📡 Initialize Server")
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {}
        }
        
        response = await self._communicate_with_server(init_request)
        if response:
            server_info = response.get('result', {}).get('serverInfo', {})
            print(f"   ✅ Server initialized: {server_info.get('name', 'Unknown')}")
            print(f"   📋 Protocol version: {response.get('result', {}).get('protocolVersion', 'Unknown')}")
        else:
            print("   ❌ Failed to initialize")
            return
        
        # Test 2: List Resources
        print("\n2. 📚 List Resources")
        list_resources_request = {
            "jsonrpc": "2.0",
            "id": 2, 
            "method": "resources/list",
            "params": {}
        }
        
        response = await self._communicate_with_server(list_resources_request)
        if response and "result" in response:
            resources = response["result"]["resources"]
            print(f"   ✅ Found {len(resources)} resources:")
            for resource in resources:
                print(f"     • {resource['name']}: {resource['description']}")
        else:
            print("   ❌ Failed to list resources")
        
        # Test 3: List Tools
        print("\n3. 🔧 List Tools")
        list_tools_request = {
            "jsonrpc": "2.0", 
            "id": 3,
            "method": "tools/list",
            "params": {}
        }
        
        response = await self._communicate_with_server(list_tools_request)
        if response and "result" in response:
            tools = response["result"]["tools"]
            print(f"   ✅ Found {len(tools)} tools:")
            for tool in tools:
                print(f"     • {tool['name']}: {tool['description']}")
        else:
            print("   ❌ Failed to list tools")
        
        print("\n✅ MCP Protocol Communication Test Complete!")
        print("🎯 Successfully demonstrated JSON-RPC over stdio transport")


async def main_full_mcp() -> None:
    """Full MCP client implementation."""
    import argparse
    
    parser = argparse.ArgumentParser(description="File Manager MCP Client")
    parser.add_argument(
        "--server-command",
        nargs="+",
        help="Command to start the MCP server"
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(level=args.log_level)
    
    try:
        # Create and use client with async context manager
        async with FileManagerClient(args.server_command) as client:
            # Example usage - list available resources and tools
            print("=== Available Resources ===")
            resources = await client.list_resources()
            for resource in resources:
                print(f"- {resource.name}: {resource.description}")
            
            print("\n=== Available Tools ===")
            tools = await client.list_tools()
            for tool in tools:
                print(f"- {tool.name}: {tool.description}")
            
            print("\n=== Available Prompts ===")
            prompts = await client.list_prompts()
            for prompt in prompts:
                print(f"- {prompt.name}: {prompt.description}")
            
            # Example: List current directory
            print("\n=== Current Directory Listing ===")
            try:
                listing = await client.list_directory(".")
                print(f"Found {listing['summary']['total_entries']} entries:")
                for entry in listing['entries'][:5]:  # Show first 5
                    print(f"  {entry['name']} ({entry['type']})")
                if len(listing['entries']) > 5:
                    print(f"  ... and {len(listing['entries']) - 5} more")
            except Exception as e:
                print(f"Failed to list directory: {e}")
                
    except KeyboardInterrupt:
        logger.info("Client stopped by user")
    except Exception as e:
        logger.error(f"Client error: {e}")
        raise  # Re-raise to trigger fallback


async def main() -> None:
    """Main entry point for the MCP client."""
    import argparse
    
    # Check if MCP client is available and choose appropriate implementation
    if not MCP_CLIENT_AVAILABLE:
        print("🔄 Using fallback client mode...")
        parser = argparse.ArgumentParser(description="File Manager MCP Client (Fallback Mode)")
        parser.add_argument(
            "--demo",
            action="store_true",
            help="Run demonstration mode"
        )
        args = parser.parse_args()
        
        client = SimpleFallbackClient()
        
        try:
            if args.demo:
                await client.connect()
                await client.demonstrate_functionality()
            else:
                await client.connect()
                await client.demonstrate_functionality()
            
        except KeyboardInterrupt:
            logger.info("Fallback client stopped by user")
        except Exception as e:
            logger.error(f"Fallback client error: {e}")
        finally:
            await client.disconnect()
        
        return
    
    # Try full MCP client first, fall back if there are issues
    try:
        await main_full_mcp()
    except Exception as e:
        logger.warning(f"Full MCP client failed: {e}")
        print("⚠️  Full MCP client encountered issues. Using fallback mode...")
        
        # Use simple fallback client
        client = SimpleFallbackClient()
        try:
            await client.connect()
            await client.demonstrate_functionality()
        finally:
            await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())