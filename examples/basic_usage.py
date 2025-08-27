#!/usr/bin/env python3
"""
Basic usage examples for the MCP File Manager.

This script demonstrates fundamental operations using the MCP client:
- Connecting to the server
- Listing resources, tools, and prompts
- Basic file operations
- Simple text analysis
"""

import asyncio
import json
import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.client.file_manager_client import FileManagerClient
from src.utils.logging_config import setup_logging


async def basic_connection_example():
    """Demonstrate basic connection and capability discovery."""
    print("🔗 Basic Connection Example")
    print("=" * 40)
    
    client = FileManagerClient()
    
    try:
        # Connect to server
        print("Connecting to MCP server...")
        await client.connect()
        print("✅ Connected successfully!")
        
        # Discover server capabilities
        print("\n📋 Discovering server capabilities...")
        
        # List resources
        resources = await client.list_resources()
        print(f"\n📁 Available Resources ({len(resources)}):")
        for resource in resources[:5]:  # Show first 5
            print(f"  • {resource.name}: {resource.description}")
        if len(resources) > 5:
            print(f"  ... and {len(resources) - 5} more")
        
        # List tools
        tools = await client.list_tools()
        print(f"\n🔧 Available Tools ({len(tools)}):")
        for tool in tools[:5]:  # Show first 5
            print(f"  • {tool.name}: {tool.description}")
        if len(tools) > 5:
            print(f"  ... and {len(tools) - 5} more")
        
        # List prompts
        prompts = await client.list_prompts()
        print(f"\n💬 Available Prompts ({len(prompts)}):")
        for prompt in prompts[:3]:  # Show first 3
            print(f"  • {prompt.name}: {prompt.description}")
        if len(prompts) > 3:
            print(f"  ... and {len(prompts) - 3} more")
        
        print(f"\n🎉 Server provides {len(resources)} resources, {len(tools)} tools, and {len(prompts)} prompts")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        await client.disconnect()
        print("🔌 Disconnected from server")
    
    return True


async def file_operations_example():
    """Demonstrate basic file operations."""
    print("\n📄 File Operations Example")
    print("=" * 40)
    
    client = FileManagerClient()
    
    try:
        await client.connect()
        
        # Create a temporary file for demonstration
        temp_file = "/tmp/mcp_demo.txt"
        demo_content = """Hello, MCP World!

This is a demonstration file created by the MCP File Manager.
It contains multiple lines and various content types:

- List item 1
- List item 2
- Email: demo@example.com
- URL: https://github.com/modelcontextprotocol
- Phone: (555) 123-4567

Some code:
def hello():
    return "Hello, World!"

The end.
"""
        
        print(f"📝 Creating demo file: {temp_file}")
        success = await client.create_file(temp_file, demo_content)
        if success:
            print("✅ File created successfully")
        else:
            print("❌ Failed to create file")
            return False
        
        # Read the file back
        print(f"\n📖 Reading file content...")
        content = await client.read_file(temp_file)
        print(f"File size: {len(content)} characters")
        print("First 100 characters:")
        print(f"  {repr(content[:100])}...")
        
        # Analyze the text
        print(f"\n🔍 Analyzing text content...")
        analysis = await client.analyze_text(temp_file)
        
        stats = analysis["statistics"]
        print("Text Statistics:")
        print(f"  • Lines: {stats['total_lines']}")
        print(f"  • Words: {stats['total_words']}")
        print(f"  • Characters: {stats['total_characters']}")
        print(f"  • Average line length: {stats['average_line_length']:.1f}")
        
        # Show patterns found
        patterns = analysis.get("patterns", {})
        if patterns:
            print("\nPatterns found:")
            for pattern, count in patterns.items():
                if count > 0:
                    print(f"  • {pattern}: {count}")
        
        # Show readability metrics
        readability = analysis.get("readability", {})
        if readability and "complexity_level" in readability:
            print(f"\nReadability: {readability['complexity_level']}")
            print(f"Complexity score: {readability['complexity_score']}")
        
        # Search within the file
        print(f"\n🔍 Searching for 'MCP' in the file...")
        search_result = await client.call_tool("text_search", {
            "path": temp_file,
            "pattern": "MCP",
            "case_sensitive": False,
            "context_lines": 1
        })
        
        response = json.loads(search_result[0].text)
        if response["success"]:
            matches = response["total_matches"]
            print(f"Found {matches} occurrences of 'MCP'")
            
            if matches > 0:
                print("First match:")
                first_match = response["matches"][0]
                print(f"  Line {first_match['line_number']}: {first_match['line_content'].strip()}")
        
        # Clean up
        print(f"\n🗑️ Cleaning up demo file...")
        result = await client.call_tool("file_delete", {
            "path": temp_file,
            "confirm": True
        })
        
        delete_response = json.loads(result[0].text)
        if delete_response["success"]:
            print("✅ Demo file deleted")
        
    except Exception as e:
        print(f"❌ Error in file operations: {e}")
        return False
    finally:
        await client.disconnect()
    
    return True


async def directory_exploration_example():
    """Demonstrate directory exploration capabilities."""
    print("\n📁 Directory Exploration Example")
    print("=" * 40)
    
    client = FileManagerClient()
    
    try:
        await client.connect()
        
        # Explore current directory
        current_dir = str(Path.cwd())
        print(f"📂 Exploring directory: {current_dir}")
        
        # Get directory listing
        listing = await client.list_directory(current_dir)
        
        print("\nDirectory Contents:")
        print(f"  Total items: {listing['summary']['total_entries']}")
        print(f"  Directories: {listing['summary']['directories']}")
        print(f"  Files: {listing['summary']['files']}")
        
        # Show first few entries
        print(f"\nFirst 5 entries:")
        for entry in listing["entries"][:5]:
            icon = "📁" if entry["type"] == "directory" else "📄"
            size_info = f" ({entry.get('size_formatted', entry.get('size', 'unknown'))})" if entry["type"] == "file" else ""
            print(f"  {icon} {entry['name']}{size_info}")
        
        # Get directory tree (limited depth)
        print(f"\n🌳 Directory tree (depth 2):")
        tree_data = await client.get_file_explorer_resource("tree", current_dir, depth=2)
        
        def print_tree(node, indent=0, max_items=3):
            """Print directory tree with limits."""
            if indent > 4:  # Limit depth for demo
                return
            
            prefix = "  " * indent
            icon = "📁" if node.get("type") == "directory" else "📄"
            print(f"{prefix}{icon} {node.get('name', 'unknown')}")
            
            children = node.get("children", [])
            for i, child in enumerate(children[:max_items]):
                print_tree(child, indent + 1, max_items)
            
            if len(children) > max_items:
                prefix_more = "  " * (indent + 1)
                print(f"{prefix_more}... and {len(children) - max_items} more items")
        
        print_tree(tree_data)
        
        # Search for specific file types
        print(f"\n🔍 Searching for Python files...")
        search_results = await client.search_files("*.py", current_dir, recursive=False)
        
        if search_results["total_matches"] > 0:
            print(f"Found {search_results['total_matches']} Python files:")
            for match in search_results["matches"][:3]:
                print(f"  📄 {match['name']}")
        else:
            print("  No Python files found in current directory")
        
    except Exception as e:
        print(f"❌ Error in directory exploration: {e}")
        return False
    finally:
        await client.disconnect()
    
    return True


async def prompt_generation_example():
    """Demonstrate prompt template usage."""
    print("\n💬 Prompt Generation Example")
    print("=" * 40)
    
    client = FileManagerClient()
    
    try:
        await client.connect()
        
        # Create a sample Python file for analysis
        sample_code = '''
def calculate_fibonacci(n):
    """Calculate the nth Fibonacci number."""
    if n <= 1:
        return n
    return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)

def main():
    """Main function to demonstrate Fibonacci calculation."""
    for i in range(10):
        result = calculate_fibonacci(i)
        print(f"fibonacci({i}) = {result}")

if __name__ == "__main__":
    main()
'''
        
        temp_code_file = "/tmp/fibonacci_demo.py"
        await client.create_file(temp_code_file, sample_code)
        print(f"📝 Created sample code file: {temp_code_file}")
        
        # Generate code analysis prompt
        print(f"\n🔍 Generating code analysis prompt...")
        analysis_prompt = await client.get_prompt("analyze_code", {
            "file_path": temp_code_file,
            "language": "python",
            "focus_areas": "performance, best practices"
        })
        
        prompt_text = analysis_prompt.messages[0].content.text
        print(f"Generated prompt length: {len(prompt_text)} characters")
        print("\nPrompt preview (first 300 characters):")
        print(f"  {prompt_text[:300]}...")
        
        # Generate documentation prompt
        print(f"\n📚 Generating documentation prompt...")
        doc_prompt = await client.get_prompt("generate_docs", {
            "target_path": temp_code_file,
            "doc_type": "API documentation",
            "audience": "developers"
        })
        
        doc_text = doc_prompt.messages[0].content.text
        print(f"Generated prompt length: {len(doc_text)} characters")
        print("\nDocumentation prompt preview (first 200 characters):")
        print(f"  {doc_text[:200]}...")
        
        # Generate debugging prompt for a common error
        print(f"\n🐛 Generating debug prompt...")
        debug_prompt = await client.get_prompt("debug_error", {
            "error_message": "RecursionError: maximum recursion depth exceeded",
            "context_path": temp_code_file,
            "environment": "Python 3.9, macOS"
        })
        
        debug_text = debug_prompt.messages[0].content.text
        print(f"Generated prompt length: {len(debug_text)} characters")
        print("\nDebug prompt preview (first 200 characters):")
        print(f"  {debug_text[:200]}...")
        
        # Clean up
        await client.call_tool("file_delete", {
            "path": temp_code_file,
            "confirm": True
        })
        print(f"\n🗑️ Cleaned up demo file")
        
    except Exception as e:
        print(f"❌ Error in prompt generation: {e}")
        return False
    finally:
        await client.disconnect()
    
    return True


async def main():
    """Run all basic usage examples."""
    print("🚀 MCP File Manager - Basic Usage Examples")
    print("=" * 60)
    
    # Setup logging
    setup_logging(level="WARNING")  # Reduce log noise
    
    examples = [
        ("Connection and Discovery", basic_connection_example),
        ("File Operations", file_operations_example),
        ("Directory Exploration", directory_exploration_example),
        ("Prompt Generation", prompt_generation_example),
    ]
    
    results = []
    
    for name, example_func in examples:
        print(f"\n🎯 Running: {name}")
        try:
            success = await example_func()
            results.append((name, success))
            if success:
                print(f"✅ {name} completed successfully")
            else:
                print(f"❌ {name} failed")
        except Exception as e:
            print(f"💥 {name} crashed: {e}")
            results.append((name, False))
    
    # Summary
    print(f"\n📊 Summary")
    print("=" * 30)
    
    successful = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  {status} {name}")
    
    print(f"\nResults: {successful}/{total} examples completed successfully")
    
    if successful == total:
        print("🎉 All examples completed successfully!")
        print("\nNext steps:")
        print("  • Try the interactive CLI: python -m src.client.cli_interface")
        print("  • Check out advanced examples in examples/advanced_features.py")
        print("  • Read the full documentation in docs/")
    else:
        print("⚠️  Some examples failed. Check the error messages above.")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)