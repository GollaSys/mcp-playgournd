#!/usr/bin/env python3
"""
Advanced features demonstration for the MCP File Manager.

This script showcases advanced capabilities:
- Resource discovery and analysis
- Batch processing workflows
- Configuration management
- Log analysis and monitoring
- Integration patterns
"""

import asyncio
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from client.file_manager_client import FileManagerClient
from utils.logging_config import setup_logging


async def resource_discovery_showcase():
    """Demonstrate advanced resource discovery and analysis."""
    print("🔍 Advanced Resource Discovery")
    print("=" * 40)
    
    client = FileManagerClient()
    
    try:
        await client.connect()
        
        # Create a complex project structure
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir) / "complex_project"
            project_path.mkdir()
            
            print(f"📁 Creating complex project in: {project_path}")
            
            # Create project structure
            structure = {
                "src/app.py": '''
from flask import Flask, jsonify, request
import logging
import os

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

@app.route('/api/health')
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})

@app.route('/api/data/<int:item_id>')  
def get_data(item_id):
    """Get data by ID."""
    # Simulate database lookup
    data = {"id": item_id, "name": f"Item {item_id}"}
    app.logger.info(f"Retrieved data for ID: {item_id}")
    return jsonify(data)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
''',
                "src/config.py": '''
import os
import json
from pathlib import Path

class Config:
    """Application configuration."""
    
    def __init__(self):
        self.debug = os.environ.get("DEBUG", "false").lower() == "true"
        self.port = int(os.environ.get("PORT", 5000))
        self.database_url = os.environ.get("DATABASE_URL", "sqlite:///app.db")
        
    def load_from_file(self, config_path):
        """Load additional config from JSON file."""
        if Path(config_path).exists():
            with open(config_path) as f:
                config_data = json.load(f)
                for key, value in config_data.items():
                    setattr(self, key, value)
''',
                "config/app.json": json.dumps({
                    "app_name": "Complex Demo App",
                    "version": "2.1.0",
                    "features": {
                        "api_v1": True,
                        "authentication": True,
                        "rate_limiting": True
                    },
                    "database": {
                        "pool_size": 10,
                        "timeout": 30
                    },
                    "logging": {
                        "level": "INFO",
                        "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
                    }
                }, indent=2),
                "config/database.yml": '''
development:
  adapter: postgresql
  database: myapp_dev
  username: postgres
  password: password
  host: localhost
  port: 5432

production:
  adapter: postgresql  
  database: myapp_prod
  username: <%= ENV['DB_USERNAME'] %>
  password: <%= ENV['DB_PASSWORD'] %>
  host: <%= ENV['DB_HOST'] %>
  port: 5432
''',
                "logs/app.log": '''
2023-12-13 10:00:00,123 - app - INFO - Application starting up
2023-12-13 10:00:00,125 - app - INFO - Configuration loaded successfully
2023-12-13 10:00:01,200 - werkzeug - INFO - * Running on all addresses (0.0.0.0)
2023-12-13 10:00:01,201 - werkzeug - INFO - * Running on http://127.0.0.1:5000
2023-12-13 10:00:05,456 - app - INFO - Retrieved data for ID: 123
2023-12-13 10:00:08,789 - app - WARNING - Rate limit approaching for client 192.168.1.100
2023-12-13 10:00:10,012 - app - INFO - Retrieved data for ID: 456
2023-12-13 10:00:15,333 - app - ERROR - Database connection failed: timeout after 30s
2023-12-13 10:00:15,334 - app - INFO - Attempting database reconnection (1/3)
2023-12-13 10:00:20,555 - app - INFO - Database connection restored
2023-12-13 10:00:25,678 - app - INFO - Retrieved data for ID: 789
''',
                "logs/access.log": '''
192.168.1.100 - - [13/Dec/2023:10:00:05 +0000] "GET /api/health" 200 45 "-" "curl/7.68.0"
192.168.1.101 - - [13/Dec/2023:10:00:06 +0000] "GET /api/data/123" 200 78 "-" "Python-requests/2.28.1"
192.168.1.100 - - [13/Dec/2023:10:00:07 +0000] "GET /api/health" 200 45 "-" "curl/7.68.0"
192.168.1.102 - - [13/Dec/2023:10:00:10 +0000] "GET /api/data/456" 200 78 "-" "Python-requests/2.28.1"
192.168.1.100 - - [13/Dec/2023:10:00:25 +0000] "GET /api/data/789" 200 78 "-" "PostmanRuntime/7.32.3"
''',
                "tests/test_app.py": '''
import pytest
from src.app import app

@pytest.fixture
def client():
    """Test client fixture."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_check(client):
    """Test health check endpoint."""
    response = client.get('/api/health')
    assert response.status_code == 200
    assert 'status' in response.get_json()

def test_get_data(client):
    """Test data retrieval endpoint."""
    response = client.get('/api/data/123')
    assert response.status_code == 200
    data = response.get_json()
    assert data['id'] == 123
''',
                "requirements.txt": '''
Flask==2.3.3
python-dotenv==1.0.0
psycopg2-binary==2.9.7
pytest==7.4.2
pytest-flask==1.2.0
''',
                "README.md": '''
# Complex Demo Application

A Flask-based web application demonstrating MCP integration capabilities.

## Features

- RESTful API endpoints
- Health monitoring
- Database integration
- Comprehensive logging
- Configuration management

## Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Configure environment variables
3. Run the application: `python src/app.py`

## API Endpoints

- `GET /api/health` - Health check
- `GET /api/data/<id>` - Retrieve data by ID

## Configuration

The application supports configuration via:
- Environment variables
- JSON configuration files
- YAML database configuration
'''
            }
            
            # Create all files
            for rel_path, content in structure.items():
                file_path = project_path / rel_path
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_text(content.strip())
            
            print(f"✅ Created project with {len(structure)} files")
            
            # 1. Comprehensive resource discovery
            print(f"\n🔍 1. Resource Discovery Analysis")
            
            # Discover file structure
            tree_data = await client.get_file_explorer_resource(
                "tree", str(project_path), depth=3
            )
            
            def analyze_tree(node, stats=None):
                if stats is None:
                    stats = {"files": 0, "dirs": 0, "python": 0, "config": 0, "logs": 0}
                
                if node.get("type") == "file":
                    stats["files"] += 1
                    name = node.get("name", "").lower()
                    if name.endswith(".py"):
                        stats["python"] += 1
                    elif name.endswith((".json", ".yml", ".yaml", ".ini")):
                        stats["config"] += 1
                    elif name.endswith(".log"):
                        stats["logs"] += 1
                elif node.get("type") == "directory":
                    stats["dirs"] += 1
                
                for child in node.get("children", []):
                    analyze_tree(child, stats)
                
                return stats
            
            project_stats = analyze_tree(tree_data)
            print(f"   📊 Project contains:")
            print(f"      • Total files: {project_stats['files']}")
            print(f"      • Directories: {project_stats['dirs']}")
            print(f"      • Python files: {project_stats['python']}")
            print(f"      • Config files: {project_stats['config']}")
            print(f"      • Log files: {project_stats['logs']}")
            
            # 2. Configuration analysis
            print(f"\n⚙️  2. Configuration Analysis")
            
            config_discovery = await client.get_config_resource(
                "discover", path=str(project_path), recursive="true"
            )
            
            print(f"   Found {config_discovery['total_found']} configuration files:")
            
            config_analysis = {}
            for config_file in config_discovery["config_files"]:
                print(f"   📄 {config_file['name']} ({config_file['format']})")
                
                # Analyze each config file
                file_analysis = await client.get_config_resource(
                    "file", path=config_file["path"]
                )
                
                config_analysis[config_file["name"]] = {
                    "format": file_analysis["format"],
                    "keys": len(file_analysis.get("keys", [])),
                    "valid": file_analysis["validation"]["is_valid"],
                    "warnings": len(file_analysis["validation"].get("warnings", []))
                }
                
                print(f"      Keys: {config_analysis[config_file['name']]['keys']}, "
                      f"Valid: {config_analysis[config_file['name']]['valid']}")
            
            # 3. Log analysis
            print(f"\n📋 3. Log File Analysis")
            
            log_discovery = await client.get_log_resource(
                "discover", path=str(project_path)
            )
            
            print(f"   Found {log_discovery['total_found']} log files:")
            
            for log_file in log_discovery["log_files"]:
                print(f"\n   📄 Analyzing {log_file['name']}:")
                
                # Comprehensive log analysis
                log_analysis = await client.get_log_resource(
                    "summary", path=log_file["path"]
                )
                
                # Show key metrics
                if "log_levels" in log_analysis:
                    levels = log_analysis["log_levels"]
                    print(f"      Log levels: {dict(levels)}")
                
                if "health_score" in log_analysis:
                    health = log_analysis["health_score"]
                    print(f"      Health: {health['score']}/100 ({health['status']})")
                
                # Search for errors
                if levels.get("ERROR", 0) > 0:
                    error_search = await client.get_log_resource(
                        "search", path=log_file["path"], pattern="ERROR"
                    )
                    print(f"      🚨 Found {error_search['matches_found']} errors")
                    
                    if error_search["matches"]:
                        first_error = error_search["matches"][0]
                        print(f"         Example: Line {first_error['line_number']}")
            
            # 4. Code analysis
            print(f"\n💻 4. Source Code Analysis")
            
            python_files = await client.search_files("*.py", str(project_path))
            print(f"   Analyzing {python_files['total_matches']} Python files:")
            
            total_lines = 0
            total_functions = 0
            
            for py_file in python_files["matches"]:
                analysis = await client.analyze_text(py_file["path"])
                stats = analysis["statistics"]
                
                # Count functions
                func_search = await client.call_tool("text_search", {
                    "path": py_file["path"],
                    "pattern": r"def \w+\(",
                    "case_sensitive": True
                })
                func_response = json.loads(func_search[0].text)
                func_count = func_response.get("total_matches", 0) if func_response["success"] else 0
                
                total_lines += stats["total_lines"]
                total_functions += func_count
                
                complexity = analysis.get("readability", {}).get("complexity_level", "Unknown")
                
                print(f"      📄 {py_file['name']}: {stats['total_lines']} lines, "
                      f"{func_count} functions, {complexity} complexity")
            
            print(f"   📊 Totals: {total_lines} lines of code, {total_functions} functions")
            
            # 5. Generate comprehensive project report
            print(f"\n📊 5. Generating Project Report")
            
            report = {
                "project_name": "Complex Demo Application",
                "analyzed_at": datetime.now().isoformat(),
                "structure": project_stats,
                "configurations": config_analysis,
                "code_metrics": {
                    "total_lines": total_lines,
                    "total_functions": total_functions,
                    "python_files": python_files['total_matches']
                },
                "health_indicators": {
                    "config_files_valid": all(c["valid"] for c in config_analysis.values()),
                    "has_tests": any("test" in f["name"] for f in python_files["matches"]),
                    "has_documentation": (project_path / "README.md").exists()
                }
            }
            
            report_file = project_path / "analysis_report.json"
            await client.create_file(str(report_file), json.dumps(report, indent=2))
            
            print(f"   💾 Saved comprehensive report: {report_file}")
            print(f"   ✅ Project analysis complete!")
            
            # Display summary
            print(f"\n🎯 Analysis Summary:")
            health_score = sum(report["health_indicators"].values()) / len(report["health_indicators"]) * 100
            print(f"   Project Health Score: {health_score:.0f}%")
            
            indicators = report["health_indicators"]
            print(f"   ✅ Valid configs: {'Yes' if indicators['config_files_valid'] else 'No'}")
            print(f"   ✅ Has tests: {'Yes' if indicators['has_tests'] else 'No'}")
            print(f"   ✅ Has documentation: {'Yes' if indicators['has_documentation'] else 'No'}")
    
    except Exception as e:
        print(f"❌ Error in resource discovery: {e}")
        return False
    finally:
        await client.disconnect()
    
    return True


async def batch_processing_workflow():
    """Demonstrate advanced batch processing capabilities."""
    print("\n🔄 Advanced Batch Processing")
    print("=" * 40)
    
    client = FileManagerClient()
    
    try:
        await client.connect()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            batch_path = Path(temp_dir) / "batch_workspace"
            batch_path.mkdir()
            
            print(f"📁 Creating batch processing workspace: {batch_path}")
            
            # Create diverse file types for processing
            files_to_process = {
                "data/users.json": json.dumps([
                    {"id": 1, "name": "Alice Johnson", "email": "alice@example.com", "active": True},
                    {"id": 2, "name": "Bob Smith", "email": "bob@example.com", "active": False},
                    {"id": 3, "name": "Carol Wilson", "email": "carol@example.com", "active": True}
                ], indent=2),
                
                "scripts/processor.py": '''
import json
import sys
from pathlib import Path

def process_user_data(input_file, output_file):
    """Process user data and generate report."""
    with open(input_file) as f:
        users = json.load(f)
    
    active_users = [user for user in users if user["active"]]
    inactive_users = [user for user in users if not user["active"]]
    
    report = {
        "total_users": len(users),
        "active_users": len(active_users),
        "inactive_users": len(inactive_users),
        "active_emails": [user["email"] for user in active_users]
    }
    
    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"Processed {len(users)} users, generated report: {output_file}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: processor.py <input> <output>")
        sys.exit(1)
    
    process_user_data(sys.argv[1], sys.argv[2])
''',
                
                "config/processing.yaml": '''
batch_settings:
  max_files_per_batch: 100
  timeout_seconds: 300
  parallel_workers: 4

input_validation:
  max_file_size: 10MB
  allowed_extensions: [".json", ".csv", ".txt", ".py"]
  
output_settings:
  format: json
  compression: false
  backup_original: true

logging:
  level: INFO
  file: "batch_processing.log"
''',
                
                "logs/processing.log": '''
2023-12-13 14:00:00 INFO BatchProcessor - Starting batch processing job
2023-12-13 14:00:01 INFO BatchProcessor - Found 15 files to process
2023-12-13 14:00:01 INFO BatchProcessor - Validating input files
2023-12-13 14:00:02 INFO BatchProcessor - All files validated successfully
2023-12-13 14:00:02 INFO BatchProcessor - Starting parallel processing (4 workers)
2023-12-13 14:00:05 INFO Worker-1 - Processing file: data1.json (1/4)
2023-12-13 14:00:06 INFO Worker-2 - Processing file: data2.json (2/4)
2023-12-13 14:00:07 INFO Worker-3 - Processing file: data3.json (3/4)
2023-12-13 14:00:08 INFO Worker-4 - Processing file: data4.json (4/4)
2023-12-13 14:00:10 WARN BatchProcessor - File data5.json skipped: size exceeds limit
2023-12-13 14:00:12 INFO BatchProcessor - Processed 4/5 files successfully
2023-12-13 14:00:12 INFO BatchProcessor - Generating summary report
2023-12-13 14:00:13 INFO BatchProcessor - Batch processing completed
''',
                
                "docs/batch_guide.md": '''
# Batch Processing Guide

## Overview
This document describes the batch processing workflow for data transformation tasks.

## Supported Operations
- JSON data transformation
- CSV file processing
- Log file analysis
- Configuration validation

## Usage Examples

### Basic Processing
```bash
python scripts/processor.py data/input.json reports/output.json
```

### Batch Mode
```bash
python scripts/batch_processor.py --input-dir data/ --output-dir reports/
```

## Configuration
Processing behavior can be configured via `config/processing.yaml`.

See the configuration file for all available options.
''',
                
                "reports/README.txt": "This directory contains generated reports from batch processing operations.",
            }
            
            # Create all files
            for rel_path, content in files_to_process.items():
                file_path = batch_path / rel_path
                file_path.parent.mkdir(parents=True, exist_ok=True)
                await client.create_file(str(file_path), content)
            
            print(f"✅ Created {len(files_to_process)} files for batch processing")
            
            # 1. Discover and categorize files
            print(f"\n🔍 1. File Discovery and Categorization")
            
            all_files = await client.search_files("*", str(batch_path), recursive=True)
            
            # Categorize files by type
            categories = {
                "data": [],
                "scripts": [],
                "config": [],
                "logs": [],
                "docs": [],
                "other": []
            }
            
            for file_info in all_files["matches"]:
                path_parts = Path(file_info["path"]).parts
                if "data" in path_parts:
                    categories["data"].append(file_info)
                elif "scripts" in path_parts:
                    categories["scripts"].append(file_info)
                elif "config" in path_parts:
                    categories["config"].append(file_info)
                elif "logs" in path_parts:
                    categories["logs"].append(file_info)
                elif "docs" in path_parts:
                    categories["docs"].append(file_info)
                else:
                    categories["other"].append(file_info)
            
            for category, files in categories.items():
                if files:
                    print(f"   📂 {category.title()}: {len(files)} files")
            
            # 2. Parallel analysis of different file types
            print(f"\n⚡ 2. Parallel File Analysis")
            
            analysis_tasks = []
            
            # Analyze data files
            for data_file in categories["data"]:
                print(f"   📊 Analyzing data file: {Path(data_file['path']).name}")
                
                if data_file["name"].endswith(".json"):
                    # Validate JSON and analyze structure
                    config_analysis = await client.get_config_resource(
                        "file", path=data_file["path"]
                    )
                    
                    if config_analysis["validation"]["is_valid"]:
                        parsed = config_analysis["parsed_content"]
                        if isinstance(parsed, list):
                            print(f"      ✅ Valid JSON array with {len(parsed)} items")
                        elif isinstance(parsed, dict):
                            print(f"      ✅ Valid JSON object with {len(parsed)} keys")
                    else:
                        print(f"      ❌ Invalid JSON file")
            
            # Analyze scripts
            for script_file in categories["scripts"]:
                print(f"   🐍 Analyzing script: {Path(script_file['path']).name}")
                
                analysis = await client.analyze_text(script_file["path"])
                stats = analysis["statistics"]
                
                # Count functions and classes
                func_search = await client.call_tool("text_search", {
                    "path": script_file["path"],
                    "pattern": r"def \w+\(",
                    "case_sensitive": True
                })
                func_response = json.loads(func_search[0].text)
                func_count = func_response.get("total_matches", 0) if func_response["success"] else 0
                
                class_search = await client.call_tool("text_search", {
                    "path": script_file["path"],
                    "pattern": r"class \w+",
                    "case_sensitive": True
                })
                class_response = json.loads(class_search[0].text)
                class_count = class_response.get("total_matches", 0) if class_response["success"] else 0
                
                print(f"      📊 {stats['total_lines']} lines, {func_count} functions, {class_count} classes")
                
                # Check for imports
                import_search = await client.call_tool("text_search", {
                    "path": script_file["path"],
                    "pattern": r"^import |^from .* import",
                    "case_sensitive": True
                })
                import_response = json.loads(import_search[0].text)
                import_count = import_response.get("total_matches", 0) if import_response["success"] else 0
                
                print(f"      📦 {import_count} import statements")
            
            # Analyze configuration files
            for config_file in categories["config"]:
                print(f"   ⚙️  Analyzing config: {Path(config_file['path']).name}")
                
                config_analysis = await client.get_config_resource(
                    "file", path=config_file["path"]
                )
                
                validation = config_analysis["validation"]
                print(f"      ✅ Valid: {validation['is_valid']}")
                
                if validation["warnings"]:
                    print(f"      ⚠️  Warnings: {len(validation['warnings'])}")
                
                keys = config_analysis.get("keys", [])
                if keys:
                    print(f"      🔑 Keys: {len(keys)} ({', '.join(keys[:3])}{'...' if len(keys) > 3 else ''})")
            
            # Analyze log files
            for log_file in categories["logs"]:
                print(f"   📋 Analyzing log: {Path(log_file['path']).name}")
                
                log_analysis = await client.get_log_resource(
                    "summary", path=log_file["path"]
                )
                
                if "log_levels" in log_analysis:
                    levels = log_analysis["log_levels"]
                    total_entries = sum(levels.values())
                    print(f"      📊 {total_entries} log entries")
                    
                    if levels.get("ERROR", 0) > 0:
                        print(f"      🚨 {levels['ERROR']} errors found")
                    if levels.get("WARN", 0) > 0:
                        print(f"      ⚠️  {levels['WARN']} warnings found")
                
                if "health_score" in log_analysis:
                    health = log_analysis["health_score"]
                    print(f"      💊 Health score: {health['score']}/100 ({health['status']})")
            
            # 3. Generate comprehensive batch report
            print(f"\n📊 3. Generating Batch Processing Report")
            
            batch_report = {
                "batch_id": f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "processed_at": datetime.now().isoformat(),
                "workspace": str(batch_path),
                "file_categories": {cat: len(files) for cat, files in categories.items() if files},
                "total_files": len(all_files["matches"]),
                "processing_summary": {
                    "data_files_processed": len(categories["data"]),
                    "scripts_analyzed": len(categories["scripts"]),
                    "configs_validated": len(categories["config"]),
                    "logs_analyzed": len(categories["logs"]),
                    "docs_processed": len(categories["docs"])
                },
                "quality_metrics": {
                    "valid_configs": len([cf for cf in categories["config"]]),  # Simplified for demo
                    "scripts_with_functions": len(categories["scripts"]),
                    "log_files_healthy": len(categories["logs"])
                }
            }
            
            # Save batch report
            report_file = batch_path / "batch_report.json"
            await client.create_file(str(report_file), json.dumps(batch_report, indent=2))
            
            print(f"   💾 Saved batch report: {report_file}")
            
            # 4. Demonstrate batch transformations
            print(f"\n🔄 4. Batch Transformations")
            
            # Transform the JSON data file
            users_file = batch_path / "data" / "users.json"
            if users_file.exists():
                print(f"   🔄 Processing user data...")
                
                # Read and analyze the data
                content = await client.read_file(str(users_file))
                users_data = json.loads(content)
                
                # Create summary
                active_users = [u for u in users_data if u["active"]]
                summary = {
                    "total_users": len(users_data),
                    "active_users": len(active_users),
                    "user_emails": [u["email"] for u in users_data],
                    "generated_at": datetime.now().isoformat()
                }
                
                # Save processed data
                summary_file = batch_path / "reports" / "user_summary.json"
                summary_file.parent.mkdir(exist_ok=True)
                await client.create_file(str(summary_file), json.dumps(summary, indent=2))
                
                print(f"      ✅ Generated user summary: {summary['total_users']} total, {summary['active_users']} active")
            
            # 5. Final summary
            print(f"\n🎯 Batch Processing Summary:")
            print(f"   📁 Processed {batch_report['total_files']} files in {len(batch_report['file_categories'])} categories")
            print(f"   📊 Data files: {batch_report['processing_summary']['data_files_processed']}")
            print(f"   🐍 Scripts: {batch_report['processing_summary']['scripts_analyzed']}")
            print(f"   ⚙️  Configs: {batch_report['processing_summary']['configs_validated']}")
            print(f"   📋 Logs: {batch_report['processing_summary']['logs_analyzed']}")
            print(f"   📚 Docs: {batch_report['processing_summary']['docs_processed']}")
            print(f"   ✅ Batch processing workflow completed successfully!")
    
    except Exception as e:
        print(f"❌ Error in batch processing: {e}")
        return False
    finally:
        await client.disconnect()
    
    return True


async def integration_patterns_demo():
    """Demonstrate integration patterns and advanced workflows."""
    print("\n🔗 Integration Patterns Demo")
    print("=" * 40)
    
    client = FileManagerClient()
    
    try:
        await client.connect()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            integration_path = Path(temp_dir) / "integration_demo"
            integration_path.mkdir()
            
            print(f"📁 Setting up integration demo: {integration_path}")
            
            # 1. Multi-format data processing
            print(f"\n📊 1. Multi-format Data Processing")
            
            # Create data in different formats
            data_formats = {
                "data.json": {
                    "users": [
                        {"id": 1, "name": "Alice", "department": "Engineering"},
                        {"id": 2, "name": "Bob", "department": "Sales"},
                        {"id": 3, "name": "Carol", "department": "Marketing"}
                    ],
                    "metadata": {"version": "1.0", "created": "2023-12-13"}
                },
                "config.yml": '''
application:
  name: "Integration Demo"
  version: "2.0.0"
  
database:
  host: "localhost"
  port: 5432
  name: "demo_db"
  
features:
  - authentication
  - logging
  - monitoring
''',
                "settings.ini": '''
[app]
debug=true
port=8080
workers=4

[logging]
level=INFO
format=%(asctime)s - %(levelname)s - %(message)s

[cache]
type=redis
host=localhost
port=6379
'''
            }
            
            for filename, content in data_formats.items():
                file_path = integration_path / filename
                if isinstance(content, dict):
                    content = json.dumps(content, indent=2)
                await client.create_file(str(file_path), content)
            
            print(f"   ✅ Created {len(data_formats)} files in different formats")
            
            # Discover and analyze all configuration formats
            config_discovery = await client.get_config_resource(
                "discover", path=str(integration_path), recursive="false"
            )
            
            unified_config = {}
            for config_file in config_discovery["config_files"]:
                print(f"   📄 Processing {config_file['name']} ({config_file['format']})")
                
                file_analysis = await client.get_config_resource(
                    "file", path=config_file["path"]
                )
                
                if file_analysis["validation"]["is_valid"]:
                    parsed_content = file_analysis["parsed_content"]
                    unified_config[config_file["name"]] = {
                        "format": config_file["format"],
                        "content": parsed_content,
                        "keys": len(file_analysis.get("keys", []))
                    }
                    print(f"      ✅ Successfully parsed {unified_config[config_file['name']]['keys']} keys")
            
            # 2. Cross-format analysis and comparison
            print(f"\n🔄 2. Cross-format Analysis")
            
            # Compare configurations
            config_paths = [cf["path"] for cf in config_discovery["config_files"][:2]]  # Compare first two
            if len(config_paths) >= 2:
                comparison = await client.get_config_resource(
                    "compare", paths=",".join(config_paths)
                )
                
                print(f"   📊 Configuration Comparison:")
                print(f"      Common keys: {len(comparison['common_keys'])}")
                print(f"      Unique keys: {len(comparison['unique_keys'])}")
                print(f"      Different values: {len(comparison['different_values'])}")
            
            # 3. Automated workflow simulation
            print(f"\n🤖 3. Automated Workflow Simulation")
            
            # Simulate a data processing workflow
            workflow_steps = [
                "Data validation",
                "Format standardization", 
                "Content analysis",
                "Report generation"
            ]
            
            workflow_results = {}
            
            for i, step in enumerate(workflow_steps, 1):
                print(f"   {i}. {step}...")
                
                if step == "Data validation":
                    # Validate all configuration files
                    valid_files = 0
                    for config_name, config_data in unified_config.items():
                        if config_data["content"]:  # Has parsed content
                            valid_files += 1
                    
                    workflow_results[step] = {
                        "status": "completed",
                        "result": f"{valid_files}/{len(unified_config)} files valid"
                    }
                    
                elif step == "Format standardization":
                    # Convert all to JSON format (simulate)
                    standardized = {}
                    for config_name, config_data in unified_config.items():
                        standardized[config_name.replace(".", "_json")] = config_data["content"]
                    
                    workflow_results[step] = {
                        "status": "completed", 
                        "result": f"Standardized {len(standardized)} configurations to JSON"
                    }
                    
                elif step == "Content analysis":
                    # Analyze content patterns
                    total_keys = sum(config_data["keys"] for config_data in unified_config.values())
                    unique_formats = len(set(config_data["format"] for config_data in unified_config.values()))
                    
                    workflow_results[step] = {
                        "status": "completed",
                        "result": f"Analyzed {total_keys} total keys across {unique_formats} formats"
                    }
                    
                elif step == "Report generation":
                    # Generate workflow report
                    report = {
                        "workflow_id": f"workflow_{datetime.now().strftime('%H%M%S')}",
                        "completed_at": datetime.now().isoformat(),
                        "steps_completed": len(workflow_steps),
                        "configurations_processed": len(unified_config),
                        "workflow_results": workflow_results
                    }
                    
                    report_file = integration_path / "workflow_report.json"
                    await client.create_file(str(report_file), json.dumps(report, indent=2))
                    
                    workflow_results[step] = {
                        "status": "completed",
                        "result": f"Generated report: {report_file.name}"
                    }
                
                print(f"      ✅ {workflow_results[step]['result']}")
            
            # 4. Advanced prompt generation with context
            print(f"\n💬 4. Context-Aware Prompt Generation")
            
            # Generate analysis prompt with full context
            context_prompt = await client.get_prompt("summarize_directory", {
                "directory_path": str(integration_path),
                "depth": "2",
                "include_files": "true"
            })
            
            prompt_length = len(context_prompt.messages[0].content.text)
            print(f"   📝 Generated directory summary prompt: {prompt_length} characters")
            
            # Generate configuration analysis prompt
            config_prompt = await client.get_prompt("analyze_code", {
                "file_path": str(integration_path / "data.json"),
                "language": "json",
                "focus_areas": "structure, validation, best practices"
            })
            
            config_prompt_length = len(config_prompt.messages[0].content.text)
            print(f"   📝 Generated config analysis prompt: {config_prompt_length} characters")
            
            # 5. Integration summary
            print(f"\n🎯 Integration Demo Summary:")
            
            summary_stats = {
                "formats_processed": len(set(config_data["format"] for config_data in unified_config.values())),
                "total_configurations": len(unified_config),
                "workflow_steps_completed": len([r for r in workflow_results.values() if r["status"] == "completed"]),
                "prompts_generated": 2,
                "files_created": len(data_formats) + 1  # +1 for report
            }
            
            for metric, value in summary_stats.items():
                print(f"   📊 {metric.replace('_', ' ').title()}: {value}")
            
            print(f"   ✅ Integration patterns demonstration completed!")
            
    except Exception as e:
        print(f"❌ Error in integration demo: {e}")
        return False
    finally:
        await client.disconnect()
    
    return True


async def main():
    """Run all advanced feature demonstrations."""
    print("🚀 MCP File Manager - Advanced Features Demo")
    print("=" * 60)
    
    # Setup minimal logging
    setup_logging(level="ERROR")
    
    demos = [
        ("Resource Discovery Showcase", resource_discovery_showcase),
        ("Batch Processing Workflow", batch_processing_workflow),
        ("Integration Patterns", integration_patterns_demo),
    ]
    
    results = []
    
    for name, demo_func in demos:
        print(f"\n🎯 Running: {name}")
        try:
            success = await demo_func()
            results.append((name, success))
            if success:
                print(f"✅ {name} completed successfully")
            else:
                print(f"❌ {name} failed")
        except Exception as e:
            print(f"💥 {name} crashed: {e}")
            results.append((name, False))
    
    # Final summary
    print(f"\n📊 Advanced Features Demo Summary")
    print("=" * 50)
    
    successful = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  {status} {name}")
    
    print(f"\nResults: {successful}/{total} demonstrations completed successfully")
    
    if successful == total:
        print("🎉 All advanced features demonstrated successfully!")
        print("\nYou've seen:")
        print("  • Complex project analysis and resource discovery")
        print("  • Sophisticated batch processing workflows")
        print("  • Multi-format integration patterns")
        print("  • Context-aware prompt generation")
        print("  • Automated reporting and workflow orchestration")
        print("\nNext steps:")
        print("  • Explore the full API reference in docs/API_REFERENCE.md")
        print("  • Try building your own custom resources and tools")
        print("  • Integrate MCP with your existing development workflows")
    else:
        print("⚠️  Some demonstrations failed. Check the error messages above.")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)