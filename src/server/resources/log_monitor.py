"""Log file monitoring resource for MCP server."""

import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from mcp.types import Resource, TextResourceContents

from ...utils.helpers import safe_read_file, validate_path
from ...utils.logging_config import get_logger

logger = get_logger(__name__)


class LogMonitorResource:
    """Resource for monitoring and analyzing log files."""
    
    def __init__(self, log_paths: Optional[List[Path]] = None):
        """Initialize the log monitor resource.
        
        Args:
            log_paths: List of log file paths to monitor
        """
        self.log_paths = log_paths or []
        self.resource_type = "logs://monitor"
        
        # Common log patterns
        self.log_patterns = [
            "*.log", "*.log.*", "*.out", "*.err",
            "syslog*", "messages*", "kern.log*"
        ]
        
        # Log level patterns
        self.log_levels = {
            "ERROR": re.compile(r'\b(ERROR|FATAL|CRITICAL)\b', re.IGNORECASE),
            "WARN": re.compile(r'\b(WARN|WARNING)\b', re.IGNORECASE),
            "INFO": re.compile(r'\b(INFO|INFORMATION)\b', re.IGNORECASE),
            "DEBUG": re.compile(r'\b(DEBUG|TRACE)\b', re.IGNORECASE)
        }
    
    async def list_resources(self) -> List[Resource]:
        """List available log monitoring resources.
        
        Returns:
            List of available log resources
        """
        resources = [
            Resource(
                uri=f"{self.resource_type}/file",
                name="Log File Analysis",
                description="Analyze a specific log file",
                mimeType="application/json"
            ),
            Resource(
                uri=f"{self.resource_type}/discover",
                name="Discover Log Files",
                description="Find log files in directory",
                mimeType="application/json"
            ),
            Resource(
                uri=f"{self.resource_type}/tail",
                name="Log Tail",
                description="Get recent entries from log file",
                mimeType="application/json"
            ),
            Resource(
                uri=f"{self.resource_type}/search",
                name="Log Search",
                description="Search log files for patterns",
                mimeType="application/json"
            ),
            Resource(
                uri=f"{self.resource_type}/summary",
                name="Log Summary",
                description="Get summary statistics for log file",
                mimeType="application/json"
            )
        ]
        
        # Add monitored log files as individual resources
        for log_path in self.log_paths:
            if log_path.exists():
                resources.append(Resource(
                    uri=f"{self.resource_type}/monitored/{log_path.name}",
                    name=f"Log: {log_path.name}",
                    description=f"Monitored log file: {log_path}",
                    mimeType="application/json"
                ))
        
        return resources
    
    async def get_resource(self, uri: str) -> TextResourceContents:
        """Get log resource contents.
        
        Args:
            uri: Resource URI
            
        Returns:
            Log resource contents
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
                return await self._analyze_log_file(file_path)
            elif resource_name == "discover":
                search_path = Path(params.get("path", Path.cwd()))
                return await self._discover_log_files(search_path)
            elif resource_name == "tail":
                file_path = Path(params.get("path", ""))
                lines = int(params.get("lines", "100"))
                return await self._tail_log_file(file_path, lines)
            elif resource_name == "search":
                file_path = Path(params.get("path", ""))
                pattern = params.get("pattern", "")
                return await self._search_log_file(file_path, pattern)
            elif resource_name == "summary":
                file_path = Path(params.get("path", ""))
                return await self._summarize_log_file(file_path)
            elif resource_name.startswith("monitored/"):
                log_name = resource_name.replace("monitored/", "")
                return await self._get_monitored_log(log_name)
            else:
                raise ValueError(f"Unknown resource: {resource_name}")
                
        except Exception as e:
            logger.error(f"Error getting log resource {uri}: {e}")
            raise ValueError(f"Failed to get log resource: {e}")
    
    async def _analyze_log_file(self, file_path: Path) -> TextResourceContents:
        """Analyze a log file comprehensively.
        
        Args:
            file_path: Path to log file
            
        Returns:
            Log analysis results
        """
        validated_path = validate_path(file_path)
        
        if not validated_path.exists():
            raise ValueError(f"Log file not found: {file_path}")
        
        try:
            content = await safe_read_file(validated_path, max_size=50 * 1024 * 1024)  # 50MB limit
            lines = content.splitlines()
            
            analysis = {
                "file_info": {
                    "path": str(validated_path),
                    "size": validated_path.stat().st_size,
                    "modified": validated_path.stat().st_mtime,
                    "total_lines": len(lines)
                },
                "log_levels": self._analyze_log_levels(lines),
                "time_analysis": await self._analyze_timestamps(lines),
                "error_analysis": self._analyze_errors(lines),
                "patterns": self._find_common_patterns(lines),
                "recent_entries": lines[-10:] if lines else []
            }
            
            return TextResourceContents(
                uri=f"{self.resource_type}/file?path={file_path}",
                mimeType="application/json",
                text=json.dumps(analysis, indent=2, default=str)
            )
            
        except Exception as e:
            logger.error(f"Error analyzing log file {file_path}: {e}")
            raise ValueError(f"Failed to analyze log file: {e}")
    
    async def _discover_log_files(self, search_path: Path) -> TextResourceContents:
        """Discover log files in a directory.
        
        Args:
            search_path: Path to search in
            
        Returns:
            List of discovered log files
        """
        validated_path = validate_path(search_path)
        
        if not validated_path.exists():
            raise ValueError(f"Search path not found: {search_path}")
        
        log_files = []
        
        # Search for log files using patterns
        for pattern in self.log_patterns:
            for file_path in validated_path.rglob(pattern):
                if file_path.is_file():
                    try:
                        stat_info = file_path.stat()
                        log_info = {
                            "path": str(file_path),
                            "name": file_path.name,
                            "size": stat_info.st_size,
                            "modified": stat_info.st_mtime,
                            "relative_path": str(file_path.relative_to(validated_path))
                        }
                        
                        # Quick analysis preview
                        if stat_info.st_size < 1024 * 1024:  # 1MB limit for preview
                            try:
                                content = await safe_read_file(file_path, max_size=1024*1024)
                                lines = content.splitlines()
                                log_info["preview"] = {
                                    "lines": len(lines),
                                    "sample_entries": lines[-5:] if lines else [],
                                    "estimated_level_distribution": self._analyze_log_levels(lines[:100])
                                }
                            except Exception:
                                log_info["preview"] = {"error": "Could not read file"}
                        
                        log_files.append(log_info)
                    except Exception as e:
                        logger.warning(f"Error processing {file_path}: {e}")
        
        result = {
            "search_path": str(validated_path),
            "total_found": len(log_files),
            "log_files": sorted(log_files, key=lambda x: x["modified"], reverse=True)
        }
        
        return TextResourceContents(
            uri=f"{self.resource_type}/discover?path={search_path}",
            mimeType="application/json",
            text=json.dumps(result, indent=2, default=str)
        )
    
    async def _tail_log_file(self, file_path: Path, lines: int = 100) -> TextResourceContents:
        """Get recent entries from a log file.
        
        Args:
            file_path: Path to log file
            lines: Number of recent lines to get
            
        Returns:
            Recent log entries
        """
        validated_path = validate_path(file_path)
        
        if not validated_path.exists():
            raise ValueError(f"Log file not found: {file_path}")
        
        try:
            content = await safe_read_file(validated_path)
            all_lines = content.splitlines()
            recent_lines = all_lines[-lines:] if all_lines else []
            
            result = {
                "file_path": str(validated_path),
                "total_lines": len(all_lines),
                "requested_lines": lines,
                "returned_lines": len(recent_lines),
                "entries": recent_lines,
                "analysis": {
                    "levels": self._analyze_log_levels(recent_lines),
                    "errors_in_tail": len([line for line in recent_lines 
                                         if self.log_levels["ERROR"].search(line)])
                }
            }
            
            return TextResourceContents(
                uri=f"{self.resource_type}/tail?path={file_path}&lines={lines}",
                mimeType="application/json",
                text=json.dumps(result, indent=2)
            )
            
        except Exception as e:
            logger.error(f"Error tailing log file {file_path}: {e}")
            raise ValueError(f"Failed to tail log file: {e}")
    
    async def _search_log_file(self, file_path: Path, pattern: str) -> TextResourceContents:
        """Search log file for patterns.
        
        Args:
            file_path: Path to log file
            pattern: Search pattern (regex)
            
        Returns:
            Search results
        """
        validated_path = validate_path(file_path)
        
        if not validated_path.exists():
            raise ValueError(f"Log file not found: {file_path}")
        
        if not pattern:
            raise ValueError("Search pattern is required")
        
        try:
            regex = re.compile(pattern, re.IGNORECASE)
            content = await safe_read_file(validated_path)
            lines = content.splitlines()
            
            matches = []
            for i, line in enumerate(lines, 1):
                if regex.search(line):
                    matches.append({
                        "line_number": i,
                        "content": line,
                        "match": regex.search(line).group() if regex.search(line) else ""
                    })
            
            result = {
                "file_path": str(validated_path),
                "search_pattern": pattern,
                "total_lines": len(lines),
                "matches_found": len(matches),
                "matches": matches[:1000]  # Limit results
            }
            
            if len(matches) > 1000:
                result["note"] = "Results truncated to first 1000 matches"
            
            return TextResourceContents(
                uri=f"{self.resource_type}/search?path={file_path}&pattern={pattern}",
                mimeType="application/json",
                text=json.dumps(result, indent=2)
            )
            
        except re.error as e:
            raise ValueError(f"Invalid regex pattern: {e}")
        except Exception as e:
            logger.error(f"Error searching log file {file_path}: {e}")
            raise ValueError(f"Failed to search log file: {e}")
    
    async def _summarize_log_file(self, file_path: Path) -> TextResourceContents:
        """Generate summary statistics for a log file.
        
        Args:
            file_path: Path to log file
            
        Returns:
            Log summary statistics
        """
        validated_path = validate_path(file_path)
        
        if not validated_path.exists():
            raise ValueError(f"Log file not found: {file_path}")
        
        try:
            content = await safe_read_file(validated_path)
            lines = content.splitlines()
            
            summary = {
                "file_info": {
                    "path": str(validated_path),
                    "size": validated_path.stat().st_size,
                    "modified": validated_path.stat().st_mtime,
                    "total_lines": len(lines)
                },
                "log_levels": self._analyze_log_levels(lines),
                "time_analysis": await self._analyze_timestamps(lines),
                "top_errors": self._get_top_errors(lines),
                "hourly_distribution": self._analyze_hourly_distribution(lines),
                "health_score": self._calculate_health_score(lines)
            }
            
            return TextResourceContents(
                uri=f"{self.resource_type}/summary?path={file_path}",
                mimeType="application/json",
                text=json.dumps(summary, indent=2, default=str)
            )
            
        except Exception as e:
            logger.error(f"Error summarizing log file {file_path}: {e}")
            raise ValueError(f"Failed to summarize log file: {e}")
    
    async def _get_monitored_log(self, log_name: str) -> TextResourceContents:
        """Get a monitored log file.
        
        Args:
            log_name: Name of the monitored log file
            
        Returns:
            Monitored log contents
        """
        matching_logs = [p for p in self.log_paths if p.name == log_name]
        
        if not matching_logs:
            raise ValueError(f"Monitored log not found: {log_name}")
        
        return await self._analyze_log_file(matching_logs[0])
    
    def _analyze_log_levels(self, lines: List[str]) -> Dict[str, int]:
        """Analyze log levels in lines.
        
        Args:
            lines: List of log lines
            
        Returns:
            Dictionary with level counts
        """
        level_counts = {level: 0 for level in self.log_levels.keys()}
        
        for line in lines:
            for level, pattern in self.log_levels.items():
                if pattern.search(line):
                    level_counts[level] += 1
                    break
        
        return level_counts
    
    async def _analyze_timestamps(self, lines: List[str]) -> Dict[str, Any]:
        """Analyze timestamps in log lines.
        
        Args:
            lines: List of log lines
            
        Returns:
            Timestamp analysis results
        """
        timestamp_patterns = [
            re.compile(r'\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}'),  # YYYY-MM-DD HH:MM:SS
            re.compile(r'\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}:\d{2}'),   # MM/DD/YYYY HH:MM:SS
            re.compile(r'\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}')      # Mon DD HH:MM:SS
        ]
        
        timestamps = []
        for line in lines[:100]:  # Sample first 100 lines
            for pattern in timestamp_patterns:
                match = pattern.search(line)
                if match:
                    timestamps.append(match.group())
                    break
        
        return {
            "found_timestamps": len(timestamps),
            "sample_timestamps": timestamps[:5],
            "estimated_format": "unknown" if not timestamps else "standard"
        }
    
    def _analyze_errors(self, lines: List[str]) -> Dict[str, Any]:
        """Analyze errors in log lines.
        
        Args:
            lines: List of log lines
            
        Returns:
            Error analysis results
        """
        error_lines = []
        for i, line in enumerate(lines):
            if self.log_levels["ERROR"].search(line):
                error_lines.append({
                    "line_number": i + 1,
                    "content": line
                })
        
        return {
            "total_errors": len(error_lines),
            "recent_errors": error_lines[-10:] if error_lines else [],
            "error_rate": len(error_lines) / len(lines) if lines else 0
        }
    
    def _find_common_patterns(self, lines: List[str]) -> List[Dict[str, Any]]:
        """Find common patterns in log lines.
        
        Args:
            lines: List of log lines
            
        Returns:
            List of common patterns
        """
        # Simple pattern detection - could be enhanced
        patterns = {}
        
        for line in lines[:1000]:  # Sample first 1000 lines
            # Extract potential patterns (simplified)
            words = line.split()
            if len(words) > 2:
                pattern_key = " ".join(words[:3])  # First 3 words
                patterns[pattern_key] = patterns.get(pattern_key, 0) + 1
        
        # Return top patterns
        sorted_patterns = sorted(patterns.items(), key=lambda x: x[1], reverse=True)
        return [{"pattern": k, "count": v} for k, v in sorted_patterns[:10]]
    
    def _get_top_errors(self, lines: List[str]) -> List[Dict[str, Any]]:
        """Get most common error messages.
        
        Args:
            lines: List of log lines
            
        Returns:
            List of top errors
        """
        error_messages = {}
        
        for line in lines:
            if self.log_levels["ERROR"].search(line):
                # Simplified error extraction
                error_key = line[:100]  # First 100 chars as key
                error_messages[error_key] = error_messages.get(error_key, 0) + 1
        
        sorted_errors = sorted(error_messages.items(), key=lambda x: x[1], reverse=True)
        return [{"message": k, "count": v} for k, v in sorted_errors[:5]]
    
    def _analyze_hourly_distribution(self, lines: List[str]) -> Dict[int, int]:
        """Analyze hourly distribution of log entries.
        
        Args:
            lines: List of log lines
            
        Returns:
            Dictionary with hourly counts
        """
        hourly_counts = {hour: 0 for hour in range(24)}
        
        time_pattern = re.compile(r'(\d{2}):(\d{2}):(\d{2})')
        
        for line in lines[:1000]:  # Sample for performance
            match = time_pattern.search(line)
            if match:
                hour = int(match.group(1))
                if 0 <= hour <= 23:
                    hourly_counts[hour] += 1
        
        return hourly_counts
    
    def _calculate_health_score(self, lines: List[str]) -> Dict[str, Any]:
        """Calculate a health score for the log file.
        
        Args:
            lines: List of log lines
            
        Returns:
            Health score and explanation
        """
        if not lines:
            return {"score": 0, "status": "no_data", "explanation": "No log data"}
        
        levels = self._analyze_log_levels(lines)
        total_entries = sum(levels.values()) if levels.values() else len(lines)
        
        if total_entries == 0:
            return {"score": 50, "status": "unknown", "explanation": "No recognizable log levels"}
        
        error_rate = levels.get("ERROR", 0) / total_entries
        warn_rate = levels.get("WARN", 0) / total_entries
        
        # Simple scoring algorithm
        score = 100
        score -= error_rate * 50  # Errors heavily penalize
        score -= warn_rate * 20   # Warnings moderately penalize
        score = max(0, min(100, score))
        
        if score >= 90:
            status = "excellent"
        elif score >= 70:
            status = "good"
        elif score >= 50:
            status = "fair"
        else:
            status = "poor"
        
        return {
            "score": round(score, 1),
            "status": status,
            "explanation": f"Based on {error_rate:.2%} error rate and {warn_rate:.2%} warning rate"
        }