#!/usr/bin/env python3
"""
Simple client demonstration that works with the simple server.
This shows basic MCP client-server communication without complex dependencies.
"""

import asyncio
import json
import sys
import subprocess
from pathlib import Path

class SimpleClient:
    """Simple MCP client for demonstration."""
    
    def __init__(self):
        self.server_command = [sys.executable, "-m", "src.server.file_manager_server"]
        
    async def communicate_with_server(self, request):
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
                        
            print(f"Server stderr: {stderr.decode()}")
            return None
            
        except Exception as e:
            print(f"Communication error: {e}")
            return None

    async def test_server_communication(self):
        """Test basic MCP protocol communication."""
        print("🚀 Simple MCP Client-Server Communication Test")
        print("="*60)
        
        # Test 1: Initialize
        print("\n1. 📡 Initialize Server")
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {}
        }
        
        response = await self.communicate_with_server(init_request)
        if response:
            print(f"   ✅ Server initialized: {response['result']['serverInfo']['name']}")
            print(f"   📋 Protocol version: {response['result']['protocolVersion']}")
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
        
        response = await self.communicate_with_server(list_resources_request)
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
        
        response = await self.communicate_with_server(list_tools_request)
        if response and "result" in response:
            tools = response["result"]["tools"]
            print(f"   ✅ Found {len(tools)} tools:")
            for tool in tools:
                print(f"     • {tool['name']}: {tool['description']}")
        else:
            print("   ❌ Failed to list tools")
        
        # Test 4: Call a Tool (create file)
        print("\n4. 📝 Test Tool Call (Create File)")
        call_tool_request = {
            "jsonrpc": "2.0",
            "id": 4, 
            "method": "tools/call",
            "params": {
                "name": "file_create",
                "arguments": {
                    "path": "/tmp/mcp_client_test.txt",
                    "content": "Hello from MCP Client!\nThis file was created via MCP protocol."
                }
            }
        }
        
        response = await self.communicate_with_server(call_tool_request)
        if response and "result" in response:
            result_data = json.loads(response["result"]["content"][0]["text"])
            if result_data.get("success"):
                print(f"   ✅ File created: {result_data['message']}")
            else:
                print(f"   ❌ Failed to create file: {result_data}")
        else:
            print("   ❌ Failed to call tool")
        
        # Test 5: Read the created file
        print("\n5. 📖 Test Tool Call (Read File)")
        read_tool_request = {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call", 
            "params": {
                "name": "file_read",
                "arguments": {
                    "path": "/tmp/mcp_client_test.txt"
                }
            }
        }
        
        response = await self.communicate_with_server(read_tool_request)
        if response and "result" in response:
            result_data = json.loads(response["result"]["content"][0]["text"])
            if result_data.get("success"):
                print(f"   ✅ File read successfully ({result_data['size']} chars)")
                print(f"   📄 Content preview: {repr(result_data['content'][:50])}...")
            else:
                print(f"   ❌ Failed to read file: {result_data}")
        else:
            print("   ❌ Failed to read file")
        
        # Clean up
        try:
            Path("/tmp/mcp_client_test.txt").unlink()
            print("   🗑️  Cleaned up test file")
        except:
            pass
        
        print("\n✅ MCP Client-Server Communication Test Complete!")
        print("🎯 Successfully demonstrated JSON-RPC protocol over stdio")
        print("💡 This shows the basic MCP communication pattern working correctly")


async def main():
    """Main entry point."""
    try:
        client = SimpleClient()
        await client.test_server_communication()
        return 0
    except KeyboardInterrupt:
        print("\n⚠️  Test interrupted by user")
        return 1
    except Exception as e:
        print(f"\n💥 Test failed: {e}")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)