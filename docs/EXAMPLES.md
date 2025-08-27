# Usage Examples

This document provides practical examples of using the MCP File Manager for various tasks.

## Table of Contents

1. [Basic Usage](#basic-usage)
2. [File Management](#file-management)
3. [Configuration Management](#configuration-management)
4. [Log Analysis](#log-analysis)
5. [Code Analysis](#code-analysis)
6. [Advanced Workflows](#advanced-workflows)
7. [Integration Examples](#integration-examples)

## Basic Usage

### Starting the Server

```bash
# Basic server startup
python -m src.server.file_manager_server

# With specific base path
python -m src.server.file_manager_server --base-path /home/user/project

# With configuration file
python -m src.server.file_manager_server --config config.json --log-level DEBUG
```

### Using the Interactive CLI

```bash
# Start interactive CLI
python -m src.client.cli_interface

# Example session
mcp> help
mcp> ls /home/user/project
mcp> read README.md
mcp> search "*.py" src/
mcp> analyze src/main.py
mcp> quit
```

### Programmatic Client Usage

```python
import asyncio
from src.client.file_manager_client import FileManagerClient

async def main():
    client = FileManagerClient()
    
    try:
        await client.connect()
        
        # Basic operations
        resources = await client.list_resources()
        print(f"Available resources: {len(resources)}")
        
        tools = await client.list_tools()
        print(f"Available tools: {len(tools)}")
        
    finally:
        await client.disconnect()

asyncio.run(main())
```

## File Management

### Creating and Managing Files

```python
async def file_management_example():
    client = FileManagerClient()
    await client.connect()
    
    try:
        # Create a new file
        success = await client.create_file(
            "/tmp/example.txt",
            "Hello, World!\nThis is a test file."
        )
        print(f"File created: {success}")
        
        # Read the file
        content = await client.read_file("/tmp/example.txt")
        print(f"File content: {content}")
        
        # Search for files
        results = await client.search_files("example*", "/tmp")
        print(f"Found {results['total_matches']} files")
        
        # Analyze the text
        analysis = await client.analyze_text("/tmp/example.txt")
        print(f"Word count: {analysis['statistics']['total_words']}")
        
    finally:
        await client.disconnect()
```

### Directory Operations

```python
async def directory_example():
    client = FileManagerClient()
    await client.connect()
    
    try:
        # Create directory structure
        await client.call_tool("directory_create", {
            "path": "/tmp/test_project",
            "parents": True
        })
        
        # Create subdirectories
        for subdir in ["src", "tests", "docs"]:
            await client.call_tool("directory_create", {
                "path": f"/tmp/test_project/{subdir}"
            })
        
        # List directory contents
        listing = await client.list_directory("/tmp/test_project")
        print("Project structure:")
        for entry in listing["entries"]:
            print(f"  {entry['name']} ({entry['type']})")
        
        # Get directory tree
        tree_data = await client.get_file_explorer_resource(
            "tree", "/tmp/test_project", depth=2
        )
        print("\nDirectory tree:", tree_data["name"])
        
    finally:
        await client.disconnect()
```

### Advanced File Operations

```python
async def advanced_file_operations():
    client = FileManagerClient()
    await client.connect()
    
    try:
        # Create a Python script
        python_code = '''
def fibonacci(n):
    """Calculate Fibonacci number."""
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

def main():
    for i in range(10):
        print(f"fib({i}) = {fibonacci(i)}")

if __name__ == "__main__":
    main()
'''
        
        await client.create_file("/tmp/fibonacci.py", python_code)
        
        # Analyze the code
        analysis = await client.analyze_text("/tmp/fibonacci.py")
        print("Code statistics:")
        print(f"  Lines: {analysis['statistics']['total_lines']}")
        print(f"  Functions: {len([line for line in python_code.split('\n') if 'def ' in line])}")
        
        # Search for patterns in the code
        result = await client.call_tool("text_search", {
            "path": "/tmp/fibonacci.py",
            "pattern": r"def \w+",
            "case_sensitive": False
        })
        
        response = json.loads(result[0].text)
        print(f"Found {response['total_matches']} function definitions")
        
        # Transform the code (make backup first)
        await client.call_tool("text_replace", {
            "path": "/tmp/fibonacci.py",
            "search_pattern": "Fibonacci",
            "replacement": "Fibonacci Sequence",
            "dry_run": False,
            "backup": True
        })
        
    finally:
        await client.disconnect()
```

## Configuration Management

### Discovering and Analyzing Configurations

```python
async def config_management_example():
    client = FileManagerClient()
    await client.connect()
    
    try:
        # Create sample configuration files
        configs = {
            "/tmp/app.json": {
                "app_name": "MyApp",
                "version": "1.0.0",
                "database": {
                    "host": "localhost",
                    "port": 5432
                },
                "features": ["auth", "api", "web"]
            },
            "/tmp/settings.yaml": """
app_name: MyApp
version: 1.0.0
database:
  host: localhost
  port: 5432
debug: true
""",
            "/tmp/.env": """
API_KEY=secret123
DEBUG=true
DATABASE_URL=postgresql://localhost:5432/myapp
"""
        }
        
        # Create config files
        import json
        for path, content in configs.items():
            if isinstance(content, dict):
                content = json.dumps(content, indent=2)
            await client.create_file(path, content)
        
        # Discover configuration files
        config_discovery = await client.get_config_resource(
            "discover", path="/tmp", recursive="false"
        )
        
        print(f"Found {config_discovery['total_found']} config files:")
        for config in config_discovery["config_files"]:
            print(f"  {config['name']} ({config['format']})")
        
        # Analyze a specific config file
        app_config = await client.get_config_resource(
            "file", path="/tmp/app.json"
        )
        
        print("\nApp configuration:")
        parsed = app_config["parsed_content"]
        print(f"  App: {parsed['app_name']} v{parsed['version']}")
        print(f"  Database: {parsed['database']['host']}:{parsed['database']['port']}")
        
        # Compare configuration files
        compare_result = await client.get_config_resource(
            "compare", paths="/tmp/app.json,/tmp/settings.yaml"
        )
        
        print(f"\nComparison results:")
        print(f"  Common keys: {compare_result['common_keys']}")
        if compare_result['different_values']:
            print("  Different values:")
            for key, values in compare_result['different_values'].items():
                print(f"    {key}: {values}")
        
    finally:
        await client.disconnect()
```

### Configuration Validation

```python
async def config_validation_example():
    client = FileManagerClient()
    await client.connect()
    
    try:
        # Create configuration with potential issues
        problematic_config = {
            "app_name": "",  # Empty name
            "version": "1.0.0",
            "api_key": "secret123",  # Sensitive info
            "database": {
                "password": "admin123"  # Sensitive info
            }
        }
        
        import json
        await client.create_file(
            "/tmp/problematic.json", 
            json.dumps(problematic_config, indent=2)
        )
        
        # Analyze the configuration
        analysis = await client.get_config_resource(
            "file", path="/tmp/problematic.json"
        )
        
        validation = analysis["validation"]
        print("Configuration validation:")
        print(f"  Valid: {validation['is_valid']}")
        
        if validation["warnings"]:
            print("  Warnings:")
            for warning in validation["warnings"]:
                print(f"    - {warning}")
        
        if validation["errors"]:
            print("  Errors:")
            for error in validation["errors"]:
                print(f"    - {error}")
        
    finally:
        await client.disconnect()
```

## Log Analysis

### Basic Log Analysis

```python
async def log_analysis_example():
    client = FileManagerClient()
    await client.connect()
    
    try:
        # Create sample log file
        log_content = """2023-12-13 10:00:00 INFO Application started
2023-12-13 10:00:01 INFO Database connection established
2023-12-13 10:00:05 WARN High memory usage detected: 85%
2023-12-13 10:01:00 INFO User login: user123
2023-12-13 10:01:30 ERROR Failed to process request: timeout after 30s
2023-12-13 10:02:00 INFO Request processed successfully
2023-12-13 10:02:15 ERROR Database connection lost
2023-12-13 10:02:16 INFO Attempting database reconnection
2023-12-13 10:02:20 INFO Database connection restored
2023-12-13 10:03:00 WARN High CPU usage: 90%
2023-12-13 10:03:30 INFO Background task completed"""
        
        await client.create_file("/tmp/app.log", log_content)
        
        # Analyze the log file
        log_analysis = await client.get_log_resource(
            "summary", path="/tmp/app.log"
        )
        
        print("Log Analysis Summary:")
        file_info = log_analysis["file_info"]
        print(f"  Total lines: {file_info['total_lines']}")
        
        levels = log_analysis["log_levels"]
        print(f"  Log levels: {levels}")
        
        health = log_analysis["health_score"]
        print(f"  Health score: {health['score']} ({health['status']})")
        print(f"  Explanation: {health['explanation']}")
        
        # Get recent log entries
        tail_result = await client.get_log_resource(
            "tail", path="/tmp/app.log", lines="5"
        )
        
        print("\nRecent log entries:")
        for entry in tail_result["entries"][-3:]:
            print(f"  {entry}")
        
        # Search for specific patterns
        search_result = await client.get_log_resource(
            "search", path="/tmp/app.log", pattern="ERROR"
        )
        
        print(f"\nFound {search_result['matches_found']} error entries:")
        for match in search_result["matches"][:3]:
            print(f"  Line {match['line_number']}: {match['content']}")
        
    finally:
        await client.disconnect()
```

### Advanced Log Monitoring

```python
async def log_monitoring_example():
    client = FileManagerClient()
    await client.connect()
    
    try:
        # Create multiple log files
        logs = {
            "/tmp/access.log": """
127.0.0.1 - - [13/Dec/2023:10:00:00] "GET /api/users" 200 1234
127.0.0.1 - - [13/Dec/2023:10:00:01] "POST /api/login" 200 567
192.168.1.100 - - [13/Dec/2023:10:00:02] "GET /api/data" 404 0
127.0.0.1 - - [13/Dec/2023:10:00:03] "GET /api/status" 200 89
""",
            "/tmp/error.log": """
[2023-12-13 10:00:00] ERROR: Database timeout in query execution
[2023-12-13 10:00:30] ERROR: Failed to authenticate user: invalid token
[2023-12-13 10:01:00] ERROR: Memory allocation failed
[2023-12-13 10:01:15] ERROR: Connection pool exhausted
""",
            "/tmp/security.log": """
2023-12-13 10:00:00 SECURITY: Failed login attempt from 192.168.1.200
2023-12-13 10:00:15 SECURITY: Suspicious activity detected: multiple requests from 10.0.0.50
2023-12-13 10:00:30 SECURITY: Blocked IP address 192.168.1.200 after 5 failed attempts
"""
        }
        
        for path, content in logs.items():
            await client.create_file(path, content.strip())
        
        # Discover all log files
        discovery = await client.get_log_resource(
            "discover", path="/tmp"
        )
        
        print(f"Discovered {discovery['total_found']} log files:")
        for log_file in discovery["log_files"]:
            print(f"  {log_file['name']} ({log_file['size']} bytes)")
        
        # Analyze each log file
        for log_file in discovery["log_files"]:
            if log_file["name"].endswith(".log"):
                print(f"\nAnalyzing {log_file['name']}:")
                
                analysis = await client.get_log_resource(
                    "file", path=log_file["path"]
                )
                
                levels = analysis.get("log_levels", {})
                if levels:
                    print(f"  Log levels: {levels}")
                
                # Search for critical issues
                if "error" in log_file["name"].lower():
                    search_result = await client.get_log_resource(
                        "search", path=log_file["path"], pattern="ERROR"
                    )
                    print(f"  Error count: {search_result['matches_found']}")
                
                if "security" in log_file["name"].lower():
                    search_result = await client.get_log_resource(
                        "search", path=log_file["path"], pattern="SECURITY"
                    )
                    print(f"  Security events: {search_result['matches_found']}")
        
    finally:
        await client.disconnect()
```

## Code Analysis

### Analyzing Python Code

```python
async def code_analysis_example():
    client = FileManagerClient()
    await client.connect()
    
    try:
        # Create sample Python code with various issues
        python_code = '''
import os
import sys

# Global variable (not ideal)
GLOBAL_CONFIG = {"debug": True}

def process_data(data):
    """Process some data."""
    # No input validation
    result = []
    for item in data:
        # Potential security issue - eval
        value = eval(item["expression"])
        result.append(value)
    return result

def save_to_file(filename, data):
    # No error handling
    f = open(filename, 'w')  # Resource leak
    f.write(str(data))
    # File not closed

class DataProcessor:
    def __init__(self):
        self.data = []
        
    def add_data(self, item):
        self.data.append(item)  # No validation
        
    def process_all(self):
        return [self.process_single(item) for item in self.data]
    
    def process_single(self, item):
        # Complex nested logic
        if item:
            if isinstance(item, dict):
                if "value" in item:
                    if item["value"] > 0:
                        return item["value"] * 2
                    else:
                        return 0
                else:
                    return None
            else:
                return str(item)
        return None

if __name__ == "__main__":
    processor = DataProcessor()
    processor.add_data({"value": 5})
    processor.add_data({"expression": "2 + 2"})
    results = processor.process_all()
    save_to_file("output.txt", results)
'''
        
        await client.create_file("/tmp/sample_code.py", python_code)
        
        # Analyze the code with text analysis
        analysis = await client.analyze_text("/tmp/sample_code.py")
        
        print("Code Statistics:")
        stats = analysis["statistics"]
        print(f"  Lines: {stats['total_lines']}")
        print(f"  Words: {stats['total_words']}")
        print(f"  Characters: {stats['total_characters']}")
        print(f"  Average line length: {stats['average_line_length']:.1f}")
        
        readability = analysis.get("readability", {})
        if "complexity_score" in readability:
            print(f"  Complexity: {readability['complexity_level']} ({readability['complexity_score']})")
        
        # Search for potential issues
        issues_to_check = [
            ("eval usage", r"\beval\("),
            ("open without close", r"\bopen\(.*\)"),
            ("global variables", r"^[A-Z_]+ ="),
            ("TODO comments", r"#.*TODO"),
            ("FIXME comments", r"#.*FIXME")
        ]
        
        print("\nPotential Issues:")
        for issue_name, pattern in issues_to_check:
            result = await client.call_tool("text_search", {
                "path": "/tmp/sample_code.py",
                "pattern": pattern,
                "case_sensitive": False
            })
            
            response = json.loads(result[0].text)
            if response["success"] and response["total_matches"] > 0:
                print(f"  {issue_name}: {response['total_matches']} occurrences")
                for match in response["matches"][:2]:  # Show first 2
                    print(f"    Line {match['line_number']}: {match['line_content'].strip()}")
        
        # Generate code analysis prompt
        prompt_result = await client.get_prompt("analyze_code", {
            "file_path": "/tmp/sample_code.py",
            "language": "python",
            "focus_areas": "security, best practices, maintainability"
        })
        
        print("\nGenerated Analysis Prompt:")
        prompt_text = prompt_result.messages[0].content.text
        # Show first 200 characters of the prompt
        print(f"  {prompt_text[:200]}...")
        
    finally:
        await client.disconnect()
```

### Project Structure Analysis

```python
async def project_analysis_example():
    client = FileManagerClient()
    await client.connect()
    
    try:
        # Create a sample project structure
        project_files = {
            "/tmp/myproject/README.md": """
# My Project

A sample Python project demonstrating MCP integration.

## Features
- File processing
- Configuration management
- Logging
""",
            "/tmp/myproject/requirements.txt": """
requests==2.31.0
pydantic==2.5.0
fastapi==0.104.0
""",
            "/tmp/myproject/setup.py": """
from setuptools import setup, find_packages

setup(
    name="myproject",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "requests>=2.31.0",
        "pydantic>=2.5.0",
    ]
)
""",
            "/tmp/myproject/src/__init__.py": "",
            "/tmp/myproject/src/main.py": """
from .config import load_config
from .processor import DataProcessor

def main():
    config = load_config()
    processor = DataProcessor(config)
    processor.run()

if __name__ == "__main__":
    main()
""",
            "/tmp/myproject/src/config.py": """
import json
from pathlib import Path

def load_config(config_path="config.json"):
    if Path(config_path).exists():
        with open(config_path) as f:
            return json.load(f)
    return {"debug": False}
""",
            "/tmp/myproject/tests/test_main.py": """
import pytest
from src.main import main

def test_main():
    # Basic test
    assert main is not None
"""
        }
        
        # Create project structure
        for file_path, content in project_files.items():
            # Ensure directory exists
            await client.call_tool("directory_create", {
                "path": str(Path(file_path).parent),
                "parents": True,
                "exist_ok": True
            })
            await client.create_file(file_path, content.strip())
        
        # Analyze project structure
        tree_data = await client.get_file_explorer_resource(
            "tree", "/tmp/myproject", depth=3
        )
        
        print("Project Structure:")
        def print_tree(node, indent=0):
            prefix = "  " * indent
            icon = "📁" if node.get("type") == "directory" else "📄"
            print(f"{prefix}{icon} {node['name']}")
            for child in node.get("children", []):
                print_tree(child, indent + 1)
        
        print_tree(tree_data)
        
        # Discover configuration files
        config_discovery = await client.get_config_resource(
            "discover", path="/tmp/myproject", recursive="true"
        )
        
        print(f"\nConfiguration Files ({config_discovery['total_found']}):")
        for config in config_discovery["config_files"]:
            print(f"  {config['name']} ({config['format']})")
        
        # Analyze Python files
        search_result = await client.search_files("*.py", "/tmp/myproject")
        
        print(f"\nPython Files ({search_result['total_matches']}):")
        for match in search_result["matches"]:
            if match["name"].endswith(".py"):
                # Analyze each Python file
                analysis = await client.analyze_text(match["path"])
                stats = analysis["statistics"]
                print(f"  {match['name']}: {stats['total_lines']} lines, {stats['total_words']} words")
        
        # Generate project summary prompt
        prompt_result = await client.get_prompt("summarize_directory", {
            "directory_path": "/tmp/myproject",
            "depth": "2",
            "include_files": "true"
        })
        
        print("\nProject Summary Prompt Generated:")
        prompt_text = prompt_result.messages[0].content.text
        print(f"  Length: {len(prompt_text)} characters")
        print(f"  Preview: {prompt_text[:150]}...")
        
    finally:
        await client.disconnect()
```

## Advanced Workflows

### Automated Code Review Workflow

```python
async def code_review_workflow():
    """Automated code review workflow using MCP tools."""
    client = FileManagerClient()
    await client.connect()
    
    try:
        project_path = "/tmp/review_project"
        
        # Setup project for review
        await client.call_tool("directory_create", {
            "path": project_path,
            "parents": True
        })
        
        # Create code file with various issues
        code_content = '''
def process_user_input(user_input):
    # Security issue: SQL injection vulnerability
    query = f"SELECT * FROM users WHERE name = '{user_input}'"
    
    # Performance issue: inefficient loop
    results = []
    for i in range(len(users)):
        for j in range(len(users)):
            if users[i].id == users[j].parent_id:
                results.append(users[i])
    
    return results

# Style issue: inconsistent naming
def ProcessData(data):
    # Logic issue: no error handling
    return data / 0

class userManager:  # Style issue: class name should be PascalCase
    def __init__(self):
        self.users = []
    
    def add_user(self, user):
        # No validation
        self.users.append(user)
'''
        
        code_file = f"{project_path}/main.py"
        await client.create_file(code_file, code_content)
        
        print("🔍 Starting Automated Code Review")
        print("=" * 50)
        
        # Step 1: Basic analysis
        print("1. Basic Code Analysis...")
        analysis = await client.analyze_text(code_file)
        stats = analysis["statistics"]
        readability = analysis.get("readability", {})
        
        print(f"   Lines of code: {stats['total_lines']}")
        print(f"   Complexity: {readability.get('complexity_level', 'Unknown')}")
        
        # Step 2: Security check
        print("\n2. Security Analysis...")
        security_patterns = [
            ("SQL Injection", r"f\".*SELECT.*\{.*\}"),
            ("eval() usage", r"\beval\s*\("),
            ("exec() usage", r"\bexec\s*\("),
            ("shell injection", r"os\.system\(.*\{"),
        ]
        
        security_issues = []
        for issue_name, pattern in security_patterns:
            result = await client.call_tool("text_search", {
                "path": code_file,
                "pattern": pattern,
                "case_sensitive": False
            })
            
            response = json.loads(result[0].text)
            if response["success"] and response["total_matches"] > 0:
                security_issues.append((issue_name, response["total_matches"]))
                print(f"   ⚠️  {issue_name}: {response['total_matches']} occurrences")
        
        if not security_issues:
            print("   ✅ No obvious security issues found")
        
        # Step 3: Style check
        print("\n3. Style Analysis...")
        style_patterns = [
            ("camelCase functions", r"def [a-z]+[A-Z]"),
            ("lowercase classes", r"class [a-z]"),
            ("long lines", r".{100,}"),
            ("missing docstrings", r"def [^_].*:\s*\n\s*[^\"']"),
        ]
        
        style_issues = []
        for issue_name, pattern in style_patterns:
            result = await client.call_tool("text_search", {
                "path": code_file,
                "pattern": pattern,
                "case_sensitive": True
            })
            
            response = json.loads(result[0].text)
            if response["success"] and response["total_matches"] > 0:
                style_issues.append((issue_name, response["total_matches"]))
                print(f"   📝 {issue_name}: {response['total_matches']} occurrences")
        
        # Step 4: Generate comprehensive review prompt
        print("\n4. Generating Detailed Review...")
        prompt_result = await client.get_prompt("analyze_code", {
            "file_path": code_file,
            "language": "python",
            "focus_areas": "security, performance, style, best practices"
        })
        
        # Step 5: Create review report
        report_content = f"""# Code Review Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
File: {code_file}

## Summary
- Lines of code: {stats['total_lines']}
- Complexity: {readability.get('complexity_level', 'Unknown')}
- Security issues: {len(security_issues)}
- Style issues: {len(style_issues)}

## Security Issues
"""
        
        for issue_name, count in security_issues:
            report_content += f"- {issue_name}: {count} occurrences\n"
        
        report_content += "\n## Style Issues\n"
        for issue_name, count in style_issues:
            report_content += f"- {issue_name}: {count} occurrences\n"
        
        report_content += f"""
## Detailed Analysis Prompt
The following prompt can be used with an AI assistant for detailed analysis:

{prompt_result.messages[0].content.text[:500]}...
"""
        
        report_file = f"{project_path}/review_report.md"
        await client.create_file(report_file, report_content)
        
        print(f"\n✅ Review completed! Report saved to: {report_file}")
        print(f"📊 Found {len(security_issues)} security and {len(style_issues)} style issues")
        
    finally:
        await client.disconnect()

# Import required modules
import json
from datetime import datetime
```

### Batch File Processing Workflow

```python
async def batch_processing_workflow():
    """Process multiple files with automated analysis."""
    client = FileManagerClient()
    await client.connect()
    
    try:
        batch_dir = "/tmp/batch_process"
        await client.call_tool("directory_create", {
            "path": batch_dir,
            "parents": True
        })
        
        # Create multiple files to process
        files_to_create = {
            "data1.txt": "This is a sample text file with email@example.com and phone 123-456-7890.",
            "data2.txt": "Another file containing http://example.com and more content.",
            "config.json": '{"name": "test", "value": 42, "enabled": true}',
            "log.txt": "2023-12-13 ERROR: Something went wrong\n2023-12-13 INFO: Process completed",
            "code.py": "def hello():\n    print('Hello, World!')\n    return 'Hello'"
        }
        
        print("🔄 Starting Batch Processing Workflow")
        print("=" * 50)
        
        # Create files
        for filename, content in files_to_create.items():
            file_path = f"{batch_dir}/{filename}"
            await client.create_file(file_path, content)
        
        # Discover all files
        listing = await client.list_directory(batch_dir)
        print(f"📁 Processing {listing['summary']['files']} files...")
        
        results = {}
        
        # Process each file
        for entry in listing["entries"]:
            if entry["type"] == "file":
                file_path = f"{batch_dir}/{entry['name']}"
                filename = entry["name"]
                
                print(f"\n📄 Processing: {filename}")
                
                # Basic analysis
                analysis = await client.analyze_text(file_path)
                
                file_results = {
                    "filename": filename,
                    "size": entry["size"],
                    "stats": analysis["statistics"],
                    "patterns": analysis.get("patterns", {}),
                    "type": "unknown"
                }
                
                # Determine file type and specific processing
                if filename.endswith(".py"):
                    file_results["type"] = "python"
                    # Search for function definitions
                    func_search = await client.call_tool("text_search", {
                        "path": file_path,
                        "pattern": r"def \w+\(",
                        "case_sensitive": True
                    })
                    func_response = json.loads(func_search[0].text)
                    file_results["functions"] = func_response.get("total_matches", 0)
                    
                elif filename.endswith(".json"):
                    file_results["type"] = "config"
                    # Validate JSON structure
                    config_analysis = await client.get_config_resource(
                        "file", path=file_path
                    )
                    file_results["valid_json"] = config_analysis["validation"]["is_valid"]
                    file_results["keys"] = config_analysis["keys"]
                    
                elif filename.endswith(".txt") or filename.endswith(".log"):
                    if "log" in filename.lower():
                        file_results["type"] = "log"
                        # Analyze log levels
                        log_analysis = await client.get_log_resource(
                            "summary", path=file_path
                        )
                        file_results["log_levels"] = log_analysis.get("log_levels", {})
                        file_results["health_score"] = log_analysis.get("health_score", {})
                    else:
                        file_results["type"] = "text"
                
                # Common pattern analysis for all files
                if file_results["patterns"]:
                    interesting_patterns = {k: v for k, v in file_results["patterns"].items() if v > 0}
                    if interesting_patterns:
                        print(f"   🔍 Patterns found: {interesting_patterns}")
                
                results[filename] = file_results
                print(f"   ✅ Analysis complete")
        
        # Generate summary report
        print(f"\n📊 Generating Summary Report...")
        
        summary_content = f"""# Batch Processing Summary
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Directory: {batch_dir}
Files Processed: {len(results)}

## File Type Distribution
"""
        
        type_counts = {}
        total_size = 0
        total_lines = 0
        
        for filename, result in results.items():
            file_type = result["type"]
            type_counts[file_type] = type_counts.get(file_type, 0) + 1
            total_size += result["size"]
            total_lines += result["stats"]["total_lines"]
        
        for file_type, count in type_counts.items():
            summary_content += f"- {file_type}: {count} files\n"
        
        summary_content += f"""
## Overall Statistics
- Total files: {len(results)}
- Total size: {total_size} bytes
- Total lines: {total_lines}
- Average file size: {total_size / len(results):.1f} bytes

## Individual File Results
"""
        
        for filename, result in results.items():
            summary_content += f"\n### {filename}\n"
            summary_content += f"- Type: {result['type']}\n"
            summary_content += f"- Size: {result['size']} bytes\n"
            summary_content += f"- Lines: {result['stats']['total_lines']}\n"
            summary_content += f"- Words: {result['stats']['total_words']}\n"
            
            if result["type"] == "python" and "functions" in result:
                summary_content += f"- Functions: {result['functions']}\n"
            elif result["type"] == "config" and "valid_json" in result:
                summary_content += f"- Valid JSON: {result['valid_json']}\n"
                summary_content += f"- Keys: {len(result.get('keys', []))}\n"
            elif result["type"] == "log" and "health_score" in result:
                health = result["health_score"]
                summary_content += f"- Health Score: {health.get('score', 'N/A')}\n"
        
        # Save summary report
        report_path = f"{batch_dir}/batch_summary.md"
        await client.create_file(report_path, summary_content)
        
        print(f"✅ Batch processing complete!")
        print(f"📄 Summary report: {report_path}")
        print(f"📊 Processed {len(results)} files totaling {total_size} bytes")
        
    finally:
        await client.disconnect()
```

## Integration Examples

### Integration with External Tools

```python
import subprocess
import tempfile
from pathlib import Path

async def git_integration_example():
    """Example of integrating MCP with Git operations."""
    client = FileManagerClient()
    await client.connect()
    
    try:
        # Create a temporary git repository
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_path = Path(temp_dir) / "test_repo"
            repo_path.mkdir()
            
            # Initialize git repo
            subprocess.run(["git", "init"], cwd=repo_path, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo_path, check=True)
            subprocess.run(["git", "config", "user.name", "Test User"], cwd=repo_path, check=True)
            
            # Create files using MCP
            files_to_create = {
                "README.md": "# Test Repository\n\nThis is a test repository for MCP integration.",
                "src/main.py": "def main():\n    print('Hello, World!')\n\nif __name__ == '__main__':\n    main()",
                ".gitignore": "*.pyc\n__pycache__/\n.env",
                "requirements.txt": "requests==2.31.0\npydantic==2.5.0"
            }
            
            # Use MCP to create directory structure
            await client.call_tool("directory_create", {
                "path": str(repo_path / "src"),
                "parents": True
            })
            
            for rel_path, content in files_to_create.items():
                full_path = repo_path / rel_path
                await client.create_file(str(full_path), content)
            
            # Analyze the repository structure using MCP
            tree_data = await client.get_file_explorer_resource(
                "tree", str(repo_path), depth=2
            )
            
            print("Repository structure:")
            def print_tree(node, indent=0):
                prefix = "  " * indent
                icon = "📁" if node.get("type") == "directory" else "📄"
                print(f"{prefix}{icon} {node['name']}")
                for child in node.get("children", []):
                    print_tree(child, indent + 1)
            
            print_tree(tree_data)
            
            # Add files to git
            subprocess.run(["git", "add", "."], cwd=repo_path, check=True)
            subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=repo_path, check=True)
            
            # Use MCP to analyze the Python file
            main_py_path = repo_path / "src" / "main.py"
            analysis = await client.analyze_text(str(main_py_path))
            
            print(f"\nPython file analysis:")
            print(f"  Lines: {analysis['statistics']['total_lines']}")
            print(f"  Words: {analysis['statistics']['total_words']}")
            
            # Generate documentation prompt
            doc_prompt = await client.get_prompt("generate_docs", {
                "target_path": str(repo_path),
                "doc_type": "README",
                "audience": "developers"
            })
            
            print(f"\nDocumentation prompt generated ({len(doc_prompt.messages[0].content.text)} characters)")
            
            # Show git status
            result = subprocess.run(["git", "status", "--porcelain"], 
                                  cwd=repo_path, capture_output=True, text=True)
            print(f"Git status: {'Clean working directory' if not result.stdout else 'Modified files'}")
            
    finally:
        await client.disconnect()

async def ci_cd_integration_example():
    """Example of using MCP in a CI/CD pipeline context."""
    client = FileManagerClient()
    await client.connect()
    
    try:
        project_path = "/tmp/ci_project"
        
        # Simulate a project structure
        await client.call_tool("directory_create", {
            "path": project_path,
            "parents": True
        })
        
        # Create project files
        project_files = {
            "src/app.py": '''
import os
import json
from typing import Dict, Any

def load_config() -> Dict[str, Any]:
    """Load configuration from environment or file."""
    config_path = os.getenv("CONFIG_PATH", "config.json")
    if os.path.exists(config_path):
        with open(config_path) as f:
            return json.load(f)
    return {"debug": False, "port": 8000}

def main():
    config = load_config()
    print(f"Starting app with config: {config}")

if __name__ == "__main__":
    main()
''',
            "tests/test_app.py": '''
import pytest
from src.app import load_config

def test_load_config_default():
    config = load_config()
    assert "debug" in config
    assert "port" in config

def test_load_config_values():
    config = load_config()
    assert isinstance(config["debug"], bool)
    assert isinstance(config["port"], int)
''',
            "config.json": '''
{
    "debug": true,
    "port": 8080,
    "database": {
        "host": "localhost",
        "port": 5432
    },
    "logging": {
        "level": "INFO"
    }
}
''',
            ".github/workflows/ci.yml": '''
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: pytest
'''
        }
        
        # Create all project files
        for rel_path, content in project_files.items():
            full_path = f"{project_path}/{rel_path}"
            
            # Create directory if needed
            dir_path = str(Path(full_path).parent)
            await client.call_tool("directory_create", {
                "path": dir_path,
                "parents": True,
                "exist_ok": True
            })
            
            await client.create_file(full_path, content.strip())
        
        print("🚀 CI/CD Pipeline Analysis")
        print("=" * 40)
        
        # 1. Project structure analysis
        print("1. Analyzing project structure...")
        tree_data = await client.get_file_explorer_resource(
            "tree", project_path, depth=3
        )
        
        def count_files_by_type(node, counts=None):
            if counts is None:
                counts = {"py": 0, "json": 0, "yml": 0, "yaml": 0}
            
            if node.get("type") == "file":
                name = node.get("name", "")
                ext = Path(name).suffix.lower().lstrip(".")
                if ext in counts:
                    counts[ext] += 1
            
            for child in node.get("children", []):
                count_files_by_type(child, counts)
            
            return counts
        
        file_counts = count_files_by_type(tree_data)
        print(f"   Python files: {file_counts['py']}")
        print(f"   Config files: {file_counts['json']}")
        print(f"   CI/CD files: {file_counts['yml'] + file_counts['yaml']}")
        
        # 2. Code quality analysis
        print("\n2. Code quality analysis...")
        python_files = await client.search_files("*.py", project_path)
        
        total_issues = 0
        for py_file in python_files["matches"]:
            analysis = await client.analyze_text(py_file["path"])
            complexity = analysis.get("readability", {}).get("complexity_level", "Unknown")
            
            # Check for potential issues
            issues_found = 0
            
            # Check for missing docstrings
            search_result = await client.call_tool("text_search", {
                "path": py_file["path"],
                "pattern": r"def [^_].*:\s*\n\s*[^\"']",
                "case_sensitive": True
            })
            
            response = json.loads(search_result[0].text)
            if response["success"] and response["total_matches"] > 0:
                issues_found += response["total_matches"]
            
            total_issues += issues_found
            
            print(f"   {py_file['name']}: {complexity} complexity, {issues_found} issues")
        
        # 3. Configuration validation
        print("\n3. Configuration validation...")
        config_files = await client.get_config_resource(
            "discover", path=project_path, recursive="true"
        )
        
        for config in config_files["config_files"]:
            config_analysis = await client.get_config_resource(
                "file", path=config["path"]
            )
            
            validation = config_analysis["validation"]
            status = "✅ Valid" if validation["is_valid"] else "❌ Invalid"
            warnings = len(validation.get("warnings", []))
            
            print(f"   {config['name']}: {status}")
            if warnings > 0:
                print(f"     Warnings: {warnings}")
        
        # 4. Generate CI/CD report
        print("\n4. Generating CI/CD report...")
        
        report_content = f"""# CI/CD Pipeline Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Project: {project_path}

## Project Overview
- Python files: {file_counts['py']}
- Configuration files: {file_counts['json']}
- Total code quality issues: {total_issues}

## Quality Gate Status
"""
        
        # Define quality gates
        quality_gates = [
            ("Code files exist", file_counts['py'] > 0),
            ("Test files exist", any("test" in f["name"] for f in python_files["matches"])),
            ("Configuration valid", all(c["format"] != "unknown" for c in config_files["config_files"])),
            ("Code quality acceptable", total_issues < 5),
        ]
        
        all_passed = True
        for gate_name, passed in quality_gates:
            status = "✅ PASS" if passed else "❌ FAIL"
            report_content += f"- {gate_name}: {status}\n"
            if not passed:
                all_passed = False
        
        report_content += f"\n## Overall Status: {'✅ READY FOR DEPLOYMENT' if all_passed else '❌ NEEDS ATTENTION'}\n"
        
        if not all_passed:
            report_content += "\n## Recommendations\n"
            if total_issues >= 5:
                report_content += "- Address code quality issues before deployment\n"
            if file_counts['py'] == 0:
                report_content += "- No Python files found - verify project structure\n"
        
        # Save CI/CD report
        report_path = f"{project_path}/ci_report.md"
        await client.create_file(report_path, report_content)
        
        final_status = "✅ PASSED" if all_passed else "❌ FAILED"
        print(f"\n{final_status} CI/CD Analysis Complete")
        print(f"📄 Report saved: {report_path}")
        
        # Return status for CI/CD pipeline
        return 0 if all_passed else 1
        
    finally:
        await client.disconnect()

# Example usage
if __name__ == "__main__":
    import asyncio
    
    # Run examples
    asyncio.run(code_review_workflow())
    print("\n" + "="*60 + "\n")
    asyncio.run(batch_processing_workflow())
    print("\n" + "="*60 + "\n")
    asyncio.run(git_integration_example())
    print("\n" + "="*60 + "\n")
    
    # CI/CD example with exit code
    exit_code = asyncio.run(ci_cd_integration_example())
    print(f"CI/CD Pipeline Exit Code: {exit_code}")
```

These examples demonstrate the power and flexibility of the MCP File Manager for various real-world scenarios. The modular design makes it easy to combine different features and create custom workflows for your specific needs.

For more advanced usage, consider:

1. **Custom Resource Development**: Create specialized resources for your domain
2. **Tool Extensions**: Add domain-specific tools for your workflow
3. **Integration Patterns**: Connect with databases, APIs, and external services
4. **Monitoring and Alerting**: Build monitoring workflows using log analysis
5. **Automated Documentation**: Generate and maintain documentation automatically

The MCP architecture provides a solid foundation for building sophisticated automation tools while maintaining security and reliability.