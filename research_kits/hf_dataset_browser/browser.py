"""HF Dataset Browser - Core browser functionality."""

import sys
import random
import tty
import termios
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.align import Align
from rich.prompt import Prompt
from rich import box

from datasets import load_dataset, Dataset, DatasetDict


@dataclass
class BrowserState:
    """State management for the dataset browser."""
    dataset: Optional[DatasetDict] = None
    current_split: Optional[str] = None
    current_subset: Optional[str] = None
    current_index: int = 0
    current_field: int = 0
    truncate: bool = True
    max_display_length: int = 200
    available_splits: List[str] = None
    available_subsets: List[str] = None
    field_names: List[str] = None
    field_truncation: Dict[str, bool] = None


class HFDatasetBrowser:
    """Main TUI application for browsing Hugging Face datasets."""
    
    def __init__(self):
        self.console = Console()
        self.state = BrowserState()
        self.state.field_truncation = {}
        self.running = True
        self.show_help = False
        
    def clear_screen(self):
        """Clear the terminal screen."""
        self.console.clear()
    
    def get_key(self):
        """Get a single key press from the user."""
        try:
            old_settings = termios.tcgetattr(sys.stdin)
            tty.setraw(sys.stdin.fileno())
            
            ch = sys.stdin.read(1)
            
            if ch == '\x1b':
                ch2 = sys.stdin.read(1)
                if ch2 == '[':
                    ch3 = sys.stdin.read(1)
                    if ch3 == 'A':
                        return 'up'
                    elif ch3 == 'B':
                        return 'down'
                    elif ch3 == 'C':
                        return 'right'
                    elif ch3 == 'D':
                        return 'left'
                    else:
                        return ch + ch2 + ch3
                else:
                    return ch + ch2
            else:
                return ch
        except:
            return None
        finally:
            try:
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
            except:
                pass
        
    def display_header(self):
        """Display the application header."""
        header = Text("🤗 Hugging Face Dataset Browser", style="bold blue")
        self.console.print(Align.center(header))
        self.console.print()
        
    def display_status_bar(self):
        """Display current status information."""
        if not self.state.dataset:
            return
            
        status_info = []
        if self.state.current_split:
            status_info.append(f"Split: {self.state.current_split}")
        if self.state.current_subset:
            status_info.append(f"Subset: {self.state.current_subset}")
        status_info.append(f"Index: {self.state.current_index}")
        if self.state.field_names:
            current_field_name = self.state.field_names[self.state.current_field]
            status_info.append(f"Field: {current_field_name}")
            field_truncated = self.state.field_truncation.get(current_field_name, self.state.truncate)
            status_info.append(f"Field Truncate: {'ON' if field_truncated else 'OFF'}")
        status_info.append(f"Global Truncate: {'ON' if self.state.truncate else 'OFF'}")
        
        status_text = " | ".join(status_info)
        self.console.print(Panel(status_text, title="Status", border_style="green"))
        
    def load_jsonl_file(self, file_path: str):
        """Load a local JSONL file."""
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                self.console.print(f"[red]File not found: {file_path}[/red]")
                return False
            
            self.console.print(f"[yellow]Loading JSONL file: {file_path}[/yellow]")
            
            data = []
            with open(file_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if line:
                        try:
                            data.append(json.loads(line))
                        except json.JSONDecodeError as e:
                            self.console.print(f"[yellow]Warning: Skipping invalid JSON on line {line_num}: {e}[/yellow]")
                            continue
            
            if not data:
                self.console.print(f"[red]No valid data found in {file_path}[/red]")
                return False
            
            dataset = Dataset.from_list(data)
            self.state.dataset = {"train": dataset}
            self.state.available_splits = ["train"]
            self.state.current_split = "train"
            
            if len(data) > 0:
                self.state.field_names = list(data[0].keys())
                for field_name in self.state.field_names:
                    if field_name not in self.state.field_truncation:
                        self.state.field_truncation[field_name] = self.state.truncate
            
            self.console.print(f"[green]✓ JSONL file loaded successfully![/green]")
            self.console.print(f"[green]Total samples: {len(data)}[/green]")
            self.console.print(f"[green]Fields: {', '.join(self.state.field_names)}[/green]")
            
            return True
            
        except Exception as e:
            self.console.print(f"[red]Error loading JSONL file: {str(e)}[/red]")
            return False
    
    def load_dataset(self, dataset_name: str, subset: Optional[str] = None, split: Optional[str] = None):
        """Load a Hugging Face dataset or local JSONL file."""
        if Path(dataset_name).exists() and dataset_name.endswith('.jsonl'):
            return self.load_jsonl_file(dataset_name)
        
        try:
            self.console.print(f"[yellow]Loading Hugging Face dataset: {dataset_name}[/yellow]")
            if subset:
                self.console.print(f"[yellow]Subset: {subset}[/yellow]")
            
            if subset:
                self.state.dataset = load_dataset(dataset_name, subset)
            else:
                self.state.dataset = load_dataset(dataset_name)
            
            if isinstance(self.state.dataset, DatasetDict):
                self.state.available_splits = list(self.state.dataset.keys())
                if split and split in self.state.available_splits:
                    self.state.current_split = split
                else:
                    self.state.current_split = self.state.available_splits[0]
            else:
                self.state.available_splits = ["train"]
                self.state.current_split = "train"
                self.state.dataset = {"train": self.state.dataset}
            
            current_dataset = self.state.dataset[self.state.current_split]
            if len(current_dataset) > 0:
                self.state.field_names = list(current_dataset[0].keys())
                for field_name in self.state.field_names:
                    if field_name not in self.state.field_truncation:
                        self.state.field_truncation[field_name] = self.state.truncate
            
            self.console.print(f"[green]✓ Dataset loaded successfully![/green]")
            self.console.print(f"[green]Splits available: {', '.join(self.state.available_splits)}[/green]")
            self.console.print(f"[green]Total samples in {self.state.current_split}: {len(current_dataset)}[/green]")
            
        except Exception as e:
            self.console.print(f"[red]Error loading dataset: {str(e)}[/red]")
            return False
        return True
    
    def get_current_sample(self) -> Optional[Dict[str, Any]]:
        """Get the current sample from the dataset."""
        if not self.state.dataset or not self.state.current_split:
            return None
        
        current_dataset = self.state.dataset[self.state.current_split]
        if self.state.current_index >= len(current_dataset):
            return None
        
        return current_dataset[self.state.current_index]
    
    def format_field_value(self, value: Any, field_name: str = None) -> str:
        """Format a field value for display with optimized handling for large text."""
        if value is None:
            return "[dim]None[/dim]"
        
        should_truncate = self.state.truncate
        if field_name and field_name in self.state.field_truncation:
            should_truncate = self.state.field_truncation[field_name]
        
        if isinstance(value, str):
            str_value = value
        elif isinstance(value, (list, dict)):
            str_value = str(value)
        else:
            str_value = str(value)
        
        if should_truncate and len(str_value) > self.state.max_display_length:
            if len(str_value) > 10000:
                first_part = str_value[:self.state.max_display_length // 2]
                last_part = str_value[-(self.state.max_display_length // 2):]
                str_value = f"{first_part}...{last_part}"
            else:
                str_value = str_value[:self.state.max_display_length] + "..."
        
        return str_value
    
    def display_sample(self):
        """Display the current sample."""
        sample = self.get_current_sample()
        if not sample:
            self.console.print("[red]No sample available[/red]")
            return
        
        if not self.state.field_names:
            self.console.print("[red]No field names available[/red]")
            return
        
        table = Table(title=f"Sample {self.state.current_index}", box=box.ROUNDED)
        table.add_column("Field", style="cyan", no_wrap=True)
        table.add_column("Value", style="white")
        
        for i, field_name in enumerate(self.state.field_names):
            value = sample.get(field_name, "N/A")
            formatted_value = self.format_field_value(value, field_name)
            
            if i == self.state.current_field:
                table.add_row(f"[bold yellow]→ {field_name}[/bold yellow]", formatted_value)
            else:
                table.add_row(field_name, formatted_value)
        
        self.console.print(table)
    
    def display_help(self):
        """Display help information."""
        help_text = """
[bold]Navigation:[/bold]
  ↑/↓ or j/k    - Navigate fields
  ←/→ or h/l    - Navigate samples
  g             - Go to specific index
  r             - Random sample
  t             - Toggle global truncation
  f             - Toggle field-specific truncation
  s             - Switch split
  u             - Switch subset (if available)
  q             - Quit
  ?             - Toggle this help

[bold]Display:[/bold]
  Current field is highlighted with →
  Truncated values show "..." at the end
  Use 't' to toggle global truncation
  Use 'f' to toggle truncation for current field only
  Large text fields are optimized for better performance
  Press any key to continue from help

[bold]Supported Formats:[/bold]
  • Hugging Face datasets (e.g., 'squad', 'imdb')
  • Local JSONL files (e.g., './data.jsonl')
  • Automatic format detection
        """
        
        self.console.print(Panel(help_text, title="Help", border_style="blue"))
    
    def go_to_index(self):
        """Navigate to a specific index."""
        if not self.state.dataset or not self.state.current_split:
            self.console.print("[red]No dataset loaded[/red]")
            return
        
        current_dataset = self.state.dataset[self.state.current_split]
        max_index = len(current_dataset) - 1
        
        try:
            index_input = Prompt.ask(
                f"Enter index (0-{max_index})",
                default=str(self.state.current_index)
            )
            index = int(index_input)
            
            if 0 <= index <= max_index:
                self.state.current_index = index
                self.state.current_field = 0
                self.console.print(f"[green]Navigated to index {index}[/green]")
            else:
                self.console.print(f"[red]Index must be between 0 and {max_index}[/red]")
        except ValueError:
            self.console.print("[red]Invalid index. Please enter a number.[/red]")
    
    def random_sample(self):
        """Navigate to a random sample."""
        if not self.state.dataset or not self.state.current_split:
            self.console.print("[red]No dataset loaded[/red]")
            return
        
        current_dataset = self.state.dataset[self.state.current_split]
        if len(current_dataset) == 0:
            self.console.print("[red]Dataset is empty[/red]")
            return
        
        random_index = random.randint(0, len(current_dataset) - 1)
        self.state.current_index = random_index
        self.state.current_field = 0
        self.console.print(f"[green]Random sample: index {random_index}[/green]")
    
    def switch_split(self):
        """Switch to a different split."""
        if not self.state.available_splits or len(self.state.available_splits) <= 1:
            self.console.print("[yellow]Only one split available[/yellow]")
            return
        
        self.console.print("Available splits:")
        for i, split in enumerate(self.state.available_splits):
            marker = "→" if split == self.state.current_split else " "
            self.console.print(f"  {marker} {i}: {split}")
        
        try:
            choice = Prompt.ask("Select split", choices=[str(i) for i in range(len(self.state.available_splits))])
            split_index = int(choice)
            new_split = self.state.available_splits[split_index]
            
            if new_split != self.state.current_split:
                self.state.current_split = new_split
                self.state.current_index = 0
                self.state.current_field = 0
                
                current_dataset = self.state.dataset[self.state.current_split]
                if len(current_dataset) > 0:
                    self.state.field_names = list(current_dataset[0].keys())
                    for field_name in self.state.field_names:
                        if field_name not in self.state.field_truncation:
                            self.state.field_truncation[field_name] = self.state.truncate
                
                self.console.print(f"[green]Switched to split: {new_split}[/green]")
                self.console.print(f"[green]Total samples: {len(current_dataset)}[/green]")
        except (ValueError, IndexError):
            self.console.print("[red]Invalid selection[/red]")
    
    def toggle_truncation(self):
        """Toggle global truncation on/off."""
        self.state.truncate = not self.state.truncate
        status = "ON" if self.state.truncate else "OFF"
        self.console.print(f"[green]Global truncation: {status}[/green]")
    
    def toggle_field_truncation(self):
        """Toggle truncation for the current field."""
        if not self.state.field_names:
            self.console.print("[red]No field names available[/red]")
            return
        
        current_field_name = self.state.field_names[self.state.current_field]
        current_state = self.state.field_truncation.get(current_field_name, self.state.truncate)
        new_state = not current_state
        self.state.field_truncation[current_field_name] = new_state
        
        status = "ON" if new_state else "OFF"
        self.console.print(f"[green]Field '{current_field_name}' truncation: {status}[/green]")
    
    def navigate_field(self, direction: int):
        """Navigate between fields."""
        if not self.state.field_names:
            return
        
        new_field = self.state.current_field + direction
        if 0 <= new_field < len(self.state.field_names):
            self.state.current_field = new_field
    
    def navigate_sample(self, direction: int):
        """Navigate between samples."""
        if not self.state.dataset or not self.state.current_split:
            return
        
        current_dataset = self.state.dataset[self.state.current_split]
        new_index = self.state.current_index + direction
        
        if 0 <= new_index < len(current_dataset):
            self.state.current_index = new_index
            self.state.current_field = 0
    
    def handle_input(self, key: str):
        """Handle user input."""
        if key is None:
            return
            
        key = key.lower()
        
        if key in ['q', 'quit', 'exit']:
            self.running = False
        elif key in ['?', 'help']:
            self.show_help = not self.show_help
        elif key in ['up', 'k']:
            self.navigate_field(-1)
        elif key in ['down', 'j']:
            self.navigate_field(1)
        elif key in ['left', 'h']:
            self.navigate_sample(-1)
        elif key in ['right', 'l']:
            self.navigate_sample(1)
        elif key == 'g':
            self.go_to_index()
        elif key == 'r':
            self.random_sample()
        elif key == 't':
            self.toggle_truncation()
        elif key == 'f':
            self.toggle_field_truncation()
        elif key == 's':
            self.switch_split()
        elif key == 'u':
            self.console.print("[yellow]Subset switching not implemented yet[/yellow]")
        else:
            self.console.print(f"[yellow]Unknown command: {key}[/yellow]")
    
    def run_interactive(self):
        """Run the interactive TUI."""
        while self.running:
            self.clear_screen()
            self.display_header()
            self.display_status_bar()
            
            if self.show_help:
                self.display_help()
            else:
                if self.state.dataset:
                    self.display_sample()
                else:
                    self.console.print("[red]No dataset loaded. Use --dataset to load one.[/red]")
            
            self.console.print()
            if self.show_help:
                self.console.print("[dim]Press any key to continue, 'q' to quit[/dim]")
            else:
                self.console.print("[dim]Press '?' for help, 'q' to quit[/dim]")
            
            try:
                key = self.get_key()
                self.handle_input(key)
            except KeyboardInterrupt:
                self.running = False
            except Exception as e:
                self.console.print(f"[red]Error: {str(e)}[/red]")
        
        self.console.print("[green]Goodbye![/green]")
