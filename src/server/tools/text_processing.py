"""Text processing tools for MCP server."""

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from mcp.types import Tool, TextContent
from pydantic import BaseModel, Field

from ...utils.helpers import safe_read_file, validate_path, execute_safe_command
from ...utils.logging_config import get_logger

logger = get_logger(__name__)


class TextAnalyzeArgs(BaseModel):
    """Arguments for text analysis tool."""
    path: str = Field(description="Path to the text file to analyze")
    encoding: str = Field(default="utf-8", description="File encoding")
    include_stats: bool = Field(default=True, description="Include basic statistics")
    include_patterns: bool = Field(default=True, description="Include pattern analysis")
    include_readability: bool = Field(default=True, description="Include readability metrics")


class TextSearchArgs(BaseModel):
    """Arguments for text search tool."""
    path: str = Field(description="Path to the text file to search")
    pattern: str = Field(description="Search pattern (regex supported)")
    case_sensitive: bool = Field(default=False, description="Case sensitive search")
    context_lines: int = Field(default=2, description="Number of context lines around matches")
    max_matches: int = Field(default=100, description="Maximum number of matches to return")


class TextReplaceArgs(BaseModel):
    """Arguments for text replacement tool."""
    path: str = Field(description="Path to the text file")
    search_pattern: str = Field(description="Pattern to search for")
    replacement: str = Field(description="Replacement text")
    case_sensitive: bool = Field(default=False, description="Case sensitive search")
    regex_mode: bool = Field(default=False, description="Use regex for pattern matching")
    backup: bool = Field(default=True, description="Create backup before replacement")
    dry_run: bool = Field(default=True, description="Show what would be replaced without doing it")


class TextTransformArgs(BaseModel):
    """Arguments for text transformation tool."""
    path: str = Field(description="Path to the text file")
    operation: str = Field(description="Transform operation: uppercase, lowercase, title_case, strip_whitespace, normalize_line_endings")
    backup: bool = Field(default=True, description="Create backup before transformation")


class ExecuteCommandArgs(BaseModel):
    """Arguments for command execution tool."""
    command: List[str] = Field(description="Command and arguments as list")
    timeout: int = Field(default=30, description="Command timeout in seconds")
    working_directory: Optional[str] = Field(default=None, description="Working directory for command")


class TextProcessingTools:
    """Collection of text processing tools for MCP server."""
    
    def __init__(self, base_path: Optional[Path] = None):
        """Initialize text processing tools.
        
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
                name="text_analyze",
                description="Analyze text files for patterns, statistics, and readability",
                inputSchema=TextAnalyzeArgs.model_json_schema()
            ),
            Tool(
                name="text_search",
                description="Search for patterns in text files with context",
                inputSchema=TextSearchArgs.model_json_schema()
            ),
            Tool(
                name="text_replace",
                description="Find and replace text in files with backup support",
                inputSchema=TextReplaceArgs.model_json_schema()
            ),
            Tool(
                name="text_transform",
                description="Apply transformations to text files",
                inputSchema=TextTransformArgs.model_json_schema()
            ),
            Tool(
                name="execute_command",
                description="Execute safe system commands",
                inputSchema=ExecuteCommandArgs.model_json_schema()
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
            if tool_name == "text_analyze":
                return await self._text_analyze(TextAnalyzeArgs(**arguments))
            elif tool_name == "text_search":
                return await self._text_search(TextSearchArgs(**arguments))
            elif tool_name == "text_replace":
                return await self._text_replace(TextReplaceArgs(**arguments))
            elif tool_name == "text_transform":
                return await self._text_transform(TextTransformArgs(**arguments))
            elif tool_name == "execute_command":
                return await self._execute_command(ExecuteCommandArgs(**arguments))
            else:
                raise ValueError(f"Unknown tool: {tool_name}")
        except Exception as e:
            logger.error(f"Error calling tool {tool_name}: {e}")
            return [TextContent(
                type="text",
                text=f"Error: {str(e)}"
            )]
    
    async def _text_analyze(self, args: TextAnalyzeArgs) -> List[TextContent]:
        """Analyze text file content.
        
        Args:
            args: Text analysis arguments
            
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
            content = await safe_read_file(file_path, args.encoding)
            
            analysis = {
                "file_path": str(file_path),
                "encoding": args.encoding,
                "operation": "analyze"
            }
            
            if args.include_stats:
                analysis["statistics"] = self._calculate_text_statistics(content)
            
            if args.include_patterns:
                analysis["patterns"] = self._analyze_patterns(content)
            
            if args.include_readability:
                analysis["readability"] = self._calculate_readability(content)
            
            result = {
                "success": True,
                "analysis": analysis
            }
            
            logger.info(f"Analyzed text file: {file_path}")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to analyze text: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    async def _text_search(self, args: TextSearchArgs) -> List[TextContent]:
        """Search for patterns in text file.
        
        Args:
            args: Text search arguments
            
        Returns:
            Tool execution result
        """
        try:
            file_path = validate_path(Path(args.path), self.base_path)
            
            if not file_path.exists():
                raise ValueError(f"File not found: {file_path}")
            
            content = await safe_read_file(file_path)
            lines = content.splitlines()
            
            # Compile regex pattern
            flags = 0 if args.case_sensitive else re.IGNORECASE
            try:
                pattern = re.compile(args.pattern, flags)
            except re.error as e:
                raise ValueError(f"Invalid regex pattern: {e}")
            
            matches = []
            for i, line in enumerate(lines):
                if pattern.search(line):
                    # Get context lines
                    start_line = max(0, i - args.context_lines)
                    end_line = min(len(lines), i + args.context_lines + 1)
                    context = lines[start_line:end_line]
                    
                    match_info = {
                        "line_number": i + 1,
                        "line_content": line,
                        "matches": [m.group() for m in pattern.finditer(line)],
                        "context": context,
                        "context_start_line": start_line + 1
                    }
                    matches.append(match_info)
                    
                    if len(matches) >= args.max_matches:
                        break
            
            result = {
                "success": True,
                "file_path": str(file_path),
                "search_pattern": args.pattern,
                "case_sensitive": args.case_sensitive,
                "total_matches": len(matches),
                "matches": matches,
                "operation": "search"
            }
            
            if len(matches) >= args.max_matches:
                result["note"] = f"Results limited to {args.max_matches} matches"
            
            logger.info(f"Text search in {file_path}: {len(matches)} matches found")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to search text: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    async def _text_replace(self, args: TextReplaceArgs) -> List[TextContent]:
        """Replace text in file.
        
        Args:
            args: Text replacement arguments
            
        Returns:
            Tool execution result
        """
        try:
            file_path = validate_path(Path(args.path), self.base_path)
            
            if not file_path.exists():
                raise ValueError(f"File not found: {file_path}")
            
            original_content = await safe_read_file(file_path)
            
            # Perform replacement
            if args.regex_mode:
                flags = 0 if args.case_sensitive else re.IGNORECASE
                try:
                    new_content = re.sub(args.search_pattern, args.replacement, original_content, flags=flags)
                    # Count matches for reporting
                    match_count = len(re.findall(args.search_pattern, original_content, flags=flags))
                except re.error as e:
                    raise ValueError(f"Invalid regex pattern: {e}")
            else:
                if args.case_sensitive:
                    new_content = original_content.replace(args.search_pattern, args.replacement)
                    match_count = original_content.count(args.search_pattern)
                else:
                    # Case insensitive replacement for plain text
                    def replace_ignore_case(text: str, old: str, new: str) -> str:
                        pattern = re.escape(old)
                        return re.sub(pattern, new, text, flags=re.IGNORECASE)
                    
                    new_content = replace_ignore_case(original_content, args.search_pattern, args.replacement)
                    match_count = len(re.findall(re.escape(args.search_pattern), original_content, re.IGNORECASE))
            
            result = {
                "success": True,
                "file_path": str(file_path),
                "search_pattern": args.search_pattern,
                "replacement": args.replacement,
                "matches_found": match_count,
                "changes_made": original_content != new_content,
                "dry_run": args.dry_run,
                "operation": "replace"
            }
            
            if args.dry_run:
                result["preview"] = {
                    "original_length": len(original_content),
                    "new_length": len(new_content),
                    "size_change": len(new_content) - len(original_content)
                }
                result["message"] = f"Dry run: Would replace {match_count} occurrences"
            else:
                # Create backup if requested
                if args.backup and original_content != new_content:
                    backup_path = file_path.with_suffix(f"{file_path.suffix}.bak")
                    with open(backup_path, 'w', encoding='utf-8') as f:
                        f.write(original_content)
                    result["backup_created"] = str(backup_path)
                
                # Write the new content
                if original_content != new_content:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    result["message"] = f"Replaced {match_count} occurrences"
                else:
                    result["message"] = "No changes needed"
            
            logger.info(f"Text replace in {file_path}: {match_count} matches {'(dry run)' if args.dry_run else ''}")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to replace text: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    async def _text_transform(self, args: TextTransformArgs) -> List[TextContent]:
        """Apply transformations to text file.
        
        Args:
            args: Text transformation arguments
            
        Returns:
            Tool execution result
        """
        try:
            file_path = validate_path(Path(args.path), self.base_path)
            
            if not file_path.exists():
                raise ValueError(f"File not found: {file_path}")
            
            original_content = await safe_read_file(file_path)
            
            # Apply transformation
            if args.operation == "uppercase":
                new_content = original_content.upper()
            elif args.operation == "lowercase":
                new_content = original_content.lower()
            elif args.operation == "title_case":
                new_content = original_content.title()
            elif args.operation == "strip_whitespace":
                lines = original_content.splitlines()
                new_content = "\n".join(line.strip() for line in lines)
            elif args.operation == "normalize_line_endings":
                new_content = original_content.replace('\r\n', '\n').replace('\r', '\n')
            else:
                raise ValueError(f"Unknown transformation: {args.operation}")
            
            result = {
                "success": True,
                "file_path": str(file_path),
                "operation": args.operation,
                "changes_made": original_content != new_content,
                "original_length": len(original_content),
                "new_length": len(new_content)
            }
            
            if original_content != new_content:
                # Create backup if requested
                if args.backup:
                    backup_path = file_path.with_suffix(f"{file_path.suffix}.bak")
                    with open(backup_path, 'w', encoding='utf-8') as f:
                        f.write(original_content)
                    result["backup_created"] = str(backup_path)
                
                # Write the transformed content
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                result["message"] = f"Applied {args.operation} transformation"
            else:
                result["message"] = "No changes needed"
            
            logger.info(f"Text transform ({args.operation}) applied to {file_path}")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to transform text: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    async def _execute_command(self, args: ExecuteCommandArgs) -> List[TextContent]:
        """Execute a safe system command.
        
        Args:
            args: Command execution arguments
            
        Returns:
            Tool execution result
        """
        try:
            working_dir = None
            if args.working_directory:
                working_dir = validate_path(Path(args.working_directory), self.base_path)
            
            result = await execute_safe_command(args.command, args.timeout)
            
            # Add working directory info if specified
            if working_dir:
                result["working_directory"] = str(working_dir)
            
            logger.info(f"Executed command: {' '.join(args.command)}")
            
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
            
        except Exception as e:
            error_msg = f"Failed to execute command: {e}"
            logger.error(error_msg)
            return [TextContent(
                type="text",
                text=json.dumps({"success": False, "error": error_msg}, indent=2)
            )]
    
    def _calculate_text_statistics(self, content: str) -> Dict[str, Any]:
        """Calculate basic text statistics.
        
        Args:
            content: Text content to analyze
            
        Returns:
            Dictionary with text statistics
        """
        lines = content.splitlines()
        words = content.split()
        
        # Count different types of characters
        char_counts = {
            "letters": sum(1 for c in content if c.isalpha()),
            "digits": sum(1 for c in content if c.isdigit()),
            "whitespace": sum(1 for c in content if c.isspace()),
            "punctuation": sum(1 for c in content if not c.isalnum() and not c.isspace())
        }
        
        return {
            "total_characters": len(content),
            "total_lines": len(lines),
            "total_words": len(words),
            "average_line_length": sum(len(line) for line in lines) / len(lines) if lines else 0,
            "average_word_length": sum(len(word) for word in words) / len(words) if words else 0,
            "character_distribution": char_counts,
            "empty_lines": sum(1 for line in lines if not line.strip()),
            "longest_line": max(len(line) for line in lines) if lines else 0,
            "longest_word": max(len(word) for word in words) if words else 0
        }
    
    def _analyze_patterns(self, content: str) -> Dict[str, Any]:
        """Analyze common patterns in text.
        
        Args:
            content: Text content to analyze
            
        Returns:
            Dictionary with pattern analysis
        """
        patterns = {}
        
        # Email addresses
        email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        patterns["emails"] = len(email_pattern.findall(content))
        
        # URLs
        url_pattern = re.compile(r'https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:\w*))?)?')
        patterns["urls"] = len(url_pattern.findall(content))
        
        # Phone numbers (simple pattern)
        phone_pattern = re.compile(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b')
        patterns["phone_numbers"] = len(phone_pattern.findall(content))
        
        # Dates (simple patterns)
        date_patterns = [
            r'\d{1,2}/\d{1,2}/\d{4}',  # MM/DD/YYYY
            r'\d{4}-\d{2}-\d{2}',      # YYYY-MM-DD
        ]
        patterns["dates"] = sum(len(re.findall(pattern, content)) for pattern in date_patterns)
        
        # Numbers
        number_pattern = re.compile(r'\b\d+(?:\.\d+)?\b')
        patterns["numbers"] = len(number_pattern.findall(content))
        
        return patterns
    
    def _calculate_readability(self, content: str) -> Dict[str, Any]:
        """Calculate basic readability metrics.
        
        Args:
            content: Text content to analyze
            
        Returns:
            Dictionary with readability metrics
        """
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip()]
        words = content.split()
        
        if not sentences or not words:
            return {"error": "Insufficient text for readability analysis"}
        
        # Basic metrics
        avg_sentence_length = len(words) / len(sentences)
        avg_word_length = sum(len(word) for word in words) / len(words)
        
        # Simple complexity score (0-100, higher = more complex)
        complexity_score = min(100, (avg_sentence_length * 2) + (avg_word_length * 10))
        
        return {
            "total_sentences": len(sentences),
            "average_sentence_length": round(avg_sentence_length, 2),
            "average_word_length": round(avg_word_length, 2),
            "complexity_score": round(complexity_score, 1),
            "complexity_level": self._get_complexity_level(complexity_score)
        }
    
    def _get_complexity_level(self, score: float) -> str:
        """Get complexity level description.
        
        Args:
            score: Complexity score
            
        Returns:
            Complexity level description
        """
        if score < 30:
            return "Very Easy"
        elif score < 50:
            return "Easy"
        elif score < 70:
            return "Medium"
        elif score < 85:
            return "Hard"
        else:
            return "Very Hard"