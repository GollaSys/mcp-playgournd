"""File system exploration resource for MCP server."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from mcp.types import Resource, TextResourceContents

from ...utils.helpers import get_file_info, format_size, validate_path
from ...utils.logging_config import get_logger

logger = get_logger(__name__)


class FileExplorerResource:
    """Resource for exploring the file system through MCP."""
    
    def __init__(self, base_path: Optional[Path] = None):
        """Initialize the file explorer resource.
        
        Args:
            base_path: Base path to restrict access to (None for no restriction)
        """
        self.base_path = base_path or Path.cwd()
        self.resource_type = "file://explorer"
    
    async def list_resources(self) -> List[Resource]:
        """List available file explorer resources.
        
        Returns:
            List of available resources
        """
        return [
            Resource(
                uri=f"{self.resource_type}/directory",
                name="Directory Listing",
                description="List directory contents with metadata",
                mimeType="application/json"
            ),
            Resource(
                uri=f"{self.resource_type}/file",
                name="File Information",
                description="Get detailed file information",
                mimeType="application/json"
            ),
            Resource(
                uri=f"{self.resource_type}/tree",
                name="Directory Tree",
                description="Get hierarchical directory structure",
                mimeType="application/json"
            )
        ]
    
    async def get_resource(self, uri: str) -> TextResourceContents:
        """Get the contents of a specific resource.
        
        Args:
            uri: Resource URI (e.g., "file://explorer/directory?path=/some/path")
            
        Returns:
            Resource contents
            
        Raises:
            ValueError: If URI is invalid or path is not allowed
        """
        try:
            # Parse URI
            if not uri.startswith(self.resource_type):
                raise ValueError(f"Invalid URI: {uri}")
            
            uri_parts = uri.replace(self.resource_type + "/", "").split("?")
            resource_name = uri_parts[0]
            
            # Parse query parameters
            params = {}
            if len(uri_parts) > 1:
                for param in uri_parts[1].split("&"):
                    if "=" in param:
                        key, value = param.split("=", 1)
                        params[key] = value
            
            target_path = Path(params.get("path", self.base_path))
            validated_path = validate_path(target_path, self.base_path)
            
            if resource_name == "directory":
                return await self._get_directory_listing(validated_path)
            elif resource_name == "file":
                return await self._get_file_info(validated_path)
            elif resource_name == "tree":
                max_depth = int(params.get("depth", "3"))
                return await self._get_directory_tree(validated_path, max_depth)
            else:
                raise ValueError(f"Unknown resource: {resource_name}")
                
        except Exception as e:
            logger.error(f"Error getting resource {uri}: {e}")
            raise ValueError(f"Failed to get resource: {e}")
    
    async def _get_directory_listing(self, path: Path) -> TextResourceContents:
        """Get directory listing with file information.
        
        Args:
            path: Directory path
            
        Returns:
            Directory listing as JSON
        """
        if not path.exists():
            raise ValueError(f"Path does not exist: {path}")
        
        if not path.is_dir():
            raise ValueError(f"Path is not a directory: {path}")
        
        entries = []
        try:
            for item in sorted(path.iterdir()):
                info = get_file_info(item)
                info["type"] = "directory" if item.is_dir() else "file"
                if item.is_file():
                    info["size_formatted"] = format_size(info["size"])
                entries.append(info)
        except PermissionError:
            raise ValueError(f"Permission denied accessing: {path}")
        
        result = {
            "path": str(path),
            "total_items": len(entries),
            "directories": len([e for e in entries if e["type"] == "directory"]),
            "files": len([e for e in entries if e["type"] == "file"]),
            "entries": entries
        }
        
        return TextResourceContents(
            uri=f"{self.resource_type}/directory?path={path}",
            mimeType="application/json",
            text=json.dumps(result, indent=2)
        )
    
    async def _get_file_info(self, path: Path) -> TextResourceContents:
        """Get detailed file information.
        
        Args:
            path: File path
            
        Returns:
            File information as JSON
        """
        if not path.exists():
            raise ValueError(f"Path does not exist: {path}")
        
        info = get_file_info(path)
        
        if path.is_file():
            info["size_formatted"] = format_size(info["size"])
            
            # Add content preview for text files
            if info["size"] < 1024 * 1024:  # 1MB limit for preview
                try:
                    preview = path.read_text(encoding="utf-8", errors="ignore")
                    info["preview"] = preview[:500] + ("..." if len(preview) > 500 else "")
                except Exception:
                    info["preview"] = "Binary file or encoding error"
        
        return TextResourceContents(
            uri=f"{self.resource_type}/file?path={path}",
            mimeType="application/json",
            text=json.dumps(info, indent=2)
        )
    
    async def _get_directory_tree(self, path: Path, max_depth: int = 3) -> TextResourceContents:
        """Get hierarchical directory structure.
        
        Args:
            path: Root path
            max_depth: Maximum recursion depth
            
        Returns:
            Directory tree as JSON
        """
        def build_tree(current_path: Path, current_depth: int) -> Dict[str, Any]:
            if current_depth >= max_depth:
                return {"name": current_path.name, "type": "directory", "truncated": True}
            
            node = {
                "name": current_path.name,
                "path": str(current_path),
                "type": "directory" if current_path.is_dir() else "file"
            }
            
            if current_path.is_dir():
                children = []
                try:
                    for child in sorted(current_path.iterdir()):
                        if child.is_dir():
                            children.append(build_tree(child, current_depth + 1))
                        else:
                            children.append({
                                "name": child.name,
                                "path": str(child),
                                "type": "file",
                                "size": child.stat().st_size
                            })
                    node["children"] = children
                except PermissionError:
                    node["error"] = "Permission denied"
            
            return node
        
        if not path.exists():
            raise ValueError(f"Path does not exist: {path}")
        
        tree = build_tree(path, 0)
        
        return TextResourceContents(
            uri=f"{self.resource_type}/tree?path={path}&depth={max_depth}",
            mimeType="application/json",
            text=json.dumps(tree, indent=2)
        )