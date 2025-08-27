# MCP Concepts and Architecture

This document explains the core concepts of the Model Context Protocol (MCP) and how they are implemented in this learning project.

## Table of Contents

1. [What is MCP?](#what-is-mcp)
2. [Core Architecture](#core-architecture)
3. [Key Components](#key-components)
4. [Resources](#resources)
5. [Tools](#tools)
6. [Prompts](#prompts)
7. [Communication Patterns](#communication-patterns)
8. [Implementation Examples](#implementation-examples)

## What is MCP?

The Model Context Protocol (MCP) is a standardized protocol designed to enable seamless integration between AI applications and external data sources, tools, and services. It provides a unified way for language models to:

- **Access external data** through standardized resource interfaces
- **Execute actions** via well-defined tool interfaces  
- **Generate structured prompts** for specific tasks and contexts
- **Maintain security** through controlled access patterns

### Key Benefits

- **Standardization**: Consistent interface across different tools and data sources
- **Security**: Controlled access with clear boundaries and validation
- **Extensibility**: Easy to add new capabilities without breaking existing functionality
- **Interoperability**: Works across different AI platforms and tools

## Core Architecture

MCP follows a client-server architecture with clear separation of concerns:

```
┌─────────────────┐      ┌─────────────────┐
│   MCP Client    │◄────►│   MCP Server    │
│                 │      │                 │
│ • Session Mgmt  │      │ • Resources     │
│ • Request/Resp  │      │ • Tools         │
│ • Error Handle  │      │ • Prompts       │
└─────────────────┘      └─────────────────┘
         │                         │
         │                         │
    ┌────▼─────┐              ┌────▼─────┐
    │ AI Model │              │   Data   │
    │  Client  │              │ Sources  │
    └──────────┘              └──────────┘
```

### Client Responsibilities

- Establish and maintain connection to MCP servers
- Discovery of available resources, tools, and prompts
- Handle authentication and session management
- Format requests and parse responses
- Provide error handling and retry logic

### Server Responsibilities

- Expose resources, tools, and prompts through standard interfaces
- Handle authentication and authorization
- Validate inputs and sanitize outputs
- Manage connections and concurrent requests
- Provide comprehensive logging and monitoring

## Key Components

### 1. Transport Layer

MCP supports multiple transport mechanisms:

- **stdio**: Communication over standard input/output (used in this project)
- **HTTP**: RESTful communication over HTTP
- **WebSockets**: Real-time bidirectional communication

### 2. Protocol Layer

The protocol defines standard message types:

- **Initialize**: Capability negotiation and session setup
- **Request/Response**: Synchronous operations
- **Notifications**: Asynchronous events
- **Error Handling**: Standardized error responses

### 3. Application Layer

Business logic implementation:
- Resource providers
- Tool implementations
- Prompt templates
- Custom handlers

## Resources

Resources represent **read-only** access to external data sources. They provide a standardized way to expose information without allowing modifications.

### Resource Types in This Project

#### File Explorer Resource (`file://explorer/`)
- **directory**: List directory contents with metadata
- **file**: Get detailed file information and previews
- **tree**: Hierarchical directory structure

```python
# Example: Getting directory listing
uri = "file://explorer/directory?path=/home/user/project"
resource = await client.get_resource(uri)
data = json.loads(resource.text)
```

#### Configuration Reader (`config://reader/`)
- **file**: Read and parse configuration files
- **discover**: Find configuration files in directories
- **compare**: Compare multiple configuration files

```python
# Example: Discovering config files
uri = "config://reader/discover?path=/project&recursive=true"
resource = await client.get_resource(uri)
configs = json.loads(resource.text)
```

#### Log Monitor (`logs://monitor/`)
- **file**: Analyze log files comprehensively
- **discover**: Find log files in directories
- **tail**: Get recent log entries
- **search**: Search for patterns in logs
- **summary**: Generate log health summaries

```python
# Example: Log analysis
uri = "logs://monitor/summary?path=/var/log/app.log"
resource = await client.get_resource(uri)
analysis = json.loads(resource.text)
```

### Resource Best Practices

1. **URI Design**: Use clear, hierarchical URI schemes
2. **Immutability**: Resources should be read-only
3. **Caching**: Consider caching strategies for expensive operations
4. **Error Handling**: Provide meaningful error messages
5. **Documentation**: Include clear descriptions and examples

## Tools

Tools represent **actions** that can be performed through the MCP server. They can modify state, execute commands, or perform complex operations.

### Tool Categories in This Project

#### File Operations
- `file_create`: Create new files with content
- `file_read`: Read file contents with encoding support
- `file_update`: Modify existing files with backup
- `file_delete`: Safe file deletion with confirmation
- `file_search`: Search for files by name or content

#### Directory Operations  
- `directory_create`: Create directory structures
- `directory_list`: List contents with filtering and sorting
- `directory_remove`: Remove directories safely
- `directory_copy`: Copy directories and contents
- `directory_move`: Move/rename directories

#### Text Processing
- `text_analyze`: Analyze text files for patterns and statistics
- `text_search`: Search for patterns with context
- `text_replace`: Find and replace with backup support
- `text_transform`: Apply text transformations
- `execute_command`: Execute safe system commands

### Tool Implementation Pattern

```python
class ToolArgs(BaseModel):
    """Pydantic model for tool arguments."""
    param1: str = Field(description="Parameter description")
    param2: int = Field(default=0, description="Optional parameter")

async def tool_implementation(args: ToolArgs) -> List[TextContent]:
    """Tool implementation with validation and error handling."""
    try:
        # Validate inputs
        validated_input = validate_input(args.param1)
        
        # Perform operation
        result = await perform_operation(validated_input, args.param2)
        
        # Return structured response
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "result": result,
                "operation": "tool_name"
            })
        )]
    except Exception as e:
        return [TextContent(
            type="text", 
            text=json.dumps({
                "success": False,
                "error": str(e)
            })
        )]
```

### Tool Best Practices

1. **Input Validation**: Always validate and sanitize inputs
2. **Error Handling**: Provide detailed error information
3. **Documentation**: Clear parameter descriptions and examples
4. **Safety**: Implement confirmation for destructive operations
5. **Logging**: Log all tool executions for auditing

## Prompts

Prompts provide **templates** for generating structured prompts for language models. They help standardize interactions and ensure consistent results.

### Prompt Types in This Project

#### Code Analysis (`analyze_code`)
- Analyzes code files for quality, best practices, and issues
- Configurable focus areas (security, performance, style)
- Detailed recommendations and examples

#### Documentation Generation (`generate_docs`)
- Generates various types of documentation
- Supports different audiences and formats
- Includes API docs, user guides, and developer information

#### Log Review (`review_logs`)
- Analyzes log files for health and issues
- Identifies patterns and anomalies
- Provides actionable recommendations

#### Directory Summarization (`summarize_directory`)
- Provides overview of project structure
- Identifies key files and organization patterns
- Helps understand codebase purpose

#### Error Debugging (`debug_error`)
- Helps debug errors with context
- Provides troubleshooting steps
- Suggests resolution strategies

#### Refactoring Suggestions (`refactor_suggestions`)
- Suggests code improvements
- Focuses on specific areas (structure, performance, readability)
- Provides prioritized recommendations

### Prompt Template Pattern

```python
def generate_prompt_template(args: Dict[str, Any]) -> str:
    """Generate structured prompt from template."""
    return f"""
Please {task_description} for the {target_type} at '{args["target_path"]}'.

**Context:**
- Parameter 1: {args.get("param1", "default")}
- Parameter 2: {args.get("param2", "default")}

**Please provide analysis in these areas:**

1. **Section 1**
   - Specific requirement 1
   - Specific requirement 2
   - Specific requirement 3

2. **Section 2**
   - Additional requirements
   - With specific examples
   - And clear outcomes

**Output Format:**
- Clear structure
- Actionable recommendations
- Specific examples from the input
"""
```

### Prompt Best Practices

1. **Structure**: Use clear sections and formatting
2. **Context**: Include all relevant context information
3. **Specificity**: Ask for specific, actionable outputs
4. **Examples**: Provide examples when helpful
5. **Consistency**: Maintain consistent prompt formats

## Communication Patterns

### Request-Response Pattern

Most MCP operations follow a synchronous request-response pattern:

```
Client                    Server
  │                         │
  │──── list_resources() ──►│
  │◄─── resources_list ─────│
  │                         │
  │──── get_resource(uri) ──►│
  │◄─── resource_content ───│
  │                         │
  │──── call_tool(name) ────►│
  │◄─── tool_result ────────│
```

### Error Handling Pattern

Errors are handled consistently across all operations:

```python
try:
    result = await operation()
    return successful_response(result)
except ValidationError as e:
    return error_response(f"Invalid input: {e}")
except PermissionError as e:
    return error_response(f"Access denied: {e}")
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    return error_response("Internal server error")
```

### Session Management

```
1. Connection Establishment
   Client ──► Server: Initialize request
   Client ◄── Server: Capabilities response

2. Operation Phase
   Client ──► Server: Various requests
   Client ◄── Server: Responses

3. Session Termination
   Client ──► Server: Close connection
```

## Implementation Examples

### Example 1: Creating a Custom Resource

```python
class CustomResource:
    def __init__(self):
        self.resource_type = "custom://data"
    
    async def list_resources(self) -> List[Resource]:
        return [
            Resource(
                uri=f"{self.resource_type}/item",
                name="Custom Data Item",
                description="Access to custom data",
                mimeType="application/json"
            )
        ]
    
    async def get_resource(self, uri: str) -> TextResourceContents:
        # Parse URI and fetch data
        data = await self.fetch_custom_data(uri)
        
        return TextResourceContents(
            uri=uri,
            mimeType="application/json",
            text=json.dumps(data, indent=2)
        )
```

### Example 2: Implementing a Custom Tool

```python
class CustomToolArgs(BaseModel):
    input_data: str = Field(description="Data to process")
    options: Dict[str, Any] = Field(default={}, description="Processing options")

async def custom_tool(args: CustomToolArgs) -> List[TextContent]:
    try:
        # Process the input
        result = await process_data(args.input_data, args.options)
        
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "processed_data": result,
                "operation": "custom_process"
            })
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": False,
                "error": str(e)
            })
        )]
```

### Example 3: Using the Client API

```python
async def example_client_usage():
    client = FileManagerClient()
    
    try:
        await client.connect()
        
        # List available resources
        resources = await client.list_resources()
        print(f"Available resources: {len(resources)}")
        
        # Use convenience method
        content = await client.read_file("/path/to/file.txt")
        print(f"File content: {content[:100]}...")
        
        # Call tool directly
        result = await client.call_tool("text_analyze", {
            "path": "/path/to/file.txt",
            "include_stats": True
        })
        
        # Get structured prompt
        prompt = await client.get_prompt("analyze_code", {
            "file_path": "/path/to/code.py",
            "language": "python"
        })
        
    finally:
        await client.disconnect()
```

## Security Considerations

### Input Validation
- Always validate and sanitize user inputs
- Use type checking with Pydantic models
- Implement path validation to prevent directory traversal

### Access Control
- Restrict operations to base paths when configured
- Implement permission checks for sensitive operations
- Require explicit confirmation for destructive actions

### Error Information
- Don't expose sensitive system information in errors
- Log security events for monitoring
- Implement rate limiting for resource-intensive operations

### Safe Operations
- Create backups before destructive operations
- Validate file sizes before processing
- Implement timeouts for long-running operations

This comprehensive overview should help you understand how MCP works and how to extend this project for your specific needs. The modular design makes it easy to add new resources, tools, and prompts while maintaining consistency and security.