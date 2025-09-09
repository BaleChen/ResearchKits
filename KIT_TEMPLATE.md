# Adding a New Kit to ResearchKits

This guide explains how to add a new research tool to the ResearchKits collection.

## Step 1: Create Kit Directory Structure

```bash
mkdir -p research_kits/your_kit_name
```

Create the following files:
- `research_kits/your_kit_name/__init__.py`
- `research_kits/your_kit_name/cli.py`
- `research_kits/your_kit_name/core.py` (optional, for main functionality)

## Step 2: Implement Your Kit

### `research_kits/your_kit_name/__init__.py`
```python
"""Your Kit Name - Brief description."""

from .core import YourKitClass

__all__ = ["YourKitClass"]
```

### `research_kits/your_kit_name/cli.py`
```python
"""CLI for Your Kit Name."""

import argparse
import sys
from .core import YourKitClass


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Your Kit Description",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  your-kit-command arg1 arg2
  your-kit-command --option value
        """
    )
    parser.add_argument("arg1", help="First argument")
    parser.add_argument("--option", help="Optional parameter")
    
    args = parser.parse_args()
    
    # Your kit logic here
    kit = YourKitClass()
    kit.run(args.arg1, option=args.option)


if __name__ == "__main__":
    main()
```

### `research_kits/your_kit_name/core.py`
```python
"""Core functionality for Your Kit Name."""

class YourKitClass:
    """Main class for your kit."""
    
    def __init__(self):
        """Initialize the kit."""
        pass
    
    def run(self, arg1, option=None):
        """Run the main functionality."""
        # Your implementation here
        pass
```

## Step 3: Register Your Kit

Update `research_kits/cli.py`:

```python
def get_available_kits() -> Dict[str, Dict[str, Any]]:
    """Get information about available kits."""
    return {
        "hf-browser": {
            "description": "Browse Hugging Face datasets and local JSONL files",
            "main": hf_browser_main,
            "aliases": ["hfb", "hf-dataset-browser"]
        },
        # Add your kit here
        "your-kit-name": {
            "description": "Your kit description",
            "main": your_kit_main,  # Import this function
            "aliases": ["yk", "your-alias"]
        }
    }
```

Don't forget to import your kit's main function at the top of the file.

## Step 4: Add Entry Points

Update `setup.py` and `pyproject.toml`:

### `setup.py`
```python
entry_points={
    "console_scripts": [
        "research-kits=research_kits.cli:main",
        "hf-browser=research_kits.hf_dataset_browser.cli:main",
        "hfb=research_kits.hf_dataset_browser.cli:main",
        # Add your kit here
        "your-kit-command=research_kits.your_kit_name.cli:main",
        "yk=research_kits.your_kit_name.cli:main",
    ],
},
```

### `pyproject.toml`
```toml
[project.scripts]
research-kits = "research_kits.cli:main"
hf-browser = "research_kits.hf_dataset_browser.cli:main"
hfb = "research_kits.hf_dataset_browser.cli:main"
# Add your kit here
your-kit-command = "research_kits.your_kit_name.cli:main"
yk = "research_kits.your_kit_name.cli:main"
```

## Step 5: Update Documentation

1. Add your kit to the README.md under "Available Kits"
2. Add usage examples
3. Update the main CLI help text

## Step 6: Test Your Kit

```bash
# Install in development mode
pip install -e .

# Test the main CLI
research-kits your-kit-name --help

# Test direct command
your-kit-command --help
```

## Best Practices

1. **Follow naming conventions**: Use kebab-case for CLI commands, snake_case for Python modules
2. **Provide good help text**: Include examples and clear descriptions
3. **Handle errors gracefully**: Use appropriate exit codes and error messages
4. **Keep dependencies minimal**: Only add what's necessary to requirements.txt
5. **Write tests**: Consider adding tests for your kit's functionality
6. **Document your kit**: Update README.md with usage examples

## Example Kit Structure

```
research_kits/
├── __init__.py
├── cli.py
├── hf_dataset_browser/
│   ├── __init__.py
│   ├── cli.py
│   └── browser.py
└── your_kit_name/
    ├── __init__.py
    ├── cli.py
    └── core.py
```
