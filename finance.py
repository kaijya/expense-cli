#!/usr/bin/env python3

import os
import sys
import importlib.util
from pathlib import Path
from src.modules.base import BaseModule
from src.core.console import console, clear_screen
from rich.panel import Panel
from rich.table import Table
from rich import box

def load_modules():
    modules = []
    modules_dir = Path(__file__).parent / "src" / "modules"

    for file in modules_dir.glob("*.py"):
        if file.name.startswith("_") or file.name == "base.py":
            continue

        module_name = file.stem
        spec = importlib.util.spec_from_file_location(module_name, file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if (isinstance(attr, type) and
                issubclass(attr, BaseModule) and
                attr is not BaseModule and
                attr.__module__ == module.__name__):
                modules.append(attr())

    return sorted(modules, key=lambda m: (m.priority, m.name))

def display_menu(modules):
    table = Table(show_header=False, box=box.ROUNDED, padding=(0, 1))
    table.add_column("Option", style="cyan bold", width=6)
    table.add_column("Name", style="green bold")
    table.add_column("Description", style="white")

    for i, module in enumerate(modules, 1):
        table.add_row(f"{i}.", module.name, module.description)

    table.add_row(f"{len(modules) + 1}.", "Exit", "Exit the application", style="dim")

    console.print()
    console.print(Panel(table, title="[bold cyan]Finance CLI Tool[/bold cyan]", border_style="cyan"))

def main():
    modules = load_modules()

    if not modules:
        console.print("[red]No modules found. Add modules to the 'modules' folder.[/red]")
        return

    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        command_map = {m.cli_command: m for m in modules}

        if command in command_map:
            command_map[command].run()
            return
        else:
            console.print(f"[red]Unknown command:[/red] [yellow]{sys.argv[1]}[/yellow]")
            console.print("\n[cyan]Available commands:[/cyan]")
            for m in modules:
                console.print(f"  [green]{m.cli_command}[/green] - {m.description}")
            return

    while True:
        clear_screen()
        display_menu(modules)

        try:
            choice = console.input("\n[cyan]Select an option:[/cyan] ").strip()

            if not choice.isdigit():
                console.print("[yellow]Invalid input. Please enter a number.[/yellow]")
                continue

            choice = int(choice)

            if choice == len(modules) + 1:
                clear_screen()
                console.print("[green]Goodbye![/green]")
                break
            elif 1 <= choice <= len(modules):
                clear_screen()
                modules[choice - 1].run()
                console.input("\n[dim]Press Enter to continue...[/dim]")
            else:
                console.print("[yellow]Invalid option. Please try again.[/yellow]")
        except KeyboardInterrupt:
            clear_screen()
            console.print("[green]Goodbye![/green]")
            break
        except Exception as e:
            console.print(f"[red]Error:[/red] {e}")

if __name__ == "__main__":
    main()
