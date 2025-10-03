from src.modules.base import BaseModule
from src.core.database import export_to_csv
from src.core.console import console
from rich.panel import Panel

class CsvExporter(BaseModule):
    @property
    def name(self):
        return "Export to CSV"

    @property
    def description(self):
        return "Export all expenses to a CSV file"

    @property
    def cli_command(self):
        return "export"

    def run(self):
        console.print(Panel("[bold cyan]Export to CSV[/bold cyan]", border_style="cyan"))

        filename = console.input("\n[cyan]Filename (default: expenses.csv):[/cyan] ").strip()
        if not filename:
            filename = "expenses.csv"

        if not filename.endswith('.csv'):
            filename += '.csv'

        try:
            console.print(f"\n[dim]Exporting to {filename}...[/dim]")
            success = export_to_csv(filename)

            if success:
                console.print(f"\n[green]✓ Expenses exported successfully to {filename}[/green]")
            else:
                console.print("\n[yellow]No expenses to export.[/yellow]")
        except Exception as e:
            console.print(f"\n[red]Error:[/red] {e}")
