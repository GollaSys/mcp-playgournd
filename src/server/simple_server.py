#!/usr/bin/env python3
"""
Simplified MCP server without external dependencies.
This version uses standard library modules for demonstration.
"""

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Setup basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


class SimpleMCPServer:
    """Simplified MCP server for demonstration purposes."""
    
    def __init__(self, base_path: Optional[Path] = None):
        """Initialize the server.
        
        Args:
            base_path: Base path to restrict operations to
        """
        self.base_path = base_path or Path.cwd()
        logger.info(f"SimpleMCPServer initialized with base path: {self.base_path}")
    
    async def handle_list_resources(self) -> Dict[str, Any]:
        """Handle list_resources request."""
        resources = [
            {
                "uri": "file://explorer/directory",
                "name": "Directory Listing",
                "description": "List directory contents with metadata",
                "mimeType": "application/json"
            },
            {
                "uri": "file://explorer/file", 
                "name": "File Information",
                "description": "Get detailed file information",
                "mimeType": "application/json"
            },
            {
                "uri": "config://reader/discover",
                "name": "Config Discovery",
                "description": "Find configuration files",
                "mimeType": "application/json"
            }
        ]
        
        logger.info(f"Listed {len(resources)} resources")
        return {
            "jsonrpc": "2.0",
            "result": {
                "resources": resources
            }
        }
    
    async def handle_get_resource(self, uri: str) -> Dict[str, Any]:
        """Handle get_resource request."""
        logger.info(f"Getting resource: {uri}")
        
        try:
            if uri.startswith("file://explorer/directory"):
                return await self._get_directory_resource(uri)
            elif uri.startswith("file://explorer/file"):
                return await self._get_file_resource(uri)
            elif uri.startswith("config://reader/discover"):
                return await self._get_config_discovery_resource(uri)
            else:
                raise ValueError(f"Unknown resource URI: {uri}")
                
        except Exception as e:
            logger.error(f"Error getting resource {uri}: {e}")
            return {
                "jsonrpc": "2.0",
                "error": {
                    "code": -32000,
                    "message": f"Resource error: {e}"
                }
            }
    
    async def handle_list_tools(self) -> Dict[str, Any]:
        """Handle list_tools request."""
        tools = [
            {
                "name": "file_read",
                "description": "Read file contents",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "File path to read"}
                    },
                    "required": ["path"]
                }
            },
            {
                "name": "file_create",
                "description": "Create a new file",
                "inputSchema": {
                    "type": "object", 
                    "properties": {
                        "path": {"type": "string", "description": "File path"},
                        "content": {"type": "string", "description": "File content"}
                    },
                    "required": ["path", "content"]
                }
            },
            {
                "name": "directory_list",
                "description": "List directory contents",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Directory path"}
                    },
                    "required": ["path"]
                }
            }
        ]
        
        logger.info(f"Listed {len(tools)} tools")
        return {
            "jsonrpc": "2.0",
            "result": {
                "tools": tools
            }
        }
    
    async def handle_call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Handle call_tool request."""
        logger.info(f"Calling tool: {name} with args: {arguments}")
        
        try:
            if name == "file_read":
                return await self._tool_file_read(arguments)
            elif name == "file_create":
                return await self._tool_file_create(arguments)
            elif name == "directory_list":
                return await self._tool_directory_list(arguments)
            else:
                raise ValueError(f"Unknown tool: {name}")
                
        except Exception as e:
            logger.error(f"Error calling tool {name}: {e}")
            return {
                "jsonrpc": "2.0",
                "error": {
                    "code": -32000,
                    "message": f"Tool error: {e}"
                }
            }
    
    async def _get_directory_resource(self, uri: str) -> Dict[str, Any]:
        """Get directory listing resource."""
        # Parse path from URI (simplified)
        path_param = uri.split("path=")[-1] if "path=" in uri else str(self.base_path)
        target_path = Path(path_param)
        
        if not target_path.exists():
            raise ValueError(f"Directory not found: {target_path}")
        
        entries = []
        for item in target_path.iterdir():
            stat_info = item.stat()
            entries.append({
                "name": item.name,
                "type": "directory" if item.is_dir() else "file",
                "size": stat_info.st_size if item.is_file() else 0,
                "modified": stat_info.st_mtime
            })
        
        data = {
            "path": str(target_path),
            "total_items": len(entries),
            "entries": sorted(entries, key=lambda x: x["name"])
        }
        
        return {
            "jsonrpc": "2.0",
            "result": {
                "contents": [{
                    "uri": uri,
                    "mimeType": "application/json",
                    "text": json.dumps(data, indent=2)
                }]
            }
        }
    
    async def _get_file_resource(self, uri: str) -> Dict[str, Any]:
        """Get file information resource."""
        path_param = uri.split("path=")[-1] if "path=" in uri else ""
        if not path_param:
            raise ValueError("File path required")
        
        target_path = Path(path_param)
        if not target_path.exists():
            raise ValueError(f"File not found: {target_path}")
        
        stat_info = target_path.stat()
        data = {
            "name": target_path.name,
            "size": stat_info.st_size,
            "modified": stat_info.st_mtime,
            "is_file": target_path.is_file(),
            "extension": target_path.suffix
        }
        
        # Add preview for small text files
        if target_path.is_file() and stat_info.st_size < 1024:
            try:
                data["preview"] = target_path.read_text(encoding="utf-8")[:200]
            except:
                data["preview"] = "Binary file or encoding error"
        
        return {
            "jsonrpc": "2.0",
            "result": {
                "contents": [{
                    "uri": uri,
                    "mimeType": "application/json", 
                    "text": json.dumps(data, indent=2)
                }]
            }
        }
    
    async def _get_config_discovery_resource(self, uri: str) -> Dict[str, Any]:
        """Get configuration discovery resource."""
        path_param = uri.split("path=")[-1] if "path=" in uri else str(self.base_path)
        target_path = Path(path_param)
        
        config_files = []
        config_extensions = [".json", ".yaml", ".yml", ".toml", ".ini", ".conf"]
        
        for ext in config_extensions:
            for config_file in target_path.rglob(f"*{ext}"):
                if config_file.is_file():
                    config_files.append({
                        "name": config_file.name,
                        "path": str(config_file),
                        "size": config_file.stat().st_size,
                        "format": ext[1:]  # Remove dot
                    })
        
        data = {
            "search_path": str(target_path),
            "total_found": len(config_files),
            "config_files": config_files
        }
        
        return {
            "jsonrpc": "2.0",
            "result": {
                "contents": [{
                    "uri": uri,
                    "mimeType": "application/json",
                    "text": json.dumps(data, indent=2)
                }]
            }
        }
    
    async def _tool_file_read(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """File read tool implementation."""
        file_path = Path(args["path"])
        
        if not file_path.exists():
            raise ValueError(f"File not found: {file_path}")
        
        content = file_path.read_text(encoding="utf-8")
        
        result = {
            "success": True,
            "file_path": str(file_path),
            "content": content,
            "size": len(content)
        }
        
        return {
            "jsonrpc": "2.0",
            "result": {
                "content": [{
                    "type": "text",
                    "text": json.dumps(result, indent=2)
                }]
            }
        }
    
    async def _tool_file_create(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """File create tool implementation."""
        file_path = Path(args["path"])
        content = args["content"]
        
        # Create parent directories if needed
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write content
        file_path.write_text(content, encoding="utf-8")
        
        result = {
            "success": True,
            "file_path": str(file_path),
            "size": len(content),
            "message": f"File created: {file_path.name}"
        }
        
        return {
            "jsonrpc": "2.0",
            "result": {
                "content": [{
                    "type": "text", 
                    "text": json.dumps(result, indent=2)
                }]
            }
        }
    
    async def _tool_directory_list(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Directory list tool implementation."""
        dir_path = Path(args["path"])
        
        if not dir_path.exists():
            raise ValueError(f"Directory not found: {dir_path}")
        
        if not dir_path.is_dir():
            raise ValueError(f"Path is not a directory: {dir_path}")
        
        entries = []
        for item in dir_path.iterdir():
            stat_info = item.stat()
            entries.append({
                "name": item.name,
                "type": "directory" if item.is_dir() else "file", 
                "size": stat_info.st_size if item.is_file() else 0
            })
        
        result = {
            "success": True,
            "directory_path": str(dir_path),
            "total_entries": len(entries),
            "entries": sorted(entries, key=lambda x: x["name"])
        }
        
        return {
            "jsonrpc": "2.0",
            "result": {
                "content": [{
                    "type": "text",
                    "text": json.dumps(result, indent=2)
                }]
            }
        }
    
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming MCP request."""
        method = request.get("method")
        params = request.get("params", {})
        
        logger.info(f"Handling request: {method}")
        
        try:
            if method == "initialize":
                return {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "resources": {"subscribe": True, "listChanged": True},
                            "tools": {"listChanged": True},
                            "prompts": {"listChanged": True}
                        },
                        "serverInfo": {
                            "name": "simple-mcp-server",
                            "version": "1.0.0"
                        }
                    }
                }
            
            elif method == "resources/list":
                response = await self.handle_list_resources()
                response["id"] = request.get("id")
                return response
            
            elif method == "resources/read":
                uri = params.get("uri", "")
                response = await self.handle_get_resource(uri)
                response["id"] = request.get("id")
                return response
            
            elif method == "tools/list":
                response = await self.handle_list_tools()
                response["id"] = request.get("id")
                return response
            
            elif method == "tools/call":
                name = params.get("name", "")
                arguments = params.get("arguments", {})
                response = await self.handle_call_tool(name, arguments)
                response["id"] = request.get("id")
                return response
            
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "error": {
                        "code": -32601,
                        "message": f"Method not found: {method}"
                    }
                }
                
        except Exception as e:
            logger.error(f"Error handling request: {e}")
            return {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "error": {
                    "code": -32000,
                    "message": f"Internal error: {e}"
                }
            }


async def run_stdio_server():
    """Run the server with stdio transport."""
    server = SimpleMCPServer()
    
    logger.info("Starting SimpleMCPServer with stdio transport...")
    
    try:
        while True:
            # Read request from stdin
            line = await asyncio.get_event_loop().run_in_executor(
                None, sys.stdin.readline
            )
            
            if not line:
                break
                
            try:
                request = json.loads(line.strip())
                response = await server.handle_request(request)
                
                # Write response to stdout
                print(json.dumps(response))
                sys.stdout.flush()
                
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON request: {e}")
                continue
                
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}")


async def run_demo_mode():
    """Run in demonstration mode."""
    server = SimpleMCPServer(Path.cwd())
    
    print("🚀 Simple MCP Server - Demo Mode")
    print("=" * 50)
    
    # Demo 1: List resources
    print("1. 📚 Available Resources:")
    resources_response = await server.handle_list_resources()
    resources = resources_response["result"]["resources"]
    
    for resource in resources:
        print(f"   • {resource['name']}: {resource['description']}")
    
    # Demo 2: List tools
    print(f"\n2. 🔧 Available Tools:")
    tools_response = await server.handle_list_tools()
    tools = tools_response["result"]["tools"]
    
    for tool in tools:
        print(f"   • {tool['name']}: {tool['description']}")
    
    # Demo 3: Get directory resource
    print(f"\n3. 📁 Current Directory Resource:")
    dir_uri = f"file://explorer/directory?path={Path.cwd()}"
    dir_response = await server.handle_get_resource(dir_uri)
    
    if "result" in dir_response:
        dir_data = json.loads(dir_response["result"]["contents"][0]["text"])
        print(f"   Directory: {dir_data['path']}")
        print(f"   Total items: {dir_data['total_items']}")
        print("   First 5 entries:")
        for entry in dir_data["entries"][:5]:
            icon = "📁" if entry["type"] == "directory" else "📄"
            print(f"     {icon} {entry['name']}")
    
    # Demo 4: Create and read a file
    print(f"\n4. 📝 File Operations Demo:")
    
    # Create a test file
    create_args = {
        "path": "/tmp/mcp_demo.txt",
        "content": "Hello from Simple MCP Server!\nThis is a demonstration file."
    }
    
    create_response = await server.handle_call_tool("file_create", create_args)
    if "result" in create_response:
        create_result = json.loads(create_response["result"]["content"][0]["text"])
        print(f"   ✅ Created: {create_result['message']}")
    
    # Read the file back
    read_args = {"path": "/tmp/mcp_demo.txt"}
    read_response = await server.handle_call_tool("file_read", read_args)
    
    if "result" in read_response:
        read_result = json.loads(read_response["result"]["content"][0]["text"])
        print(f"   📖 Read {read_result['size']} characters")
        print(f"   Content preview: {repr(read_result['content'][:50])}...")
    
    # Clean up
    try:
        Path("/tmp/mcp_demo.txt").unlink()
        print("   🗑️  Cleaned up demo file")
    except:
        pass
    
    print(f"\n✅ Simple MCP Server demo completed!")
    print(f"🎯 Demonstrated: Resource listing, tool execution, file operations")


async def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Simple MCP Server")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run in demonstration mode instead of stdio server"
    )
    
    args = parser.parse_args()
    
    if args.demo:
        await run_demo_mode()
    else:
        await run_stdio_server()


if __name__ == "__main__":
    asyncio.run(main())