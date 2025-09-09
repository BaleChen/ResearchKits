"""Main CLI for ResearchKits - handles multiple research tools."""

import argparse
import sys
from typing import Dict, Any

from .hf_dataset_browser.cli import main as hf_browser_main


def get_available_kits() -> Dict[str, Dict[str, Any]]:
    """Get information about available kits."""
    return {
        "hf-browser": {
            "description": "Browse Hugging Face datasets and local JSONL files",
            "main": hf_browser_main,
            "aliases": ["hfb", "hf-dataset-browser"]
        }
    }


def main():
    """Main entry point for ResearchKits CLI."""
    kits = get_available_kits()
    
    parser = argparse.ArgumentParser(
        description="ResearchKits - A collection of research tools and utilities",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Available kits:
{chr(10).join(f"  {name:<15} - {info['description']}" for name, info in kits.items())}

Examples:
  research-kits hf-browser squad
  research-kits hfb ./data.jsonl
        """
    )
    
    parser.add_argument("kit", nargs="?", help="Kit to run")
    parser.add_argument("args", nargs="*", help="Arguments to pass to the kit")
    
    args = parser.parse_args()
    
    if not args.kit:
        parser.print_help()
        return
    
    # Find the kit (including aliases)
    kit_func = None
    for kit_name, kit_info in kits.items():
        if args.kit in [kit_name] + kit_info.get("aliases", []):
            kit_func = kit_info["main"]
            break
    
    if not kit_func:
        print(f"Unknown kit: {args.kit}")
        print(f"Available kits: {', '.join(kits.keys())}")
        sys.exit(1)
    
    # Set up sys.argv for the kit
    original_argv = sys.argv[:]
    sys.argv = [original_argv[0]] + args.args
    
    try:
        kit_func()
    finally:
        sys.argv = original_argv


if __name__ == "__main__":
    main()
