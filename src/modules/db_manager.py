from src.modules.base import BaseModule
from src.core.database import get_session
from src.core.models import Expense
from src.core.console import console, clear_screen
from rich.panel import Panel
from rich.table import Table
from rich import box

class DbManager(BaseModule):
    @property
    def name(self):
        return "Manage Database"

    @property
    def description(self):
        return "Browse, edit, and delete expenses"

    @property
    def cli_command(self):
        return "manage"

    def run(self):
        while True:
            clear_screen()
            console.print(Panel("[bold cyan]Database Manager[/bold cyan]", border_style="cyan"))

            session = get_session()
            try:
                expenses = session.query(Expense).order_by(Expense.date.desc()).all()

                if not expenses:
                    console.print("\n[yellow]No expenses found.[/yellow]")
                    return

                self._display_expenses(expenses)

                console.print("\n[cyan]Options:[/cyan]")
                console.print("  [green]e <id>[/green] - Edit expense")
                console.print("  [red]d <id>[/red] - Delete expense")
                console.print("  [yellow]n[/yellow] - Next page")
                console.print("  [yellow]q[/yellow] - Quit")

                choice = console.input("\n[cyan]Enter choice:[/cyan] ").strip().lower()

                if choice == 'q':
                    break
                elif choice == 'n':
                    continue
                elif choice.startswith('e '):
                    expense_id = int(choice.split()[1])
                    self._edit_expense(session, expense_id)
                elif choice.startswith('d '):
                    expense_id = int(choice.split()[1])
                    self._delete_expense(session, expense_id)
                else:
                    console.print("[yellow]Invalid option.[/yellow]")
            finally:
                session.close()

    def _display_expenses(self, expenses):
        table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
        table.add_column("ID", style="dim", width=6)
        table.add_column("Date", style="cyan")
        table.add_column("Amount", style="green", justify="right")
        table.add_column("Category", style="yellow")
        table.add_column("Description", style="white")
        table.add_column("Payment", style="magenta")
        table.add_column("Vendor", style="magenta")
        table.add_column("Business", style="blue", width=8)

        for expense in expenses[:20]:
            table.add_row(
                str(expense.id),
                expense.date,
                f"${expense.amount:.2f}",
                expense.category or "N/A",
                (expense.description or "N/A")[:30],
                expense.payment_method or "N/A",
                expense.vendor or "N/A",
                "Yes" if expense.business_expense else "No"
            )

        console.print()
        console.print(table)

    def _edit_expense(self, session, expense_id):
        expense = session.query(Expense).filter(Expense.id == expense_id).first()

        if not expense:
            console.print(f"\n[red]Expense {expense_id} not found.[/red]")
            return

        console.print(f"\n[bold]Editing Expense {expense_id}[/bold]")
        console.print("[dim]Press Enter to keep current value[/dim]\n")

        date = console.input(f"[cyan]Date ({expense.date}):[/cyan] ").strip()
        amount = console.input(f"[cyan]Amount ({expense.amount}):[/cyan] ").strip()
        category = console.input(f"[cyan]Category ({expense.category}):[/cyan] ").strip()
        description = console.input(f"[cyan]Description ({expense.description}):[/cyan] ").strip()
        payment_method = console.input(f"[cyan]Payment Method ({expense.payment_method}):[/cyan] ").strip()
        vendor = console.input(f"[cyan]Vendor ({expense.vendor}):[/cyan] ").strip()
        business = console.input(f"[cyan]Business Expense ({expense.business_expense}) (y/n):[/cyan] ").strip().lower()

        if date:
            expense.date = date
        if amount:
            expense.amount = float(amount)
        if category:
            expense.category = category
        if description:
            expense.description = description
        if payment_method:
            expense.payment_method = payment_method
        if vendor:
            expense.vendor = vendor
        if business:
            expense.business_expense = business == 'y'

        session.commit()
        console.print(f"\n[green]✓ Expense {expense_id} updated successfully[/green]")
        clear_screen()

    def _delete_expense(self, session, expense_id):
        expense = session.query(Expense).filter(Expense.id == expense_id).first()

        if not expense:
            console.print(f"\n[red]Expense {expense_id} not found.[/red]")
            return

        console.print(f"\n[yellow]Delete expense {expense_id}: {expense.description} (${expense.amount})?[/yellow]")
        confirm = console.input("[cyan]Confirm (y/n):[/cyan] ").strip().lower()

        if confirm == 'y':
            session.delete(expense)
            session.commit()
            console.print(f"\n[green]✓ Expense {expense_id} deleted successfully[/green]")
        else:
            console.print("\n[yellow]Deletion cancelled.[/yellow]")

        clear_screen()
