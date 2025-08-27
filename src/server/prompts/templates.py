"""Prompt templates for MCP server."""

from typing import Any, Dict, List, Optional
from mcp.types import Prompt, PromptArgument
from pydantic import BaseModel, Field


class PromptTemplates:
    """Collection of prompt templates for various tasks."""
    
    def __init__(self):
        """Initialize prompt templates."""
        self.prompts = self._create_prompts()
    
    def _create_prompts(self) -> List[Prompt]:
        """Create the list of available prompts.
        
        Returns:
            List of Prompt objects
        """
        return [
            Prompt(
                name="analyze_code",
                description="Analyze code files for best practices, potential issues, and improvements",
                arguments=[
                    PromptArgument(
                        name="file_path",
                        description="Path to the code file to analyze",
                        required=True
                    ),
                    PromptArgument(
                        name="language",
                        description="Programming language (auto-detected if not specified)",
                        required=False
                    ),
                    PromptArgument(
                        name="focus_areas",
                        description="Specific areas to focus on (e.g., security, performance, style)",
                        required=False
                    )
                ]
            ),
            Prompt(
                name="generate_docs",
                description="Generate documentation for code files or projects",
                arguments=[
                    PromptArgument(
                        name="target_path",
                        description="Path to file or directory to document",
                        required=True
                    ),
                    PromptArgument(
                        name="doc_type",
                        description="Type of documentation (api, user_guide, readme, comments)",
                        required=False
                    ),
                    PromptArgument(
                        name="audience",
                        description="Target audience (developers, users, maintainers)",
                        required=False
                    )
                ]
            ),
            Prompt(
                name="review_logs",
                description="Analyze log files for issues, patterns, and recommendations",
                arguments=[
                    PromptArgument(
                        name="log_path",
                        description="Path to the log file to analyze",
                        required=True
                    ),
                    PromptArgument(
                        name="time_range",
                        description="Time range to focus on (e.g., last_hour, today, last_week)",
                        required=False
                    ),
                    PromptArgument(
                        name="severity_level",
                        description="Minimum severity level to consider (debug, info, warn, error)",
                        required=False
                    )
                ]
            ),
            Prompt(
                name="summarize_directory",
                description="Create a summary of directory contents and purpose",
                arguments=[
                    PromptArgument(
                        name="directory_path",
                        description="Path to the directory to summarize",
                        required=True
                    ),
                    PromptArgument(
                        name="depth",
                        description="How deep to analyze (1-3, default 2)",
                        required=False
                    ),
                    PromptArgument(
                        name="include_files",
                        description="Whether to include individual file analysis",
                        required=False
                    )
                ]
            ),
            Prompt(
                name="debug_error",
                description="Help debug errors by analyzing error messages and context",
                arguments=[
                    PromptArgument(
                        name="error_message",
                        description="The error message or stack trace",
                        required=True
                    ),
                    PromptArgument(
                        name="context_path",
                        description="Path to relevant code file or log",
                        required=False
                    ),
                    PromptArgument(
                        name="environment",
                        description="Environment details (OS, language version, etc.)",
                        required=False
                    )
                ]
            ),
            Prompt(
                name="refactor_suggestions",
                description="Suggest refactoring improvements for code",
                arguments=[
                    PromptArgument(
                        name="code_path",
                        description="Path to code file or directory",
                        required=True
                    ),
                    PromptArgument(
                        name="refactor_type",
                        description="Type of refactoring (structure, performance, readability, maintainability)",
                        required=False
                    ),
                    PromptArgument(
                        name="constraints",
                        description="Any constraints or requirements to consider",
                        required=False
                    )
                ]
            )
        ]
    
    def get_prompt_template(self, prompt_name: str, arguments: Dict[str, Any]) -> str:
        """Generate a prompt from template with given arguments.
        
        Args:
            prompt_name: Name of the prompt template
            arguments: Arguments to fill in the template
            
        Returns:
            Generated prompt text
            
        Raises:
            ValueError: If prompt name is unknown
        """
        if prompt_name == "analyze_code":
            return self._generate_code_analysis_prompt(arguments)
        elif prompt_name == "generate_docs":
            return self._generate_documentation_prompt(arguments)
        elif prompt_name == "review_logs":
            return self._generate_log_review_prompt(arguments)
        elif prompt_name == "summarize_directory":
            return self._generate_directory_summary_prompt(arguments)
        elif prompt_name == "debug_error":
            return self._generate_debug_prompt(arguments)
        elif prompt_name == "refactor_suggestions":
            return self._generate_refactor_prompt(arguments)
        else:
            raise ValueError(f"Unknown prompt: {prompt_name}")
    
    def _generate_code_analysis_prompt(self, args: Dict[str, Any]) -> str:
        """Generate code analysis prompt.
        
        Args:
            args: Prompt arguments
            
        Returns:
            Generated prompt
        """
        file_path = args.get("file_path", "")
        language = args.get("language", "auto-detect")
        focus_areas = args.get("focus_areas", "general best practices")
        
        return f"""Please analyze the code file at '{file_path}' for quality, best practices, and potential improvements.

**Analysis Context:**
- Programming Language: {language}
- Focus Areas: {focus_areas}

**Please provide analysis in the following areas:**

1. **Code Quality & Style**
   - Adherence to language conventions and style guides
   - Code readability and clarity
   - Naming conventions
   - Code organization and structure

2. **Best Practices**
   - Following language-specific best practices
   - Design patterns usage
   - Error handling
   - Resource management

3. **Potential Issues**
   - Security vulnerabilities
   - Performance bottlenecks
   - Memory leaks or resource issues
   - Logic errors or edge cases

4. **Maintainability**
   - Code documentation and comments
   - Testability
   - Modularity and coupling
   - Technical debt indicators

5. **Specific Recommendations**
   - Concrete improvement suggestions
   - Code refactoring opportunities
   - Library or tool recommendations
   - Priority of issues (high, medium, low)

Please provide specific examples from the code where applicable and explain the reasoning behind your recommendations."""
    
    def _generate_documentation_prompt(self, args: Dict[str, Any]) -> str:
        """Generate documentation prompt.
        
        Args:
            args: Prompt arguments
            
        Returns:
            Generated prompt
        """
        target_path = args.get("target_path", "")
        doc_type = args.get("doc_type", "comprehensive documentation")
        audience = args.get("audience", "developers and users")
        
        return f"""Please generate {doc_type} for the code at '{target_path}', targeting {audience}.

**Documentation Requirements:**

1. **Overview Section**
   - Purpose and functionality
   - Key features and capabilities
   - Architecture overview (if applicable)

2. **Technical Details**
   - API documentation (classes, functions, methods)
   - Parameters, return values, and exceptions
   - Usage examples and code snippets
   - Dependencies and requirements

3. **User Guide** (if applicable)
   - Installation instructions
   - Getting started guide
   - Common use cases and examples
   - Configuration options

4. **Developer Information** (if applicable)
   - Contributing guidelines
   - Development setup
   - Testing procedures
   - Code structure and organization

5. **Additional Sections**
   - Troubleshooting common issues
   - FAQ section
   - Version history and changelog
   - License and attribution

**Documentation Style:**
- Clear and concise language
- Well-structured with proper headings
- Include code examples where helpful
- Use markdown formatting
- Ensure accuracy and completeness

Please tailor the documentation depth and focus based on the specified audience and documentation type."""
    
    def _generate_log_review_prompt(self, args: Dict[str, Any]) -> str:
        """Generate log review prompt.
        
        Args:
            args: Prompt arguments
            
        Returns:
            Generated prompt
        """
        log_path = args.get("log_path", "")
        time_range = args.get("time_range", "recent entries")
        severity_level = args.get("severity_level", "all levels")
        
        return f"""Please analyze the log file at '{log_path}' and provide insights about system health and issues.

**Analysis Scope:**
- Time Range: {time_range}
- Severity Level: {severity_level}

**Please provide analysis in these areas:**

1. **System Health Assessment**
   - Overall system status and stability
   - Error rates and patterns
   - Performance indicators
   - Resource utilization signs

2. **Issue Identification**
   - Critical errors and failures
   - Warning patterns that need attention
   - Recurring problems
   - Anomalous behavior

3. **Pattern Analysis**
   - Temporal patterns (time-based trends)
   - Frequency analysis of different message types
   - Correlation between different events
   - Peak activity periods

4. **Error Analysis**
   - Most common error types
   - Error escalation patterns
   - Potential root causes
   - Impact assessment

5. **Recommendations**
   - Immediate actions required
   - Preventive measures
   - Monitoring improvements
   - Log configuration suggestions

6. **Summary Metrics**
   - Key statistics and counts
   - Health score assessment
   - Trend indicators
   - Performance benchmarks

Please prioritize issues by severity and provide specific examples from the logs where relevant. Include timestamps and context for critical findings."""
    
    def _generate_directory_summary_prompt(self, args: Dict[str, Any]) -> str:
        """Generate directory summary prompt.
        
        Args:
            args: Prompt arguments
            
        Returns:
            Generated prompt
        """
        directory_path = args.get("directory_path", "")
        depth = args.get("depth", "2")
        include_files = args.get("include_files", "true")
        
        return f"""Please analyze and summarize the directory structure at '{directory_path}' to understand its purpose and organization.

**Analysis Parameters:**
- Analysis Depth: {depth} levels
- Include File Analysis: {include_files}

**Please provide a comprehensive summary covering:**

1. **Directory Overview**
   - Primary purpose and functionality
   - Project type and technology stack
   - Overall organization pattern

2. **Structure Analysis**
   - Directory hierarchy and organization
   - Key directories and their purposes
   - File distribution and patterns
   - Naming conventions used

3. **Content Classification**
   - Source code files and languages
   - Configuration and settings files
   - Documentation and README files
   - Build and deployment scripts
   - Test files and test data
   - Asset files (images, data, etc.)

4. **Project Insights**
   - Development framework or platform
   - Architecture patterns observed
   - Key dependencies and tools
   - Project maturity indicators

5. **Notable Findings**
   - Important files and entry points
   - Configuration highlights
   - Potential issues or inconsistencies
   - Missing standard files or directories

6. **Quality Indicators**
   - Documentation coverage
   - Test coverage indicators
   - Code organization quality
   - Maintenance status

Please provide specific examples and file references where relevant. Focus on helping understand what this codebase does and how it's structured."""
    
    def _generate_debug_prompt(self, args: Dict[str, Any]) -> str:
        """Generate debugging help prompt.
        
        Args:
            args: Prompt arguments
            
        Returns:
            Generated prompt
        """
        error_message = args.get("error_message", "")
        context_path = args.get("context_path", "")
        environment = args.get("environment", "not specified")
        
        return f"""Please help debug the following error and provide troubleshooting guidance.

**Error Information:**
```
{error_message}
```

**Context:**
- Context File/Log: {context_path if context_path else "Not provided"}
- Environment: {environment}

**Please provide debugging assistance in these areas:**

1. **Error Analysis**
   - Error type and category
   - Root cause analysis
   - Error severity and impact
   - Common scenarios that trigger this error

2. **Immediate Troubleshooting Steps**
   - Quick fixes to try first
   - Verification steps
   - Data to collect for further diagnosis
   - Safe recovery procedures

3. **Detailed Investigation**
   - Code areas to examine
   - Log files to check
   - Configuration settings to verify
   - Environment factors to consider

4. **Common Causes**
   - Typical reasons for this error
   - Environmental issues
   - Configuration problems
   - Code-related causes

5. **Resolution Strategies**
   - Step-by-step fix procedures
   - Alternative approaches
   - Preventive measures
   - Best practices to avoid recurrence

6. **Additional Information Needed**
   - Questions to help narrow down the issue
   - Diagnostic commands to run
   - Information to gather
   - Tests to perform

Please provide specific, actionable advice prioritized by likelihood of success and ease of implementation."""
    
    def _generate_refactor_prompt(self, args: Dict[str, Any]) -> str:
        """Generate refactoring suggestions prompt.
        
        Args:
            args: Prompt arguments
            
        Returns:
            Generated prompt
        """
        code_path = args.get("code_path", "")
        refactor_type = args.get("refactor_type", "general improvements")
        constraints = args.get("constraints", "none specified")
        
        return f"""Please analyze the code at '{code_path}' and suggest refactoring improvements.

**Refactoring Context:**
- Focus Area: {refactor_type}
- Constraints: {constraints}

**Please provide refactoring suggestions in these categories:**

1. **Code Structure Improvements**
   - Class and method organization
   - Separation of concerns
   - Design pattern applications
   - Module and package structure

2. **Performance Optimizations**
   - Algorithm improvements
   - Resource usage optimization
   - Caching opportunities
   - Bottleneck elimination

3. **Readability Enhancements**
   - Variable and function naming
   - Code simplification
   - Comment and documentation improvements
   - Complexity reduction

4. **Maintainability Improvements**
   - Code duplication elimination
   - Error handling enhancement
   - Test coverage improvements
   - Configuration externalization

5. **Modern Best Practices**
   - Language feature utilization
   - Library and framework updates
   - Security improvements
   - Standards compliance

6. **Implementation Plan**
   - Priority ranking of suggestions
   - Step-by-step refactoring approach
   - Risk assessment for changes
   - Testing strategy for refactored code

**For each suggestion, please provide:**
- Clear description of the current issue
- Proposed solution with code examples
- Benefits of the change
- Implementation difficulty (easy, medium, hard)
- Potential risks or considerations

Focus on practical, implementable suggestions that provide clear value while respecting the specified constraints."""