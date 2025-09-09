"""Command-line interface for HF Dataset Browser."""

import argparse
import sys
from .browser import HFDatasetBrowser


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Browse Hugging Face datasets or local JSONL files in the terminal",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Load a Hugging Face dataset
  hf-browser squad
  
  # Load a local JSONL file
  hf-browser ./my_data.jsonl
  
  # Load with specific split
  hf-browser imdb --split test
  
  # Load with subset
  hf-browser glue --subset sst2
        """
    )
    parser.add_argument("dataset", nargs="?", type=str, 
                       help="Dataset name (e.g., 'squad', 'imdb') or path to local JSONL file")
    parser.add_argument("--subset", type=str, help="Dataset subset (if applicable)")
    parser.add_argument("--split", type=str, help="Dataset split to start with (e.g., 'train', 'test')")
    parser.add_argument("--index", "-i", type=int, default=0, help="Starting index")
    
    args = parser.parse_args()
    
    browser = HFDatasetBrowser()
    
    # Load dataset if provided
    if args.dataset:
        if not browser.load_dataset(args.dataset, args.subset, args.split):
            sys.exit(1)
        browser.state.current_index = args.index
    else:
        print("No dataset specified. Use 'hf-browser --help' for usage information.")
        print("Example: hf-browser squad")
        sys.exit(1)
    
    # Run the interactive interface
    browser.run_interactive()


if __name__ == "__main__":
    main()
