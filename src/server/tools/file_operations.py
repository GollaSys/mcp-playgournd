"""File operations tools for MCP server."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from mcp.types import Tool, TextContent
from pydantic import BaseModel, Field

from ...utils.helpers import safe_read_file, safe_write_file, get_file_info, validate_path
from ...utils.logging_config import get_logger

logger = get_logger(__name__)


class FileCreateArgs(BaseModel):
    """Arguments for file creation tool."""
    path: str = Field(description="Path where the file should be created")
    content: str = Field(description="Content to write to the file")
    encoding: str = Field(default="utf-8", description="File encoding")
    overwrite: bool = Field(default=False, description="Whether to overwrite existing file")


class FileReadArgs(BaseModel):
    """Arguments for file reading tool."""
    path: str = Field(description="Path to the file to read")
    encoding: str = Field(default="utf-8", description="File encoding")
    max_size: int = Field(default=10*1024*1024, description="Maximum file size in bytes")


class FileUpdateArgs(BaseModel):
    """Arguments for file update tool."""
    path: str = Field(description="Path to the file to update")
    content: str = Field(description="New content for the file")
    encoding: str = Field(default="utf-8", description="File encoding")
    backup: bool = Field(default=True, description="Create backup before updating")


class FileDeleteArgs(BaseModel):
    """Arguments for file deletion tool."""
    path: str = Field(description="Path to the file to delete")
    confirm: bool = Field(default=False, description="Confirmation that deletion is intended")


class FileSearchArgs(BaseModel):
    """Arguments for file search tool."""
    pattern: str = Field(description="Search pattern (filename or glob pattern)")
    search_path: str = Field(default=".", description="Directory to search in")
    recursive: bool = Field(default=True, description="Whether to search recursively")
    include_content: bool = Field(default=False, description="Whether to search file contents")
    max_results: int = Field(default=100, description="Maximum number of results")


class FileOperationsTools:
    """Collection of file operation tools for MCP server."""
    
    def __init__(self, base_path: Optional[Path] = None):
        """Initialize file operations tools.
        
        Args:
            base_path: Base path to restrict operations to (None for no restriction)
        """
        self.base_path = base_path
        self.tools = self._create_tools()
    
    def _create_tools(self) -> List[Tool]:
        """Create the list of available tools.
        
        Returns:
            List of Tool objects
        """
        return [
            Tool(
                name="file_create",
                description="Create a new file with specified content",
                inputSchema=FileCreateArgs.model_json_schema()
            ),
            Tool(
                name="file_read",
                description="Read the contents of a file",
                inputSchema=FileReadArgs.model_json_schema()
            ),
            Tool(
                name="file_update",
                description="Update an existing file with new content",
                inputSchema=FileUpdateArgs.model_json_schema()
            ),
            Tool(
                name="file_delete",
                description="Delete a file (requires confirmation)",
                inputSchema=FileDeleteArgs.model_json_schema()
            ),
            Tool(
                name="file_search",
                description="Search for files by name or content",
                inputSchema=FileSearchArgs.model_json_schema()
            )
        ]
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> List[TextContent]:
        """Call a specific tool with given arguments.
        
        Args:
            tool_name: Name of the tool to call
            arguments: Tool arguments
            
        Returns:
            List of TextContent responses
            
        Raises:
            ValueError: If tool is unknown or arguments are invalid
        """
        try:
            if tool_name == "file_create":
                return await self._file_create(FileCreateArgs(**arguments))
            elif tool_name == "file_read":
                return await self._file_read(FileReadArgs(**arguments))
            elif tool_name == "file_update":
                return await self._file_update(FileUpdateArgs(**arguments))
            elif tool_name == "file_delete":
                return await self._file_delete(FileDeleteArgs(**arguments))
            elif tool_name == "file_search":
                return await self._file_search(FileSearchArgs(**arguments))
            else:
                raise ValueError(f"Unknown tool: {tool_name}")
        except Exception as e:
            logger.error(f"Error calling tool {tool_name}: {e}")
            return [TextContent(
                type="text",
                text=f"Error: {str(e)}"
            )]
    
    async def _file_create(self, args: FileCreateArgs) -> List[TextContent]:
        """Create a new file.
        
        Args:
            args: File creation arguments
            
        Returns:
            Tool execution result
        """
        try:
            file_path = validate_path(Path(args.path), self.base_path)
            
            # Check if file already exists
            if file_path.exists() and not args.overwrite:
                raise ValueError(f"File already exists: {file_path}")
            
            # Create the file
            await safe_write_file(file_path, args.content, args.encoding)
            
            # Get file info for confirmation
            file_info = get_file_info(file_path)
            
            result = {
                "success": True,
                "message": f"File created successfully: {file_path}",
                "file_info": file_info,
                "operation": "create"
            }
            
            logger.info(f"Created file: {file_path}")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to create file: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    async def _file_read(self, args: FileReadArgs) -> List[TextContent]:
        """Read a file's contents.
        
        Args:
            args: File reading arguments
            
        Returns:
            Tool execution result
        """
        try:
            file_path = validate_path(Path(args.path), self.base_path)
            
            if not file_path.exists():
                raise ValueError(f"File not found: {file_path}")
            
            if not file_path.is_file():
                raise ValueError(f"Path is not a file: {file_path}")
            
            # Read the file
            content = await safe_read_file(file_path, args.encoding, args.max_size)
            
            # Get file info
            file_info = get_file_info(file_path)
            
            result = {
                "success": True,
                "file_info": file_info,
                "content": content,
                "encoding": args.encoding,
                "operation": "read"
            }
            
            logger.info(f"Read file: {file_path} ({len(content)} characters)")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to read file: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    async def _file_update(self, args: FileUpdateArgs) -> List[TextContent]:
        """Update an existing file.
        
        Args:
            args: File update arguments
            
        Returns:
            Tool execution result
        """
        try:
            file_path = validate_path(Path(args.path), self.base_path)
            
            if not file_path.exists():
                raise ValueError(f"File not found: {file_path}")
            
            if not file_path.is_file():
                raise ValueError(f"Path is not a file: {file_path}")
            
            # Create backup if requested
            backup_path = None
            if args.backup:
                backup_path = file_path.with_suffix(f"{file_path.suffix}.bak")
                backup_content = await safe_read_file(file_path, args.encoding)
                await safe_write_file(backup_path, backup_content, args.encoding)
            
            # Update the file
            await safe_write_file(file_path, args.content, args.encoding)
            
            # Get updated file info
            file_info = get_file_info(file_path)
            
            result = {
                "success": True,
                "message": f"File updated successfully: {file_path}",
                "file_info": file_info,
                "backup_created": backup_path is not None,
                "backup_path": str(backup_path) if backup_path else None,
                "operation": "update"
            }
            
            logger.info(f"Updated file: {file_path}")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to update file: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    async def _file_delete(self, args: FileDeleteArgs) -> List[TextContent]:
        """Delete a file.
        
        Args:
            args: File deletion arguments
            
        Returns:
            Tool execution result
        """
        try:
            if not args.confirm:
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": False,
                        "error": "Deletion requires explicit confirmation (set confirm=true)"
                    }, indent=2)
                )]
            
            file_path = validate_path(Path(args.path), self.base_path)
            
            if not file_path.exists():
                raise ValueError(f"File not found: {file_path}")
            
            if not file_path.is_file():
                raise ValueError(f"Path is not a file: {file_path}")
            
            # Get file info before deletion
            file_info = get_file_info(file_path)
            
            # Delete the file
            file_path.unlink()
            
            result = {
                "success": True,
                "message": f"File deleted successfully: {file_path}",
                "deleted_file_info": file_info,
                "operation": "delete"
            }
            
            logger.info(f"Deleted file: {file_path}")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to delete file: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    async def _file_search(self, args: FileSearchArgs) -> List[TextContent]:
        """Search for files by name or content.
        
        Args:
            args: File search arguments
            
        Returns:
            Tool execution result
        """
        try:
            search_path = validate_path(Path(args.search_path), self.base_path)
            
            if not search_path.exists():
                raise ValueError(f"Search path not found: {search_path}")
            
            if not search_path.is_dir():
                raise ValueError(f"Search path is not a directory: {search_path}")
            
            results = []
            pattern = args.pattern
            
            # Search for files by name
            search_pattern = "**/*" if args.recursive else "*"
            for file_path in search_path.glob(search_pattern):
                if not file_path.is_file():
                    continue
                
                # Check if filename matches pattern
                name_match = pattern.lower() in file_path.name.lower()
                content_match = False
                
                # Search content if requested
                if args.include_content and name_match == False:
                    try:
                        if file_path.stat().st_size < 1024 * 1024:  # 1MB limit
                            file_content = await safe_read_file(file_path)
                            content_match = pattern.lower() in file_content.lower()
                    except Exception:
                        pass  # Skip files that can't be read
                
                if name_match or content_match:
                    file_info = get_file_info(file_path)
                    file_info["match_type"] = []
                    if name_match:
                        file_info["match_type"].append("filename")
                    if content_match:
                        file_info["match_type"].append("content")
                    
                    results.append(file_info)
                    
                    if len(results) >= args.max_results:
                        break
            
            result = {
                "success": True,
                "search_pattern": pattern,
                "search_path": str(search_path),
                "recursive": args.recursive,
                "include_content": args.include_content,
                "total_matches": len(results),
                "matches": results,
                "operation": "search"
            }
            
            if len(results) >= args.max_results:
                result["note"] = f"Results limited to {args.max_results} matches"
            
            logger.info(f"File search for '{pattern}' found {len(results)} matches")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to search files: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]