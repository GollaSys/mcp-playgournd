# Python MCP Learning Project

A comprehensive Python MCP (Model Context Protocol) learning project that demonstrates all core MCP concepts through a practical file management and task automation system.

## Overview

This project serves as both a functional tool and educational reference for understanding MCP architecture. It implements a complete MCP server/client system with file management capabilities, showcasing:

- MCP server/client architecture and communication patterns
- Resource management and discovery
- Tool/function implementation and execution
- Prompt template systems
- Error handling and logging in MCP context
- Real-world MCP deployment patterns

## Features

### MCP Server Capabilities
- **Resources**: File system exploration, configuration reading, log monitoring, system information
- **Tools**: File operations, directory management, search functionality, text processing
- **Prompts**: Code analysis, documentation generation, log review templates

### MCP Client Features
- Interactive CLI interface with rich terminal output
- Auto-discovery of server capabilities
- Batch operation support
- Configuration file support
- Comprehensive error handling

## Quick Start

### Installation

```bash
# Clone the repository
cd mcp_learning_project

# Install dependencies
pip install -r requirements.txt

# Or install in development mode
pip install -e ".[dev]"
```

### Running the Server

```bash
# Start the MCP server
python -m src.server.file_manager_server
```

### Running the Client

```bash
# Start the interactive client
python -m src.client.file_manager_client

# Or use the CLI interface directly
python -m src.client.cli_interface --help
```

## Project Structure

```
mcp_learning_project/
├── README.md                   # This file
├── requirements.txt            # Python dependencies
├── pyproject.toml             # Project configuration
├── src/                       # Source code
│   ├── server/               # MCP server implementation
│   │   ├── file_manager_server.py    # Main server
│   │   ├── resources/        # Resource implementations
│   │   ├── tools/           # Tool implementations
│   │   └── prompts/         # Prompt templates
│   ├── client/              # MCP client implementation
│   │   ├── file_manager_client.py    # Main client
│   │   └── cli_interface.py         # CLI interface
│   └── utils/               # Shared utilities
├── tests/                   # Test suite
├── examples/               # Usage examples
└── docs/                  # Documentation
```

## Learning Resources

- **[MCP Concepts](docs/MCP_CONCEPTS.md)**: Understanding MCP architecture and protocols
- **[API Reference](docs/API_REFERENCE.md)**: Complete documentation of resources, tools, and prompts
- **[Examples](docs/EXAMPLES.md)**: Usage examples and common patterns

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_server.py
```

### Code Quality

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

## Educational Goals

This project demonstrates:

1. **MCP Protocol Implementation**: Complete server/client with all MCP methods
2. **Resource Management**: How to expose data through MCP resources
3. **Tool Execution**: Implementing callable functions with proper validation
4. **Prompt Templates**: Structured prompts for LLM integration
5. **Error Handling**: Proper MCP error responses and recovery
6. **Async Patterns**: Non-blocking operations and concurrent processing

## Contributing

This is a learning project designed to demonstrate MCP concepts. Feel free to:

- Experiment with the code
- Add new resources, tools, or prompts
- Improve documentation and examples
- Extend functionality for your use cases

## License

MIT License - see LICENSE file for details.

## MCP Resources

- [MCP Specification](https://github.com/modelcontextprotocol/specification)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Community](https://github.com/modelcontextprotocol)