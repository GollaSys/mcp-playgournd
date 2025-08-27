# API Reference

Complete reference for all resources, tools, and prompts in the MCP File Manager.

## Table of Contents

1. [Resources](#resources)
2. [Tools](#tools)
3. [Prompts](#prompts)
4. [Client API](#client-api)
5. [Error Codes](#error-codes)

## Resources

Resources provide read-only access to data through standardized URIs.

### File Explorer Resources

#### Directory Listing
**URI:** `file://explorer/directory?path=<path>`

Lists the contents of a directory with detailed metadata.

**Parameters:**
- `path` (required): Directory path to list

**Response:**
```json
{
  "path": "/path/to/directory",
  "total_items": 15,
  "directories": 5,
  "files": 10,
  "entries": [
    {
      "name": "file.txt",
      "type": "file",
      "size": 1024,
      "size_formatted": "1.0 KB",
      "modified": "Wed Dec 13 10:30:00 2023",
      "permissions": "644",
      "extension": ".txt"
    }
  ]
}
```

#### File Information
**URI:** `file://explorer/file?path=<path>`

Gets detailed information about a specific file.

**Parameters:**
- `path` (required): File path to examine

**Response:**
```json
{
  "name": "example.py",
  "size": 2048,
  "size_formatted": "2.0 KB",
  "modified": "Wed Dec 13 10:30:00 2023",
  "is_file": true,
  "is_dir": false,
  "permissions": "644",
  "extension": ".py",
  "preview": "def hello():\n    print('Hello, World!')\n..."
}
```

#### Directory Tree
**URI:** `file://explorer/tree?path=<path>&depth=<depth>`

Gets hierarchical directory structure.

**Parameters:**
- `path` (required): Root directory path
- `depth` (optional, default=3): Maximum depth to traverse

**Response:**
```json
{
  "name": "project",
  "path": "/path/to/project",
  "type": "directory",
  "children": [
    {
      "name": "src",
      "type": "directory", 
      "children": [...]
    },
    {
      "name": "README.md",
      "type": "file",
      "size": 1024
    }
  ]
}
```

### Configuration Resources

#### Configuration File
**URI:** `config://reader/file?path=<path>`

Reads and parses a configuration file.

**Parameters:**
- `path` (required): Configuration file path

**Response:**
```json
{
  "file_path": "/path/to/config.json",
  "format": "json",
  "raw_content": "{\n  \"key\": \"value\"\n}",
  "parsed_content": {
    "key": "value"
  },
  "keys": ["key"],
  "validation": {
    "is_valid": true,
    "warnings": [],
    "errors": []
  }
}
```

#### Discover Configuration Files
**URI:** `config://reader/discover?path=<path>&recursive=<bool>`

Finds configuration files in a directory.

**Parameters:**
- `path` (required): Directory to search
- `recursive` (optional, default=true): Search recursively

**Response:**
```json
{
  "search_path": "/path/to/search",
  "recursive": true,
  "total_found": 3,
  "config_files": [
    {
      "name": "config.json",
      "path": "/path/to/config.json",
      "format": "json",
      "size": 1024,
      "preview": {
        "keys": ["app_name", "version"],
        "type": "dict"
      }
    }
  ]
}
```

#### Compare Configurations
**URI:** `config://reader/compare?paths=<path1>,<path2>,<path3>`

Compares multiple configuration files.

**Parameters:**
- `paths` (required): Comma-separated list of config file paths

**Response:**
```json
{
  "files": ["/path/to/config1.json", "/path/to/config2.json"],
  "common_keys": ["app_name", "version"],
  "unique_keys": {
    "debug": ["/path/to/config1.json"]
  },
  "different_values": {
    "version": {
      "/path/to/config1.json": "1.0.0",
      "/path/to/config2.json": "2.0.0"
    }
  },
  "summary": {
    "total_files": 2,
    "common_keys_count": 2,
    "unique_keys_count": 1,
    "conflicting_values": 1
  }
}
```

### Log Monitor Resources

#### Log File Analysis
**URI:** `logs://monitor/file?path=<path>`

Comprehensive analysis of a log file.

**Parameters:**
- `path` (required): Log file path

**Response:**
```json
{
  "file_info": {
    "path": "/var/log/app.log",
    "size": 1048576,
    "total_lines": 5000
  },
  "log_levels": {
    "ERROR": 15,
    "WARN": 45,
    "INFO": 4000,
    "DEBUG": 940
  },
  "error_analysis": {
    "total_errors": 15,
    "recent_errors": [...],
    "error_rate": 0.003
  },
  "health_score": {
    "score": 85.5,
    "status": "good",
    "explanation": "Based on 0.30% error rate and 0.90% warning rate"
  }
}
```

#### Discover Log Files
**URI:** `logs://monitor/discover?path=<path>`

Finds log files in a directory.

**Parameters:**
- `path` (required): Directory to search

**Response:**
```json
{
  "search_path": "/var/log",
  "total_found": 8,
  "log_files": [
    {
      "name": "app.log",
      "path": "/var/log/app.log",
      "size": 1048576,
      "modified": 1702462200,
      "preview": {
        "lines": 5000,
        "sample_entries": [...],
        "estimated_level_distribution": {...}
      }
    }
  ]
}
```

#### Log Tail
**URI:** `logs://monitor/tail?path=<path>&lines=<count>`

Gets recent entries from a log file.

**Parameters:**
- `path` (required): Log file path
- `lines` (optional, default=100): Number of recent lines

**Response:**
```json
{
  "file_path": "/var/log/app.log",
  "total_lines": 5000,
  "requested_lines": 100,
  "returned_lines": 100,
  "entries": [
    "2023-12-13 10:30:00 INFO Application started",
    "2023-12-13 10:30:01 ERROR Connection failed"
  ],
  "analysis": {
    "levels": {"ERROR": 5, "INFO": 95},
    "errors_in_tail": 5
  }
}
```

## Tools

Tools perform actions and can modify state.

### File Operations

#### file_create
Creates a new file with specified content.

**Parameters:**
```json
{
  "path": "string (required) - File path",
  "content": "string (required) - File content", 
  "encoding": "string (default: utf-8) - File encoding",
  "overwrite": "boolean (default: false) - Overwrite existing file"
}
```

**Response:**
```json
{
  "success": true,
  "message": "File created successfully: /path/to/file.txt",
  "file_info": {...},
  "operation": "create"
}
```

#### file_read
Reads the contents of a file.

**Parameters:**
```json
{
  "path": "string (required) - File path",
  "encoding": "string (default: utf-8) - File encoding",
  "max_size": "integer (default: 10485760) - Max file size in bytes"
}
```

**Response:**
```json
{
  "success": true,
  "file_info": {...},
  "content": "file contents here",
  "encoding": "utf-8",
  "operation": "read"
}
```

#### file_update
Updates an existing file with new content.

**Parameters:**
```json
{
  "path": "string (required) - File path",
  "content": "string (required) - New content",
  "encoding": "string (default: utf-8) - File encoding", 
  "backup": "boolean (default: true) - Create backup"
}
```

**Response:**
```json
{
  "success": true,
  "message": "File updated successfully",
  "file_info": {...},
  "backup_created": true,
  "backup_path": "/path/to/file.txt.bak",
  "operation": "update"
}
```

#### file_delete
Deletes a file (requires confirmation).

**Parameters:**
```json
{
  "path": "string (required) - File path",
  "confirm": "boolean (default: false) - Confirmation required"
}
```

**Response:**
```json
{
  "success": true,
  "message": "File deleted successfully",
  "deleted_file_info": {...},
  "operation": "delete"
}
```

#### file_search
Searches for files by name or content.

**Parameters:**
```json
{
  "pattern": "string (required) - Search pattern",
  "search_path": "string (default: .) - Directory to search",
  "recursive": "boolean (default: true) - Search recursively",
  "include_content": "boolean (default: false) - Search file contents",
  "max_results": "integer (default: 100) - Maximum results"
}
```

**Response:**
```json
{
  "success": true,
  "search_pattern": "*.py",
  "total_matches": 15,
  "matches": [
    {
      "name": "main.py",
      "path": "/project/src/main.py",
      "size": 2048,
      "match_type": ["filename"]
    }
  ],
  "operation": "search"
}
```

### Directory Operations

#### directory_create
Creates a new directory.

**Parameters:**
```json
{
  "path": "string (required) - Directory path",
  "parents": "boolean (default: true) - Create parent directories",
  "exist_ok": "boolean (default: false) - Don't error if exists"
}
```

#### directory_list
Lists directory contents with detailed information.

**Parameters:**
```json
{
  "path": "string (required) - Directory path",
  "recursive": "boolean (default: false) - List recursively",
  "include_hidden": "boolean (default: false) - Include hidden files",
  "sort_by": "string (default: name) - Sort by: name, size, modified, type",
  "max_depth": "integer (default: 3) - Max depth for recursive listing"
}
```

#### directory_remove
Removes a directory (requires confirmation).

**Parameters:**
```json
{
  "path": "string (required) - Directory path",
  "recursive": "boolean (default: false) - Remove contents",
  "confirm": "boolean (default: false) - Confirmation required"
}
```

#### directory_copy
Copies a directory and its contents.

**Parameters:**
```json
{
  "source_path": "string (required) - Source directory",
  "dest_path": "string (required) - Destination directory", 
  "overwrite": "boolean (default: false) - Overwrite destination"
}
```

#### directory_move
Moves/renames a directory.

**Parameters:**
```json
{
  "source_path": "string (required) - Source directory",
  "dest_path": "string (required) - Destination directory",
  "overwrite": "boolean (default: false) - Overwrite destination"
}
```

### Text Processing

#### text_analyze
Analyzes text files for patterns, statistics, and readability.

**Parameters:**
```json
{
  "path": "string (required) - Text file path",
  "encoding": "string (default: utf-8) - File encoding",
  "include_stats": "boolean (default: true) - Include statistics",
  "include_patterns": "boolean (default: true) - Include pattern analysis",
  "include_readability": "boolean (default: true) - Include readability metrics"
}
```

**Response:**
```json
{
  "success": true,
  "analysis": {
    "file_path": "/path/to/file.txt",
    "statistics": {
      "total_characters": 5000,
      "total_lines": 100,
      "total_words": 800,
      "average_line_length": 50.0,
      "average_word_length": 5.2
    },
    "patterns": {
      "emails": 3,
      "urls": 5,
      "phone_numbers": 2
    },
    "readability": {
      "complexity_score": 65.5,
      "complexity_level": "Medium",
      "average_sentence_length": 15.2
    }
  }
}
```

#### text_search
Searches for patterns in text files with context.

**Parameters:**
```json
{
  "path": "string (required) - Text file path",
  "pattern": "string (required) - Search pattern (regex)",
  "case_sensitive": "boolean (default: false) - Case sensitive search",
  "context_lines": "integer (default: 2) - Context lines around matches",
  "max_matches": "integer (default: 100) - Maximum matches"
}
```

#### text_replace
Finds and replaces text in files.

**Parameters:**
```json
{
  "path": "string (required) - Text file path",
  "search_pattern": "string (required) - Pattern to find",
  "replacement": "string (required) - Replacement text",
  "case_sensitive": "boolean (default: false) - Case sensitive",
  "regex_mode": "boolean (default: false) - Use regex",
  "backup": "boolean (default: true) - Create backup",
  "dry_run": "boolean (default: true) - Show preview only"
}
```

#### text_transform
Applies transformations to text files.

**Parameters:**
```json
{
  "path": "string (required) - Text file path",
  "operation": "string (required) - Transform: uppercase, lowercase, title_case, strip_whitespace, normalize_line_endings",
  "backup": "boolean (default: true) - Create backup"
}
```

#### execute_command
Executes safe system commands.

**Parameters:**
```json
{
  "command": "array (required) - Command and arguments",
  "timeout": "integer (default: 30) - Timeout in seconds",
  "working_directory": "string (optional) - Working directory"
}
```

## Prompts

Prompt templates for generating structured prompts.

### analyze_code
Analyzes code files for best practices and issues.

**Arguments:**
- `file_path` (required): Path to code file
- `language` (optional): Programming language 
- `focus_areas` (optional): Specific areas to focus on

### generate_docs
Generates documentation for code files or projects.

**Arguments:**
- `target_path` (required): Path to file or directory
- `doc_type` (optional): Type of documentation
- `audience` (optional): Target audience

### review_logs
Analyzes log files for issues and patterns.

**Arguments:**
- `log_path` (required): Path to log file
- `time_range` (optional): Time range to focus on
- `severity_level` (optional): Minimum severity level

### summarize_directory
Creates a summary of directory contents and purpose.

**Arguments:**
- `directory_path` (required): Path to directory
- `depth` (optional): Analysis depth (1-3)
- `include_files` (optional): Include individual file analysis

### debug_error
Helps debug errors by analyzing error messages and context.

**Arguments:**
- `error_message` (required): Error message or stack trace
- `context_path` (optional): Path to relevant code/log
- `environment` (optional): Environment details

### refactor_suggestions
Suggests refactoring improvements for code.

**Arguments:**
- `code_path` (required): Path to code file/directory
- `refactor_type` (optional): Type of refactoring
- `constraints` (optional): Constraints to consider

## Client API

### FileManagerClient

#### Connection Management

```python
client = FileManagerClient(server_command=["python", "-m", "src.server.file_manager_server"])

# Connect to server
await client.connect()

# Disconnect from server  
await client.disconnect()
```

#### Resource Operations

```python
# List available resources
resources = await client.list_resources()

# Get specific resource
contents = await client.get_resource("file://explorer/directory?path=/home")

# Helper methods for resources
data = await client.get_file_explorer_resource("tree", "/project", depth=2)
configs = await client.get_config_resource("discover", path="/project")
logs = await client.get_log_resource("tail", path="/var/log/app.log", lines=50)
```

#### Tool Operations

```python
# List available tools
tools = await client.list_tools()

# Call tool directly
result = await client.call_tool("file_create", {
    "path": "/tmp/test.txt",
    "content": "Hello World"
})

# Convenience methods
content = await client.read_file("/path/to/file.txt")
success = await client.create_file("/path/to/new.txt", "content")
listing = await client.list_directory("/path/to/dir")
search_results = await client.search_files("*.py", "/project")
analysis = await client.analyze_text("/path/to/text.txt")
```

#### Prompt Operations

```python
# List available prompts
prompts = await client.list_prompts()

# Get generated prompt
prompt_result = await client.get_prompt("analyze_code", {
    "file_path": "/project/main.py",
    "language": "python",
    "focus_areas": "security, performance"
})
```

## Error Codes

### Common Error Responses

```json
{
  "success": false,
  "error": "Error description",
  "error_code": "ERROR_CODE",
  "details": {...}
}
```

### Error Categories

#### Validation Errors
- `INVALID_PATH`: Path is invalid or unsafe
- `INVALID_ARGS`: Tool arguments are invalid
- `MISSING_REQUIRED`: Required parameter missing

#### Permission Errors  
- `ACCESS_DENIED`: Insufficient permissions
- `PATH_RESTRICTED`: Path outside allowed boundaries
- `CONFIRMATION_REQUIRED`: Destructive operation needs confirmation

#### Resource Errors
- `FILE_NOT_FOUND`: File or directory doesn't exist
- `FILE_TOO_LARGE`: File exceeds size limits
- `ENCODING_ERROR`: File encoding issues

#### Operation Errors
- `OPERATION_FAILED`: General operation failure
- `TIMEOUT`: Operation timed out
- `COMMAND_NOT_ALLOWED`: Command not in allowed list

### Error Handling Best Practices

1. **Always check success field** in tool responses
2. **Log errors** for debugging and monitoring  
3. **Provide user-friendly messages** in UI applications
4. **Implement retry logic** for transient errors
5. **Validate inputs** before sending to server

This API reference provides comprehensive documentation for integrating with the MCP File Manager. For implementation examples, see the [Examples documentation](EXAMPLES.md).