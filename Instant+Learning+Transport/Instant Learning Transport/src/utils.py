"""
Utility functions for debugging and logging.
"""

import json
import os
from datetime import datetime
from typing import Any, Dict


DEBUG_DIR = "debug"


def ensure_debug_dir() -> None:
    """Create debug directory if it doesn't exist."""
    if not os.path.exists(DEBUG_DIR):
        os.makedirs(DEBUG_DIR)
        print(f"Created debug directory: {DEBUG_DIR}/")


def save_debug_response(
    filename: str,
    data: Any,
    include_timestamp: bool = True
) -> str:
    """
    Save API response to debug directory.
    
    Args:
        filename: Base filename (without extension)
        data: Data to save (will be JSON serialized)
        include_timestamp: Whether to include timestamp in filename
        
    Returns:
        Path to saved file
    """
    ensure_debug_dir()
    
    # Add timestamp to filename if requested
    if include_timestamp:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{filename}_{timestamp}"
    
    filepath = os.path.join(DEBUG_DIR, f"{filename}.json")
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Saved debug file: {filepath}")
    return filepath



def print_section(title: str) -> None:
    """Print a formatted section header."""
    print(f"\n{'=' * 60}")
    print(f" {title}")
    print(f"{'=' * 60}")


def print_success(message: str) -> None:
    """Print a success message."""
    print(f"✓ {message}")


def print_error(message: str) -> None:
    """Print an error message."""
    print(f"✗ {message}")


def print_warning(message: str) -> None:
    """Print a warning message."""
    print(f"⚠ {message}")


def print_info(message: str) -> None:
    """Print an info message."""
    print(f"ℹ {message}")
