"""Directory operations tools for MCP server."""

import json
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

from mcp.types import Tool, TextContent
from pydantic import BaseModel, Field

from ...utils.helpers import get_file_info, validate_path, format_size
from ...utils.logging_config import get_logger

logger = get_logger(__name__)


class DirectoryCreateArgs(BaseModel):
    """Arguments for directory creation tool."""
    path: str = Field(description="Path where the directory should be created")
    parents: bool = Field(default=True, description="Create parent directories if they don't exist")
    exist_ok: bool = Field(default=False, description="Don't raise error if directory already exists")


class DirectoryListArgs(BaseModel):
    """Arguments for directory listing tool."""
    path: str = Field(description="Path to the directory to list")
    recursive: bool = Field(default=False, description="Whether to list recursively")
    include_hidden: bool = Field(default=False, description="Whether to include hidden files")
    sort_by: str = Field(default="name", description="Sort by: name, size, modified, type")
    max_depth: int = Field(default=3, description="Maximum depth for recursive listing")


class DirectoryRemoveArgs(BaseModel):
    """Arguments for directory removal tool."""
    path: str = Field(description="Path to the directory to remove")
    recursive: bool = Field(default=False, description="Remove directory and all contents")
    confirm: bool = Field(default=False, description="Confirmation that removal is intended")


class DirectoryCopyArgs(BaseModel):
    """Arguments for directory copying tool."""
    source_path: str = Field(description="Source directory path")
    dest_path: str = Field(description="Destination directory path")
    overwrite: bool = Field(default=False, description="Overwrite destination if it exists")


class DirectoryMoveArgs(BaseModel):
    """Arguments for directory moving tool."""
    source_path: str = Field(description="Source directory path")
    dest_path: str = Field(description="Destination directory path")
    overwrite: bool = Field(default=False, description="Overwrite destination if it exists")


class DirectoryOperationsTools:
    """Collection of directory operation tools for MCP server."""
    
    def __init__(self, base_path: Optional[Path] = None):
        """Initialize directory operations tools.
        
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
                name="directory_create",
                description="Create a new directory",
                inputSchema=DirectoryCreateArgs.model_json_schema()
            ),
            Tool(
                name="directory_list",
                description="List directory contents with detailed information",
                inputSchema=DirectoryListArgs.model_json_schema()
            ),
            Tool(
                name="directory_remove",
                description="Remove a directory (requires confirmation)",
                inputSchema=DirectoryRemoveArgs.model_json_schema()
            ),
            Tool(
                name="directory_copy",
                description="Copy a directory and its contents",
                inputSchema=DirectoryCopyArgs.model_json_schema()
            ),
            Tool(
                name="directory_move",
                description="Move/rename a directory",
                inputSchema=DirectoryMoveArgs.model_json_schema()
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
            if tool_name == "directory_create":
                return await self._directory_create(DirectoryCreateArgs(**arguments))
            elif tool_name == "directory_list":
                return await self._directory_list(DirectoryListArgs(**arguments))
            elif tool_name == "directory_remove":
                return await self._directory_remove(DirectoryRemoveArgs(**arguments))
            elif tool_name == "directory_copy":
                return await self._directory_copy(DirectoryCopyArgs(**arguments))
            elif tool_name == "directory_move":
                return await self._directory_move(DirectoryMoveArgs(**arguments))
            else:
                raise ValueError(f"Unknown tool: {tool_name}")
        except Exception as e:
            logger.error(f"Error calling tool {tool_name}: {e}")
            return [TextContent(
                type="text",
                text=f"Error: {str(e)}"
            )]
    
    async def _directory_create(self, args: DirectoryCreateArgs) -> List[TextContent]:
        """Create a new directory.
        
        Args:
            args: Directory creation arguments
            
        Returns:
            Tool execution result
        """
        try:
            dir_path = validate_path(Path(args.path), self.base_path)
            
            # Check if directory already exists
            if dir_path.exists() and not args.exist_ok:
                raise ValueError(f"Directory already exists: {dir_path}")
            
            # Create the directory
            dir_path.mkdir(parents=args.parents, exist_ok=args.exist_ok)
            
            # Get directory info for confirmation
            dir_info = get_file_info(dir_path)
            
            result = {
                "success": True,
                "message": f"Directory created successfully: {dir_path}",
                "directory_info": dir_info,
                "parents_created": args.parents,
                "operation": "create"
            }
            
            logger.info(f"Created directory: {dir_path}")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to create directory: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    async def _directory_list(self, args: DirectoryListArgs) -> List[TextContent]:
        """List directory contents.
        
        Args:
            args: Directory listing arguments
            
        Returns:
            Tool execution result
        """
        try:
            dir_path = validate_path(Path(args.path), self.base_path)
            
            if not dir_path.exists():
                raise ValueError(f"Directory not found: {dir_path}")
            
            if not dir_path.is_dir():
                raise ValueError(f"Path is not a directory: {dir_path}")
            
            entries = []
            
            if args.recursive:
                entries = await self._list_recursive(dir_path, args)
            else:
                entries = await self._list_single_level(dir_path, args)
            
            # Sort entries
            sort_key = self._get_sort_key(args.sort_by)
            entries.sort(key=sort_key)
            
            # Calculate summary statistics
            total_size = sum(entry.get("size", 0) for entry in entries)
            file_count = sum(1 for entry in entries if entry["type"] == "file")
            dir_count = sum(1 for entry in entries if entry["type"] == "directory")
            
            result = {
                "success": True,
                "directory_path": str(dir_path),
                "recursive": args.recursive,
                "include_hidden": args.include_hidden,
                "sort_by": args.sort_by,
                "summary": {
                    "total_entries": len(entries),
                    "files": file_count,
                    "directories": dir_count,
                    "total_size": total_size,
                    "total_size_formatted": format_size(total_size)
                },
                "entries": entries,
                "operation": "list"
            }
            
            logger.info(f"Listed directory: {dir_path} ({len(entries)} entries)")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to list directory: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    async def _directory_remove(self, args: DirectoryRemoveArgs) -> List[TextContent]:
        """Remove a directory.
        
        Args:
            args: Directory removal arguments
            
        Returns:
            Tool execution result
        """
        try:
            if not args.confirm:
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": False,
                        "error": "Directory removal requires explicit confirmation (set confirm=true)"
                    }, indent=2)
                )]
            
            dir_path = validate_path(Path(args.path), self.base_path)
            
            if not dir_path.exists():
                raise ValueError(f"Directory not found: {dir_path}")
            
            if not dir_path.is_dir():
                raise ValueError(f"Path is not a directory: {dir_path}")
            
            # Get directory info before removal
            dir_info = get_file_info(dir_path)
            
            # Count contents before removal
            contents_count = 0
            if args.recursive:
                for _ in dir_path.rglob("*"):
                    contents_count += 1
            else:
                contents_count = len(list(dir_path.iterdir()))
            
            # Remove the directory
            if args.recursive:
                shutil.rmtree(dir_path)
            else:
                dir_path.rmdir()  # Only works if directory is empty
            
            result = {
                "success": True,
                "message": f"Directory removed successfully: {dir_path}",
                "removed_directory_info": dir_info,
                "recursive": args.recursive,
                "contents_removed": contents_count if args.recursive else 0,
                "operation": "remove"
            }
            
            logger.info(f"Removed directory: {dir_path} (recursive: {args.recursive})")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to remove directory: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    async def _directory_copy(self, args: DirectoryCopyArgs) -> List[TextContent]:
        """Copy a directory.
        
        Args:
            args: Directory copying arguments
            
        Returns:
            Tool execution result
        """
        try:
            source_path = validate_path(Path(args.source_path), self.base_path)
            dest_path = validate_path(Path(args.dest_path), self.base_path)
            
            if not source_path.exists():
                raise ValueError(f"Source directory not found: {source_path}")
            
            if not source_path.is_dir():
                raise ValueError(f"Source path is not a directory: {source_path}")
            
            if dest_path.exists() and not args.overwrite:
                raise ValueError(f"Destination already exists: {dest_path}")
            
            # Remove destination if it exists and overwrite is enabled
            if dest_path.exists() and args.overwrite:
                if dest_path.is_dir():
                    shutil.rmtree(dest_path)
                else:
                    dest_path.unlink()
            
            # Copy the directory
            shutil.copytree(source_path, dest_path)
            
            # Get info for both directories
            source_info = get_file_info(source_path)
            dest_info = get_file_info(dest_path)
            
            result = {
                "success": True,
                "message": f"Directory copied successfully: {source_path} -> {dest_path}",
                "source_info": source_info,
                "destination_info": dest_info,
                "overwrite_used": args.overwrite,
                "operation": "copy"
            }
            
            logger.info(f"Copied directory: {source_path} -> {dest_path}")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to copy directory: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    async def _directory_move(self, args: DirectoryMoveArgs) -> List[TextContent]:
        """Move/rename a directory.
        
        Args:
            args: Directory moving arguments
            
        Returns:
            Tool execution result
        """
        try:
            source_path = validate_path(Path(args.source_path), self.base_path)
            dest_path = validate_path(Path(args.dest_path), self.base_path)
            
            if not source_path.exists():
                raise ValueError(f"Source directory not found: {source_path}")
            
            if not source_path.is_dir():
                raise ValueError(f"Source path is not a directory: {source_path}")
            
            if dest_path.exists() and not args.overwrite:
                raise ValueError(f"Destination already exists: {dest_path}")
            
            # Get source info before moving
            source_info = get_file_info(source_path)
            
            # Remove destination if it exists and overwrite is enabled
            if dest_path.exists() and args.overwrite:
                if dest_path.is_dir():
                    shutil.rmtree(dest_path)
                else:
                    dest_path.unlink()
            
            # Move the directory
            shutil.move(str(source_path), str(dest_path))
            
            # Get destination info after moving
            dest_info = get_file_info(dest_path)
            
            result = {
                "success": True,
                "message": f"Directory moved successfully: {source_path} -> {dest_path}",
                "original_info": source_info,
                "new_info": dest_info,
                "overwrite_used": args.overwrite,
                "operation": "move"
            }
            
            logger.info(f"Moved directory: {source_path} -> {dest_path}")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to move directory: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    async def _list_single_level(self, dir_path: Path, args: DirectoryListArgs) -> List[Dict[str, Any]]:
        """List directory contents at a single level.
        
        Args:
            dir_path: Directory path
            args: Listing arguments
            
        Returns:
            List of directory entries
        """
        entries = []
        
        try:
            for item in dir_path.iterdir():
                # Skip hidden files if not requested
                if not args.include_hidden and item.name.startswith('.'):
                    continue
                
                entry_info = get_file_info(item)
                entry_info["type"] = "directory" if item.is_dir() else "file"
                entry_info["relative_path"] = str(item.relative_to(dir_path))
                
                if item.is_file():
                    entry_info["size_formatted"] = format_size(entry_info["size"])
                
                entries.append(entry_info)
                
        except PermissionError as e:
            logger.warning(f"Permission denied accessing {dir_path}: {e}")
        
        return entries
    
    async def _list_recursive(self, dir_path: Path, args: DirectoryListArgs) -> List[Dict[str, Any]]:
        """List directory contents recursively.
        
        Args:
            dir_path: Directory path
            args: Listing arguments
            
        Returns:
            List of directory entries
        """
        entries = []
        
        def walk_directory(current_path: Path, current_depth: int = 0):
            if current_depth >= args.max_depth:
                return
            
            try:
                for item in current_path.iterdir():
                    # Skip hidden files if not requested
                    if not args.include_hidden and item.name.startswith('.'):
                        continue
                    
                    entry_info = get_file_info(item)
                    entry_info["type"] = "directory" if item.is_dir() else "file"
                    entry_info["relative_path"] = str(item.relative_to(dir_path))
                    entry_info["depth"] = current_depth + 1
                    
                    if item.is_file():
                        entry_info["size_formatted"] = format_size(entry_info["size"])
                    
                    entries.append(entry_info)
                    
                    # Recurse into directories
                    if item.is_dir() and current_depth + 1 < args.max_depth:
                        walk_directory(item, current_depth + 1)
                        
            except PermissionError as e:
                logger.warning(f"Permission denied accessing {current_path}: {e}")
        
        walk_directory(dir_path)
        return entries
    
    def _get_sort_key(self, sort_by: str):
        """Get sort key function for entries.
        
        Args:
            sort_by: Sort criteria
            
        Returns:
            Sort key function
        """
        if sort_by == "size":
            return lambda x: x.get("size", 0)
        elif sort_by == "modified":
            return lambda x: x.get("modified", "")
        elif sort_by == "type":
            return lambda x: (x.get("type", ""), x.get("name", ""))
        else:  # default to name
            return lambda x: x.get("name", "")