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

    def run(self, query_func=None, title="Database Manager"):
        page = 0
        page_size = 20

        while True:
            clear_screen()
            console.print(Panel(f"[bold cyan]{title}[/bold cyan]", border_style="cyan"))

            session = get_session()
            try:
                if query_func:
                    all_expenses = query_func(session)
                else:
                    all_expenses = session.query(Expense).order_by(Expense.date.desc()).all()

                if not all_expenses:
                    console.print("\n[yellow]No expenses found.[/yellow]")
                    return

                start_idx = page * page_size
                end_idx = start_idx + page_size
                expenses_page = all_expenses[start_idx:end_idx]

                if not expenses_page and page > 0:
                    page = 0
                    continue

                self._display_expenses(expenses_page, page + 1, len(all_expenses))

                console.print("\n[cyan]Options:[/cyan]")
                console.print("  [green]e <id>[/green] - Edit expense")
                console.print("  [red]d <id>[/red] - Delete expense")
                if end_idx < len(all_expenses):
                    console.print("  [yellow]n[/yellow] - Next page")
                if page > 0:
                    console.print("  [yellow]p[/yellow] - Previous page")
                console.print("  [cyan]s[/cyan] - Search with natural language")
                console.print("  [cyan]x[/cyan] - Export current view to CSV")
                console.print("  [yellow]q[/yellow] - Quit")

                choice = console.input("\n[cyan]Enter choice:[/cyan] ").strip().lower()

                if choice == 'q':
                    break
                elif choice == 's':
                    session.close()
                    from src.services.nl_query import NaturalLanguageQuery
                    NaturalLanguageQuery().run()
                    return
                elif choice == 'x':
                    from src.core.database import export_to_csv
                    filename = console.input("\n[cyan]Filename (default: expenses.csv):[/cyan] ").strip()
                    if not filename:
                        filename = "expenses.csv"
                    if not filename.endswith('.csv'):
                        filename += '.csv'

                    try:
                        console.print(f"\n[dim]Exporting {len(all_expenses)} expense(s) to {filename}...[/dim]")
                        expenses_data = [expense.to_dict() for expense in all_expenses]
                        success = export_to_csv(expenses_data, filename)

                        if success:
                            console.print(f"\n[green]✓ Exported {len(all_expenses)} expense(s) to {filename}[/green]")
                        else:
                            console.print("\n[yellow]No expenses to export.[/yellow]")
                    except Exception as e:
                        console.print(f"\n[red]Error:[/red] {e}")

                    console.input("\n[dim]Press Enter to continue...[/dim]")
                elif choice == 'n' and end_idx < len(all_expenses):
                    page += 1
                elif choice == 'p' and page > 0:
                    page -= 1
                elif choice.startswith('e '):
                    expense_id = int(choice.split()[1])
                    self._edit_expense(session, expense_id)
                    page = 0
                elif choice.startswith('d '):
                    expense_id = int(choice.split()[1])
                    self._delete_expense(session, expense_id)
                    page = 0
                else:
                    console.print("[yellow]Invalid option.[/yellow]")
            finally:
                session.close()

    @staticmethod
    def browse_expenses(query_func=None, title="Browse Expenses"):
        manager = DbManager()
        manager.run(query_func=query_func, title=title)

    def _display_expenses(self, expenses, page=1, total_count=None):
        table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
        table.add_column("ID", style="dim", width=6)
        table.add_column("Date", style="cyan")
        table.add_column("Amount", style="green", justify="right")
        table.add_column("Category", style="yellow")
        table.add_column("Description", style="white")
        table.add_column("Payment", style="magenta")
        table.add_column("Vendor", style="magenta")
        table.add_column("Business", style="blue", width=8)

        for expense in expenses:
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

        if total_count:
            console.print(f"\n[dim]Showing {len(expenses)} of {total_count} expenses (Page {page})[/dim]")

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
