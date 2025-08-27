#!/usr/bin/env python3
"""
Simple demonstration of the MCP File Manager without external dependencies.
This shows basic functionality using only standard library modules.
"""

import asyncio
import json
import logging
import sys
import tempfile
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Setup basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Mock the MCP types since we may not have the full MCP package
class MockTextContent:
    def __init__(self, text):
        self.text = text
        self.type = "text"

class MockResourceContents:
    def __init__(self, uri, text):
        self.uri = uri
        self.text = text
        self.mimeType = "application/json"

class MockResource:
    def __init__(self, uri, name, description):
        self.uri = uri
        self.name = name
        self.description = description

class MockTool:
    def __init__(self, name, description):
        self.name = name
        self.description = description

# Simple file manager implementation without MCP dependencies
class SimpleFileManager:
    """Simplified file manager for demonstration."""
    
    def __init__(self, base_path=None):
        self.base_path = Path(base_path or Path.cwd())
        logger.info(f"SimpleFileManager initialized with base path: {self.base_path}")
    
    def list_directory(self, path=None):
        """List directory contents."""
        target_path = Path(path) if path else self.base_path
        
        if not target_path.exists():
            raise ValueError(f"Directory not found: {target_path}")
        
        if not target_path.is_dir():
            raise ValueError(f"Path is not a directory: {target_path}")
        
        entries = []
        for item in target_path.iterdir():
            stat_info = item.stat()
            entries.append({
                "name": item.name,
                "type": "directory" if item.is_dir() else "file",
                "size": stat_info.st_size if item.is_file() else 0,
                "path": str(item)
            })
        
        return {
            "success": True,
            "directory_path": str(target_path),
            "total_entries": len(entries),
            "entries": sorted(entries, key=lambda x: x["name"])
        }
    
    def read_file(self, file_path):
        """Read file contents."""
        path = Path(file_path)
        
        if not path.exists():
            raise ValueError(f"File not found: {path}")
        
        if not path.is_file():
            raise ValueError(f"Path is not a file: {path}")
        
        try:
            content = path.read_text(encoding='utf-8')
            return {
                "success": True,
                "file_path": str(path),
                "content": content,
                "size": len(content)
            }
        except Exception as e:
            raise ValueError(f"Error reading file: {e}")
    
    def create_file(self, file_path, content):
        """Create a new file."""
        path = Path(file_path)
        
        try:
            # Create parent directories if needed
            path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write content
            path.write_text(content, encoding='utf-8')
            
            return {
                "success": True,
                "file_path": str(path),
                "size": len(content),
                "message": f"File created: {path.name}"
            }
        except Exception as e:
            raise ValueError(f"Error creating file: {e}")
    
    def analyze_text(self, file_path):
        """Analyze text file."""
        content_result = self.read_file(file_path)
        content = content_result["content"]
        
        lines = content.splitlines()
        words = content.split()
        
        # Basic pattern detection
        import re
        patterns = {
            "emails": len(re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', content)),
            "urls": len(re.findall(r'https?://[^\s]+', content)),
            "phone_numbers": len(re.findall(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', content))
        }
        
        return {
            "success": True,
            "file_path": str(file_path),
            "statistics": {
                "total_lines": len(lines),
                "total_words": len(words),
                "total_characters": len(content),
                "average_line_length": sum(len(line) for line in lines) / len(lines) if lines else 0,
                "average_word_length": sum(len(word) for word in words) / len(words) if words else 0
            },
            "patterns": patterns
        }
    
    def search_files(self, pattern, search_path=None):
        """Search for files matching pattern."""
        target_path = Path(search_path) if search_path else self.base_path
        
        matches = []
        
        # Simple filename pattern matching
        if pattern.startswith("*."):
            extension = pattern[1:]  # Remove *
            for file_path in target_path.rglob("*"):
                if file_path.is_file() and file_path.name.endswith(extension):
                    matches.append({
                        "name": file_path.name,
                        "path": str(file_path),
                        "size": file_path.stat().st_size
                    })
        else:
            # Simple substring search
            for file_path in target_path.rglob("*"):
                if file_path.is_file() and pattern.lower() in file_path.name.lower():
                    matches.append({
                        "name": file_path.name,
                        "path": str(file_path),
                        "size": file_path.stat().st_size
                    })
        
        return {
            "success": True,
            "pattern": pattern,
            "search_path": str(target_path),
            "total_matches": len(matches),
            "matches": matches[:10]  # Limit to first 10
        }


async def run_demonstration():
    """Run a comprehensive demonstration of the file manager."""
    print("🚀 MCP File Manager - Simple Demonstration")
    print("=" * 60)
    
    try:
        # Create a temporary workspace
        with tempfile.TemporaryDirectory() as temp_dir:
            workspace = Path(temp_dir) / "demo_workspace"
            workspace.mkdir()
            
            # Initialize file manager
            fm = SimpleFileManager(workspace)
            
            print(f"📁 Created demo workspace: {workspace}")
            
            # 1. Create some demo files
            print(f"\n1. 📝 Creating Demo Files")
            
            demo_files = {
                "hello.txt": "Hello, MCP World!\nThis is a demonstration file.",
                "sample.py": '''def greet(name):
    """Greet someone."""
    return f"Hello, {name}!"

def main():
    print(greet("MCP User"))

if __name__ == "__main__":
    main()
''',
                "config.json": json.dumps({
                    "app_name": "MCP Demo",
                    "version": "1.0.0",
                    "features": ["file_management", "text_analysis"],
                    "author": "MCP Learning Project"
                }, indent=2),
                "README.md": '''# Demo Project

This is a demonstration project for MCP File Manager.

## Features
- File operations
- Text analysis
- Configuration management

## Contact
Email: demo@example.com
Website: https://github.com/modelcontextprotocol
Phone: (555) 123-4567
''',
                "data/users.csv": '''name,email,active
Alice Johnson,alice@example.com,true
Bob Smith,bob@example.com,false
Carol Wilson,carol@example.com,true
'''
            }
            
            created_files = 0
            for filename, content in demo_files.items():
                try:
                    result = fm.create_file(workspace / filename, content)
                    if result["success"]:
                        created_files += 1
                        print(f"   ✅ Created {filename}")
                except Exception as e:
                    print(f"   ❌ Failed to create {filename}: {e}")
            
            print(f"   📊 Successfully created {created_files}/{len(demo_files)} files")
            
            # 2. List directory contents
            print(f"\n2. 📂 Directory Exploration")
            
            try:
                listing = fm.list_directory(workspace)
                print(f"   📁 Workspace contains {listing['total_entries']} items:")
                
                for entry in listing["entries"][:5]:  # Show first 5
                    icon = "📁" if entry["type"] == "directory" else "📄"
                    size_info = f" ({entry['size']} bytes)" if entry["type"] == "file" else ""
                    print(f"     {icon} {entry['name']}{size_info}")
                
                if listing['total_entries'] > 5:
                    print(f"     ... and {listing['total_entries'] - 5} more items")
                    
            except Exception as e:
                print(f"   ❌ Directory listing failed: {e}")
            
            # 3. File reading and analysis
            print(f"\n3. 📖 File Analysis")
            
            files_to_analyze = ["hello.txt", "sample.py", "README.md"]
            
            for filename in files_to_analyze:
                file_path = workspace / filename
                if file_path.exists():
                    print(f"\n   📄 Analyzing {filename}:")
                    
                    try:
                        # Read file content
                        read_result = fm.read_file(file_path)
                        print(f"     📊 Size: {read_result['size']} characters")
                        
                        # Analyze text
                        analysis = fm.analyze_text(file_path)
                        stats = analysis["statistics"]
                        patterns = analysis["patterns"]
                        
                        print(f"     📈 Lines: {stats['total_lines']}")
                        print(f"     📈 Words: {stats['total_words']}")
                        print(f"     📈 Avg line length: {stats['average_line_length']:.1f}")
                        
                        # Show patterns found
                        interesting_patterns = {k: v for k, v in patterns.items() if v > 0}
                        if interesting_patterns:
                            print(f"     🔍 Patterns: {interesting_patterns}")
                        
                    except Exception as e:
                        print(f"     ❌ Analysis failed: {e}")
            
            # 4. File search
            print(f"\n4. 🔍 File Search Demonstration")
            
            search_patterns = ["*.py", "*.md", "config"]
            
            for pattern in search_patterns:
                try:
                    results = fm.search_files(pattern, workspace)
                    print(f"   🔍 Searching for '{pattern}':")
                    print(f"     Found {results['total_matches']} matches")
                    
                    for match in results["matches"][:3]:  # Show first 3
                        print(f"     📄 {match['name']} ({match['size']} bytes)")
                        
                except Exception as e:
                    print(f"     ❌ Search failed: {e}")
            
            # 5. Configuration analysis
            print(f"\n5. ⚙️ Configuration Analysis")
            
            config_file = workspace / "config.json"
            if config_file.exists():
                try:
                    content_result = fm.read_file(config_file)
                    config_data = json.loads(content_result["content"])
                    
                    print(f"   📄 Configuration file analysis:")
                    print(f"     App: {config_data.get('app_name', 'Unknown')}")
                    print(f"     Version: {config_data.get('version', 'Unknown')}")
                    print(f"     Features: {len(config_data.get('features', []))}")
                    print(f"     Keys: {list(config_data.keys())}")
                    
                except Exception as e:
                    print(f"   ❌ Config analysis failed: {e}")
            
            # 6. Summary and statistics
            print(f"\n6. 📊 Demonstration Summary")
            
            # Count different file types
            all_files = fm.search_files("*", workspace)
            file_types = {}
            
            for match in all_files["matches"]:
                ext = Path(match["name"]).suffix.lower() or "no_extension"
                file_types[ext] = file_types.get(ext, 0) + 1
            
            print(f"   📁 Workspace statistics:")
            print(f"     Total files: {all_files['total_matches']}")
            print(f"     File types: {dict(file_types)}")
            
            # Size analysis
            total_size = sum(match["size"] for match in all_files["matches"])
            avg_size = total_size / len(all_files["matches"]) if all_files["matches"] else 0
            
            print(f"     Total size: {total_size} bytes")
            print(f"     Average file size: {avg_size:.1f} bytes")
            
            print(f"\n✅ Demonstration completed successfully!")
            print(f"   🎯 Created and analyzed {created_files} files")
            print(f"   🔍 Performed {len(search_patterns)} search operations")
            print(f"   📊 Analyzed file contents and patterns")
            print(f"   ⚙️ Processed configuration data")
            
            return True
            
    except Exception as e:
        print(f"❌ Demonstration failed: {e}")
        return False


async def main():
    """Main entry point."""
    try:
        success = await run_demonstration()
        
        if success:
            print(f"\n🎉 MCP File Manager demonstration completed successfully!")
            print(f"\nThis simplified demo showed:")
            print(f"  • File creation and management")
            print(f"  • Directory exploration")
            print(f"  • Text content analysis") 
            print(f"  • Pattern detection (emails, URLs, phone numbers)")
            print(f"  • File search capabilities")
            print(f"  • Configuration file processing")
            print(f"\nFor the full MCP implementation with server/client architecture:")
            print(f"  • Install dependencies: pip install mcp loguru rich click")
            print(f"  • Start server: python -m src.server.file_manager_server")
            print(f"  • Use client: python -m src.client.cli_interface")
            print(f"  • Run tests: python -m pytest tests/")
            
            return 0
        else:
            print(f"\n❌ Demonstration failed")
            return 1
            
    except KeyboardInterrupt:
        print(f"\n⚠️  Demonstration interrupted by user")
        return 1
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)