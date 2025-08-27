#!/usr/bin/env python3
"""Working MCP client that bypasses stdio_client issues."""

import asyncio
import json
import sys
import subprocess
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

class WorkingMCPClient:
    """A working MCP client that communicates directly via subprocess."""
    
    def __init__(self, server_command=None, use_simple_server=False):
        if use_simple_server:
            self.server_command = [sys.executable, "-m", "src.server.simple_server"]
        else:
            self.server_command = server_command or [
                sys.executable, "-m", "src.server.file_manager_server"
            ]
        self.process = None
        self.request_id = 0
    
    async def connect(self):
        """Connect to the MCP server."""
        print(f"🔌 Connecting to server: {' '.join(self.server_command)}")
        
        self.process = await asyncio.create_subprocess_exec(
            *self.server_command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Initialize the session
        init_params = {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "roots": {
                    "listChanged": True
                },
                "sampling": {}
            },
            "clientInfo": {
                "name": "working-mcp-client",
                "version": "1.0.0"
            }
        }
        init_response = await self.send_request("initialize", init_params)
        
        print(f"   Initialize response: {init_response}")
        
        if init_response and "result" in init_response:
            server_info = init_response["result"].get("serverInfo", {})
            print(f"✅ Connected to {server_info.get('name', 'Unknown')} v{server_info.get('version', 'Unknown')}")
            print(f"   Protocol version: {init_response['result'].get('protocolVersion', 'Unknown')}")
            return True
        else:
            print("❌ Failed to initialize")
            return False
    
    async def send_request(self, method, params):
        """Send a JSON-RPC request and get response."""
        if not self.process:
            raise RuntimeError("Not connected")
        
        self.request_id += 1
        request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": method,
            "params": params
        }
        
        # Send request
        request_json = json.dumps(request) + "\n"
        self.process.stdin.write(request_json.encode())
        await self.process.stdin.drain()
        
        # Read response line by line until we get a JSON response
        while True:
            line = await self.process.stdout.readline()
            if not line:
                break
                
            line_str = line.decode('utf-8').strip()
            if line_str.startswith('{'):
                try:
                    return json.loads(line_str)
                except json.JSONDecodeError:
                    continue
    
    async def list_resources(self):
        """List available resources."""
        print("📚 Listing resources...")
        response = await self.send_request("resources/list", {})
        
        print(f"   Response: {response}")
        
        if response and "result" in response:
            resources = response["result"].get("resources", [])
            print(f"   Found {len(resources)} resources:")
            for resource in resources:
                print(f"     • {resource.get('name', 'Unknown')}: {resource.get('description', 'No description')}")
            return resources
        else:
            print("   ❌ Failed to list resources")
            return []
    
    async def list_tools(self):
        """List available tools."""
        print("🔧 Listing tools...")
        response = await self.send_request("tools/list", {})
        
        if response and "result" in response:
            tools = response["result"].get("tools", [])
            print(f"   Found {len(tools)} tools:")
            for tool in tools:
                print(f"     • {tool.get('name', 'Unknown')}: {tool.get('description', 'No description')}")
            return tools
        else:
            print("   ❌ Failed to list tools")
            return []
    
    async def list_prompts(self):
        """List available prompts."""
        print("💬 Listing prompts...")
        response = await self.send_request("prompts/list", {})
        
        if response and "result" in response:
            prompts = response["result"].get("prompts", [])
            print(f"   Found {len(prompts)} prompts:")
            for prompt in prompts:
                print(f"     • {prompt.get('name', 'Unknown')}: {prompt.get('description', 'No description')}")
            return prompts
        else:
            print("   ❌ Failed to list prompts")
            return []
    
    async def disconnect(self):
        """Disconnect from the server."""
        if self.process:
            self.process.terminate()
            await self.process.wait()
            print("🔌 Disconnected")

async def test_working_client():
    """Test the working MCP client."""
    print("🚀 Testing Working MCP Client")
    print("=" * 50)
    
    # Test with simple server
    print("Testing with Simple Server:")
    client = WorkingMCPClient(use_simple_server=True)
    
    try:
        # Connect
        connected = await client.connect()
        if not connected:
            return
        
        # Test all operations
        await client.list_resources()
        print()
        await client.list_tools() 
        print()
        await client.list_prompts()
        
        print("\n✅ Working MCP Client test completed successfully!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await client.disconnect()

if __name__ == "__main__":
    asyncio.run(test_working_client())