# ResearchKits

A collection of research tools and utilities for AI research by Bale and LLMs. 

## Available Kits

### HF Dataset Browser
A fast, interactive terminal-based browser for Hugging Face datasets and local JSONL files.

**Features:**
- 🚀 Fast browsing with optimized text display
- 🎯 Per-field truncation control for large text fields
- 📊 Interactive navigation with keyboard shortcuts
- 🔍 Index-based search and random sampling
- 📁 Multiple formats - HF datasets and local JSONL files
- 🎨 Rich terminal UI with syntax highlighting

### More Coming Soon

## Installation

### From source (developer mode)
```bash
git clone <repository-url>
cd research-kits
pip install -e .
```

### From PyPI (when published)
```bash
pip install research-kits
```

## Quick Start

```bash
# Use the main CLI to see available kits
research-kits

# Browse a Hugging Face dataset
research-kits hf-browser squad
# or use the direct command
hf-browser squad

# Browse a local JSONL file
hf-browser ./data.jsonl
```

## Usage

### Main CLI
```bash
research-kits [kit] [kit-args...]
```

### HF Dataset Browser
```bash
hf-browser [dataset] [options]
# or
hfb [dataset] [options]

Options:
  --subset SUBSET    Dataset subset (if applicable)
  --split SPLIT      Dataset split to start with
  --index INDEX      Starting index (default: 0)
  -h, --help         Show help message
```

### Interactive Controls
- **Navigation**: `↑/↓` or `j/k` - Navigate fields, `←/→` or `h/l` - Navigate samples
- **Search**: `g` - Go to specific index, `r` - Random sample
- **Display**: `t` - Toggle global truncation, `f` - Toggle field truncation
- **Other**: `s` - Switch split, `?` - Help, `q` - Quit

## Examples

```bash
# Browse SQuAD dataset
hf-browser squad

# Browse IMDB test split starting at index 50
hf-browser imdb --split test --index 50

# Browse local JSONL file
hf-browser ./my_dataset.jsonl

# Browse GLUE SST-2 subset
hf-browser glue --subset sst2
```

## Adding New Kits

To add a new kit to ResearchKits:

1. Create a new directory under `research_kits/` (e.g., `research_kits/my_new_kit/`)
2. Add your kit's CLI module with a `main()` function
3. Update `research_kits/cli.py` to register your kit in `get_available_kits()`
4. Add entry points in `setup.py` and `pyproject.toml`

## Requirements

- Python 3.8+
- rich >= 13.0.0
- datasets >= 2.0.0

## License

MIT License