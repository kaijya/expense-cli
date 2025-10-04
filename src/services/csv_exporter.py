from src.core.database import export_to_csv, get_all_expenses
from src.core.console import console
from rich.panel import Panel

class CsvExporter:
    def run(self):
        console.print(Panel("[bold cyan]Export to CSV[/bold cyan]", border_style="cyan"))

        filename = console.input("\n[cyan]Filename (default: expenses.csv):[/cyan] ").strip()
        if not filename:
            filename = "expenses.csv"

        if not filename.endswith('.csv'):
            filename += '.csv'

        try:
            console.print(f"\n[dim]Exporting to {filename}...[/dim]")
            expenses = get_all_expenses()
            success = export_to_csv(expenses, filename)

            if success:
                console.print(f"\n[green]✓ Expenses exported successfully to {filename}[/green]")
            else:
                console.print("\n[yellow]No expenses to export.[/yellow]")
        except Exception as e:
            console.print(f"\n[red]Error:[/red] {e}")
