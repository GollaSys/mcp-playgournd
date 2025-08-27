"""MCP Learning Project - A comprehensive Python MCP implementation."""

__version__ = "0.1.0"
__author__ = "MCP Learning Project"
__description__ = "A comprehensive Python MCP learning project demonstrating file management and task automation"

# Make package importable
import sys
from pathlib import Path

# Add package root to Python path
package_root = Path(__file__).parent.parent
if str(package_root) not in sys.path:
    sys.path.insert(0, str(package_root))