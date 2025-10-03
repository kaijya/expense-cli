from src.modules.base import BaseModule
from src.services.llm import parse_expense
from src.core.database import add_expense
from src.core.console import console
from rich.panel import Panel
from rich.table import Table
from rich import box

class ExpenseLogger(BaseModule):
    @property
    def name(self):
        return "Log Expense"

    @property
    def description(self):
        return "Log a new expense using natural language"

    @property
    def cli_command(self):
        return "log"

    @property
    def priority(self):
        return 1

    def run(self):
        console.print(Panel("[bold cyan]Log Expense[/bold cyan]", border_style="cyan"))
        console.print("[dim]Describe your expense in natural language[/dim]")
        console.print('[dim]Example: "Spent $45 on groceries at Whole Foods" or "Business lunch $120 paid with credit card"[/dim]')
        console.print()

        user_input = console.input("[cyan]Expense:[/cyan] ").strip()

        if not user_input:
            console.print("[yellow]No expense entered.[/yellow]")
            return

        try:
            console.print("\n[dim]Parsing expense...[/dim]")
            parsed = parse_expense(user_input)

            table = Table(show_header=False, box=box.ROUNDED, padding=(0, 1))
            table.add_column("Field", style="cyan bold")
            table.add_column("Value", style="white")

            table.add_row("Date", str(parsed.get('date')))
            table.add_row("Amount", f"[green]${parsed.get('amount')}[/green]")
            table.add_row("Category", parsed.get('category', 'N/A'))
            table.add_row("Description", parsed.get('description', 'N/A'))
            table.add_row("Payment Method", parsed.get('payment_method', 'N/A'))
            table.add_row("Vendor", parsed.get('vendor', 'N/A'))
            table.add_row("Business Expense", 'Yes' if parsed.get('business_expense') else 'No')

            console.print()
            console.print(Panel(table, title="[bold cyan]Parsed Expense[/bold cyan]", border_style="cyan"))

            confirm = console.input("\n[cyan]Save this expense? (y/n):[/cyan] ").strip().lower()

            if confirm == 'y':
                expense = add_expense(
                    date=parsed['date'],
                    amount=parsed['amount'],
                    category=parsed.get('category'),
                    description=parsed.get('description'),
                    payment_method=parsed.get('payment_method'),
                    vendor=parsed.get('vendor'),
                    business_expense=parsed.get('business_expense', False)
                )
                console.print(f"\n[green]✓ Expense saved successfully (ID: {expense.id})[/green]")
            else:
                console.print("\n[yellow]Expense not saved.[/yellow]")

        except Exception as e:
            console.print(f"\n[red]Error:[/red] {e}")
