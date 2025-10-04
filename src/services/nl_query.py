from src.core.database import get_session
from src.core.models import Expense
from src.core.console import console, clear_screen
from src.services.llm import parse_query
from rich.panel import Panel
from sqlalchemy import or_, func

class NaturalLanguageQuery:
    def run(self):
        console.print("\n[bold cyan]Natural Language Query[/bold cyan]")
        console.print("\n[dim]Examples:[/dim]")
        console.print("  - Get all business expenses")
        console.print("  - Show Uber payments")
        console.print("  - Add up all business expenses")
        console.print("  - How many food expenses")
        console.print("  - Average amount for Uber")
        console.print("  - Update all Starbucks to business expenses\n")

        query_text = console.input("[cyan]Enter your query:[/cyan] ").strip()

        if not query_text:
            console.print("[yellow]No query entered.[/yellow]")
            return

        try:
            console.print("\n[dim]Parsing query...[/dim]")
            parsed = parse_query(query_text)

            if parsed['action'] == 'query':
                self._execute_query(parsed)
            elif parsed['action'] == 'update':
                self._execute_update(parsed)
            elif parsed['action'] == 'delete':
                self._execute_delete(parsed)
            elif parsed['action'] == 'aggregate':
                self._execute_aggregate(parsed)

        except Exception as e:
            console.print(f"\n[red]Error: {str(e)}[/red]")
            console.input("\n[dim]Press Enter to continue...[/dim]")

    def _build_query(self, session, filters):
        query = session.query(Expense)

        for field, filter_spec in filters.items():
            operator = filter_spec.get('operator')
            value = filter_spec.get('value')

            if field == 'business_expense':
                if operator == 'equals':
                    query = query.filter(Expense.business_expense == value)
            elif field == 'amount':
                if operator == 'equals':
                    query = query.filter(Expense.amount == value)
                elif operator == 'greater_than':
                    query = query.filter(Expense.amount > value)
                elif operator == 'less_than':
                    query = query.filter(Expense.amount < value)
                elif operator == 'between' and isinstance(value, list) and len(value) == 2:
                    query = query.filter(Expense.amount.between(value[0], value[1]))
            elif field == 'date':
                if operator == 'equals':
                    query = query.filter(Expense.date == value)
                elif operator == 'greater_than':
                    query = query.filter(Expense.date > value)
                elif operator == 'less_than':
                    query = query.filter(Expense.date < value)
                elif operator == 'between' and isinstance(value, list) and len(value) == 2:
                    query = query.filter(Expense.date.between(value[0], value[1]))
            elif field in ['category', 'description', 'payment_method', 'vendor']:
                column = getattr(Expense, field)
                if operator == 'equals':
                    query = query.filter(func.lower(func.replace(column, ' ', '')) == value.lower().replace(' ', ''))
                elif operator == 'contains':
                    query = query.filter(func.lower(func.replace(column, ' ', '')).like(f'%{value.lower().replace(" ", "")}%'))

        return query.order_by(Expense.date.desc()).all()

    def _execute_query(self, parsed):
        from src.modules.db_manager import DbManager
        filters = parsed.get('filters', {})
        title = parsed.get('title', 'Query Results')

        def query_func(session):
            return self._build_query(session, filters)

        DbManager.browse_expenses(query_func=query_func, title=title)

    def _execute_update(self, parsed):
        filters = parsed.get('filters', {})
        updates = parsed.get('updates', {})
        title = parsed.get('title', 'Update Expenses')

        session = get_session()
        try:
            expenses = self._build_query(session, filters)

            if not expenses:
                console.print("\n[yellow]No expenses found matching the criteria.[/yellow]")
                console.input("\n[dim]Press Enter to continue...[/dim]")
                return

            console.print(f"\n[yellow]Found {len(expenses)} expense(s) to update:[/yellow]")
            for expense in expenses[:5]:
                console.print(f"  - {expense.date}: {expense.description or 'N/A'} (${expense.amount})")
            if len(expenses) > 5:
                console.print(f"  ... and {len(expenses) - 5} more")

            console.print(f"\n[yellow]Updates to apply:[/yellow]")
            for field, value in updates.items():
                console.print(f"  - Set {field} = {value}")

            confirm = console.input("\n[cyan]Confirm update? (y/n):[/cyan] ").strip().lower()

            if confirm == 'y':
                for expense in expenses:
                    for field, value in updates.items():
                        if hasattr(expense, field):
                            setattr(expense, field, value)

                session.commit()
                console.print(f"\n[green]✓ Updated {len(expenses)} expense(s) successfully[/green]")
            else:
                console.print("\n[yellow]Update cancelled.[/yellow]")

            console.input("\n[dim]Press Enter to continue...[/dim]")

        finally:
            session.close()

    def _execute_delete(self, parsed):
        filters = parsed.get('filters', {})
        title = parsed.get('title', 'Delete Expenses')

        session = get_session()
        try:
            expenses = self._build_query(session, filters)

            if not expenses:
                console.print("\n[yellow]No expenses found matching the criteria.[/yellow]")
                console.input("\n[dim]Press Enter to continue...[/dim]")
                return

            console.print(f"\n[red]Found {len(expenses)} expense(s) to delete:[/red]")
            for expense in expenses[:5]:
                console.print(f"  - {expense.date}: {expense.description or 'N/A'} (${expense.amount})")
            if len(expenses) > 5:
                console.print(f"  ... and {len(expenses) - 5} more")

            confirm = console.input("\n[red]Confirm deletion? (y/n):[/red] ").strip().lower()

            if confirm == 'y':
                for expense in expenses:
                    session.delete(expense)

                session.commit()
                console.print(f"\n[green]✓ Deleted {len(expenses)} expense(s) successfully[/green]")
            else:
                console.print("\n[yellow]Deletion cancelled.[/yellow]")

            console.input("\n[dim]Press Enter to continue...[/dim]")

        finally:
            session.close()

    def _execute_aggregate(self, parsed):
        filters = parsed.get('filters', {})
        aggregation = parsed.get('aggregation', {})
        operation = aggregation.get('operation')
        field = aggregation.get('field')
        title = parsed.get('title', 'Aggregation Results')

        session = get_session()
        try:
            expenses = self._build_query(session, filters)

            if not expenses:
                console.print("\n[yellow]No expenses found matching the criteria.[/yellow]")
                console.input("\n[dim]Press Enter to continue...[/dim]")
                return

            if operation == 'count':
                result = len(expenses)
                console.print(f"\n[bold cyan]{title}[/bold cyan]")
                console.print(f"[green]Count: {result}[/green]")
            elif operation == 'sum' and field:
                total = sum(getattr(expense, field, 0) for expense in expenses)
                console.print(f"\n[bold cyan]{title}[/bold cyan]")
                if field == 'amount':
                    console.print(f"[green]Total: ${total:,.2f}[/green]")
                else:
                    console.print(f"[green]Sum: {total}[/green]")
            elif operation == 'average' and field:
                avg = sum(getattr(expense, field, 0) for expense in expenses) / len(expenses)
                console.print(f"\n[bold cyan]{title}[/bold cyan]")
                if field == 'amount':
                    console.print(f"[green]Average: ${avg:,.2f}[/green]")
                else:
                    console.print(f"[green]Average: {avg:.2f}[/green]")
            elif operation == 'min' and field:
                minimum = min(getattr(expense, field, 0) for expense in expenses)
                console.print(f"\n[bold cyan]{title}[/bold cyan]")
                if field == 'amount':
                    console.print(f"[green]Minimum: ${minimum:,.2f}[/green]")
                else:
                    console.print(f"[green]Minimum: {minimum}[/green]")
            elif operation == 'max' and field:
                maximum = max(getattr(expense, field, 0) for expense in expenses)
                console.print(f"\n[bold cyan]{title}[/bold cyan]")
                if field == 'amount':
                    console.print(f"[green]Maximum: ${maximum:,.2f}[/green]")
                else:
                    console.print(f"[green]Maximum: {maximum}[/green]")
            else:
                console.print("\n[red]Invalid aggregation operation or missing field.[/red]")

            console.print(f"[dim]Based on {len(expenses)} expense(s)[/dim]")
            console.input("\n[dim]Press Enter to continue...[/dim]")

        finally:
            session.close()
