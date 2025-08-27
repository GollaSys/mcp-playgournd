"""Configuration file reading resource for MCP server."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from mcp.types import Resource, TextResourceContents

from ...utils.helpers import parse_config_file, safe_read_file, validate_path
from ...utils.logging_config import get_logger

logger = get_logger(__name__)


class ConfigReaderResource:
    """Resource for reading and monitoring configuration files."""
    
    def __init__(self, config_paths: Optional[List[Path]] = None):
        """Initialize the config reader resource.
        
        Args:
            config_paths: List of configuration file paths to monitor
        """
        self.config_paths = config_paths or []
        self.resource_type = "config://reader"
        
        # Common config file patterns
        self.config_patterns = [
            "*.json", "*.yaml", "*.yml", "*.toml", "*.ini", 
            "*.conf", "*.config", ".env*", "requirements.txt",
            "package.json", "pyproject.toml", "setup.py"
        ]
    
    async def list_resources(self) -> List[Resource]:
        """List available configuration resources.
        
        Returns:
            List of available configuration resources
        """
        resources = [
            Resource(
                uri=f"{self.resource_type}/file",
                name="Configuration File",
                description="Read and parse a specific configuration file",
                mimeType="application/json"
            ),
            Resource(
                uri=f"{self.resource_type}/discover",
                name="Discover Config Files",
                description="Find configuration files in directory",
                mimeType="application/json"
            ),
            Resource(
                uri=f"{self.resource_type}/compare",
                name="Compare Configurations",
                description="Compare multiple configuration files",
                mimeType="application/json"
            )
        ]
        
        # Add monitored config files as individual resources
        for config_path in self.config_paths:
            if config_path.exists():
                resources.append(Resource(
                    uri=f"{self.resource_type}/monitored/{config_path.name}",
                    name=f"Config: {config_path.name}",
                    description=f"Monitored configuration file: {config_path}",
                    mimeType="application/json"
                ))
        
        return resources
    
    async def get_resource(self, uri: str) -> TextResourceContents:
        """Get configuration resource contents.
        
        Args:
            uri: Resource URI
            
        Returns:
            Configuration resource contents
        """
        try:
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
            
            if resource_name == "file":
                file_path = Path(params.get("path", ""))
                return await self._read_config_file(file_path)
            elif resource_name == "discover":
                search_path = Path(params.get("path", Path.cwd()))
                recursive = params.get("recursive", "true").lower() == "true"
                return await self._discover_config_files(search_path, recursive)
            elif resource_name == "compare":
                paths = params.get("paths", "").split(",")
                return await self._compare_config_files([Path(p.strip()) for p in paths if p.strip()])
            elif resource_name.startswith("monitored/"):
                config_name = resource_name.replace("monitored/", "")
                return await self._get_monitored_config(config_name)
            else:
                raise ValueError(f"Unknown resource: {resource_name}")
                
        except Exception as e:
            logger.error(f"Error getting config resource {uri}: {e}")
            raise ValueError(f"Failed to get config resource: {e}")
    
    async def _read_config_file(self, file_path: Path) -> TextResourceContents:
        """Read and parse a configuration file.
        
        Args:
            file_path: Path to configuration file
            
        Returns:
            Parsed configuration contents
        """
        validated_path = validate_path(file_path)
        
        if not validated_path.exists():
            raise ValueError(f"Configuration file not found: {file_path}")
        
        try:
            raw_content = await safe_read_file(validated_path)
            parsed_config = parse_config_file(validated_path)
            
            result = {
                "file_path": str(validated_path),
                "file_size": validated_path.stat().st_size,
                "last_modified": validated_path.stat().st_mtime,
                "format": self._detect_config_format(validated_path),
                "raw_content": raw_content,
                "parsed_content": parsed_config,
                "keys": list(parsed_config.keys()) if isinstance(parsed_config, dict) else [],
                "validation": self._validate_config(parsed_config, validated_path)
            }
            
            return TextResourceContents(
                uri=f"{self.resource_type}/file?path={file_path}",
                mimeType="application/json",
                text=json.dumps(result, indent=2, default=str)
            )
            
        except Exception as e:
            logger.error(f"Error reading config file {file_path}: {e}")
            raise ValueError(f"Failed to read config file: {e}")
    
    async def _discover_config_files(self, search_path: Path, recursive: bool = True) -> TextResourceContents:
        """Discover configuration files in a directory.
        
        Args:
            search_path: Path to search in
            recursive: Whether to search recursively
            
        Returns:
            List of discovered configuration files
        """
        validated_path = validate_path(search_path)
        
        if not validated_path.exists():
            raise ValueError(f"Search path not found: {search_path}")
        
        if not validated_path.is_dir():
            raise ValueError(f"Search path is not a directory: {search_path}")
        
        config_files = []
        search_pattern = "**/*" if recursive else "*"
        
        for pattern in self.config_patterns:
            for file_path in validated_path.glob(f"{search_pattern}" if recursive else pattern):
                if file_path.is_file():
                    config_info = {
                        "path": str(file_path),
                        "name": file_path.name,
                        "size": file_path.stat().st_size,
                        "modified": file_path.stat().st_mtime,
                        "format": self._detect_config_format(file_path),
                        "relative_path": str(file_path.relative_to(validated_path))
                    }
                    
                    # Try to get a preview of the config
                    try:
                        parsed = parse_config_file(file_path)
                        config_info["preview"] = {
                            "keys": list(parsed.keys()) if isinstance(parsed, dict) else [],
                            "type": type(parsed).__name__
                        }
                    except Exception:
                        config_info["preview"] = {"error": "Could not parse"}
                    
                    config_files.append(config_info)
        
        result = {
            "search_path": str(validated_path),
            "recursive": recursive,
            "total_found": len(config_files),
            "config_files": sorted(config_files, key=lambda x: x["name"])
        }
        
        return TextResourceContents(
            uri=f"{self.resource_type}/discover?path={search_path}&recursive={recursive}",
            mimeType="application/json",
            text=json.dumps(result, indent=2, default=str)
        )
    
    async def _compare_config_files(self, file_paths: List[Path]) -> TextResourceContents:
        """Compare multiple configuration files.
        
        Args:
            file_paths: List of configuration file paths
            
        Returns:
            Configuration comparison results
        """
        if len(file_paths) < 2:
            raise ValueError("At least 2 files required for comparison")
        
        configs = {}
        all_keys = set()
        
        for file_path in file_paths:
            try:
                validated_path = validate_path(file_path)
                if validated_path.exists():
                    parsed = parse_config_file(validated_path)
                    configs[str(file_path)] = parsed
                    if isinstance(parsed, dict):
                        all_keys.update(parsed.keys())
            except Exception as e:
                configs[str(file_path)] = {"error": str(e)}
        
        # Compare configurations
        comparison = {
            "files": list(configs.keys()),
            "common_keys": [],
            "unique_keys": {},
            "different_values": {},
            "summary": {}
        }
        
        for key in all_keys:
            files_with_key = []
            values = {}
            
            for file_path, config in configs.items():
                if isinstance(config, dict) and key in config:
                    files_with_key.append(file_path)
                    values[file_path] = config[key]
            
            if len(files_with_key) == len(configs):
                comparison["common_keys"].append(key)
                # Check if values are different
                unique_values = set(str(v) for v in values.values())
                if len(unique_values) > 1:
                    comparison["different_values"][key] = values
            else:
                comparison["unique_keys"][key] = files_with_key
        
        comparison["summary"] = {
            "total_files": len(configs),
            "common_keys_count": len(comparison["common_keys"]),
            "unique_keys_count": len(comparison["unique_keys"]),
            "conflicting_values": len(comparison["different_values"])
        }
        
        return TextResourceContents(
            uri=f"{self.resource_type}/compare",
            mimeType="application/json",
            text=json.dumps(comparison, indent=2, default=str)
        )
    
    async def _get_monitored_config(self, config_name: str) -> TextResourceContents:
        """Get a monitored configuration file.
        
        Args:
            config_name: Name of the monitored config file
            
        Returns:
            Monitored configuration contents
        """
        matching_configs = [p for p in self.config_paths if p.name == config_name]
        
        if not matching_configs:
            raise ValueError(f"Monitored config not found: {config_name}")
        
        return await self._read_config_file(matching_configs[0])
    
    def _detect_config_format(self, file_path: Path) -> str:
        """Detect configuration file format.
        
        Args:
            file_path: Path to configuration file
            
        Returns:
            Detected format string
        """
        suffix = file_path.suffix.lower()
        name = file_path.name.lower()
        
        if suffix in ['.json']:
            return 'json'
        elif suffix in ['.yaml', '.yml']:
            return 'yaml'
        elif suffix in ['.toml']:
            return 'toml'
        elif suffix in ['.ini', '.conf', '.config']:
            return 'ini'
        elif name.startswith('.env'):
            return 'env'
        elif name in ['requirements.txt', 'package.json', 'pyproject.toml']:
            return suffix[1:] if suffix else 'text'
        else:
            return 'unknown'
    
    def _validate_config(self, config: Dict[str, Any], file_path: Path) -> Dict[str, Any]:
        """Validate configuration content.
        
        Args:
            config: Parsed configuration
            file_path: Configuration file path
            
        Returns:
            Validation results
        """
        validation = {
            "is_valid": True,
            "warnings": [],
            "errors": []
        }
        
        if not isinstance(config, dict):
            validation["warnings"].append("Configuration is not a dictionary")
            return validation
        
        # Common validation checks
        if not config:
            validation["warnings"].append("Configuration is empty")
        
        # Check for sensitive information
        sensitive_keys = ['password', 'secret', 'key', 'token', 'api_key']
        for key in config.keys():
            if any(sensitive in key.lower() for sensitive in sensitive_keys):
                validation["warnings"].append(f"Potentially sensitive key found: {key}")
        
        # File-specific validations
        if file_path.name == 'package.json':
            required_fields = ['name', 'version']
            for field in required_fields:
                if field not in config:
                    validation["errors"].append(f"Missing required field: {field}")
        
        validation["is_valid"] = len(validation["errors"]) == 0
        
        return validation