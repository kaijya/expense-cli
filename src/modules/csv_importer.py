import csv
import os
import sys
from src.modules.base import BaseModule
from src.core.database import (
    add_expense,
    get_vendor_preference,
    save_vendor_preference,
    check_duplicate_expense,
)
from src.core.console import console
from rich.panel import Panel
from rich.table import Table
from rich import box
from src.services.llm import client
from datetime import datetime
import json


def parse_csv_line(csv_line):
    prompt = f"""Parse the following CSV transaction line into JSON format with these fields:
- date (YYYY-MM-DD format, extract from the CSV line - dates may be in formats like "DD MMM. YYYY" or "DD Mon YYYY". Convert to YYYY-MM-DD. Only use today's date {datetime.now().strftime('%Y-%m-%d')} if absolutely no date is found)
- amount (float, just the number, make negative amounts positive)
- category (string, ALWAYS infer the category based on vendor/description. Use proper capitalization. Common categories: Utilities, Internet, Telecom, Food, Groceries, Transport, Entertainment, Shopping, Dining, Subscriptions, Software, Cloud Services, Office Supplies, etc.)
- description (string, brief description of the expense)
- payment_method (string, e.g., cash, credit, debit, etc. if mentioned, otherwise null)
- vendor (string, extract ONLY the core brand/company name. Remove: locations (Toronto, NYC, etc.), legal suffixes (L.P., Inc., Ltd., Corp.), branch numbers, store numbers, extra descriptors. Examples: "BEANFIELD FIBRE 1 L.P. TORONTO" → "Beanfield", "AMAZON PRIME PMTS" → "Amazon", "STARBUCKS #1234 DOWNTOWN" → "Starbucks")
- business_expense (boolean, true if this is a business expense, false otherwise)

If this line appears to be a header, empty, or not a valid transaction, return {{"skip": true}}.

CSV Line: "{csv_line}"

IMPORTANT:
1. Extract the date from the CSV line (usually the first date column). Convert formats like "09 Aug. 2025" to "2025-08-09".
2. Always infer and provide a properly capitalized category.
3. Vendor names should be SHORT and CONSISTENT - just the core brand name with proper capitalization. Strip all locations, legal entities, store numbers, etc.

Return ONLY valid JSON, no additional text."""

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant that parses CSV transaction lines into structured JSON. Always return valid JSON only. If the line is a header or invalid, return {'skip': true}.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0,
    )

    result = response.choices[0].message.content.strip()

    if result.startswith("```json"):
        result = result[7:]
    if result.startswith("```"):
        result = result[3:]
    if result.endswith("```"):
        result = result[:-3:]

    result = result.strip()

    try:
        parsed = json.loads(result)

        if parsed.get("skip"):
            return None

        required_fields = ["date", "amount"]
        for field in required_fields:
            if field not in parsed:
                return None

        if not isinstance(parsed["amount"], (int, float)):
            return None

        if "business_expense" not in parsed:
            parsed["business_expense"] = False

        return parsed
    except json.JSONDecodeError:
        return None


class CSVImporter(BaseModule):
    @property
    def name(self):
        return "Import CSV"

    @property
    def description(self):
        return "Import transactions from a CSV file"

    @property
    def cli_command(self):
        return "import"

    @property
    def priority(self):
        return 2

    def run(self):
        console.print(
            Panel("[bold cyan]Import CSV Transactions[/bold cyan]", border_style="cyan")
        )

        if len(sys.argv) > 2:
            file_path = sys.argv[2]
        else:
            console.print("[dim]Enter the path to your CSV file[/dim]")
            console.print()
            file_path = console.input("[cyan]CSV file path:[/cyan] ").strip()

        if not file_path:
            console.print("[yellow]No file path entered.[/yellow]")
            return

        if not os.path.exists(file_path):
            console.print(f"[red]File not found:[/red] {file_path}")
            return

        try:
            with open(file_path, "r", encoding="utf-8") as csvfile:
                lines = csvfile.readlines()

            console.print(f"\n[dim]Found {len(lines)} lines in CSV file[/dim]")
            console.print("[dim]Processing transactions...[/dim]\n")

            imported_count = 0
            skipped_count = 0

            for i, line in enumerate(lines, 1):
                line = line.strip()

                if not line:
                    skipped_count += 1
                    continue

                console.print(
                    f"[dim]Line {i}/{len(lines)}:[/dim] {line[:80]}{'...' if len(line) > 80 else ''}"
                )

                try:
                    parsed = parse_csv_line(line)

                    if parsed is None:
                        console.print("[dim]Skipping (header/invalid/empty)[/dim]\n")
                        skipped_count += 1
                        continue

                    if check_duplicate_expense(
                        parsed.get("date"), parsed.get("vendor"), parsed.get("amount")
                    ):
                        console.print(
                            "[dim]Skipping (duplicate transaction already exists)[/dim]\n"
                        )
                        skipped_count += 1
                        continue

                    vendor = parsed.get("vendor")
                    pref = get_vendor_preference(vendor) if vendor else None

                    if pref:
                        if pref.get("business_expense") is not None:
                            parsed["business_expense"] = pref["business_expense"]
                        if pref.get("category"):
                            parsed["category"] = pref["category"]
                        if pref.get("payment_method"):
                            parsed["payment_method"] = pref["payment_method"]

                        expense = add_expense(
                            date=parsed["date"],
                            amount=parsed["amount"],
                            category=parsed.get("category"),
                            description=parsed.get("description"),
                            payment_method=parsed.get("payment_method"),
                            vendor=parsed.get("vendor"),
                            business_expense=parsed.get("business_expense", False),
                        )
                        console.print(
                            f"[dim]Auto-saved using preferences for {vendor} (ID: {expense.id})[/dim]\n"
                        )
                        imported_count += 1
                        continue

                    table = Table(show_header=False, box=box.ROUNDED, padding=(0, 1))
                    table.add_column("Field", style="cyan bold")
                    table.add_column("Value", style="white")

                    table.add_row("Date", str(parsed.get("date")))
                    table.add_row("Amount", f"[green]${parsed.get('amount')}[/green]")
                    table.add_row("Category", parsed.get("category") or "N/A")
                    table.add_row("Description", parsed.get("description") or "N/A")
                    table.add_row(
                        "Payment Method", parsed.get("payment_method") or "N/A"
                    )
                    table.add_row("Vendor", parsed.get("vendor") or "N/A")
                    table.add_row(
                        "Business Expense",
                        "Yes" if parsed.get("business_expense") else "No",
                    )

                    console.print(
                        Panel(
                            table,
                            title="[bold cyan]Parsed Transaction[/bold cyan]",
                            border_style="cyan",
                        )
                    )

                    action = (
                        console.input(
                            "\n[cyan]Action? (s=save, b=flip business, i=skip, add 'r' to remember):[/cyan] "
                        )
                        .strip()
                        .lower()
                    )

                    remember = action.endswith("r")
                    if remember:
                        action = action[:-1]

                    if action == "s":
                        expense = add_expense(
                            date=parsed["date"],
                            amount=parsed["amount"],
                            category=parsed.get("category"),
                            description=parsed.get("description"),
                            payment_method=parsed.get("payment_method"),
                            vendor=parsed.get("vendor"),
                            business_expense=parsed.get("business_expense", False),
                        )
                        if remember and vendor:
                            save_vendor_preference(
                                vendor=vendor,
                                business_expense=parsed.get("business_expense"),
                                category=parsed.get("category"),
                                payment_method=parsed.get("payment_method"),
                            )
                            console.print(
                                f"[green]✓ Transaction saved and preferences remembered (ID: {expense.id})[/green]\n"
                            )
                        else:
                            console.print(
                                f"[green]✓ Transaction saved (ID: {expense.id})[/green]\n"
                            )
                        imported_count += 1
                    elif action == "b":
                        parsed["business_expense"] = not parsed.get(
                            "business_expense", False
                        )
                        expense = add_expense(
                            date=parsed["date"],
                            amount=parsed["amount"],
                            category=parsed.get("category"),
                            description=parsed.get("description"),
                            payment_method=parsed.get("payment_method"),
                            vendor=parsed.get("vendor"),
                            business_expense=parsed["business_expense"],
                        )
                        if remember and vendor:
                            save_vendor_preference(
                                vendor=vendor,
                                business_expense=parsed["business_expense"],
                                category=parsed.get("category"),
                                payment_method=parsed.get("payment_method"),
                            )
                            console.print(
                                f"[green]✓ Transaction saved with business={parsed['business_expense']} and preferences remembered (ID: {expense.id})[/green]\n"
                            )
                        else:
                            console.print(
                                f"[green]✓ Transaction saved with business={parsed['business_expense']} (ID: {expense.id})[/green]\n"
                            )
                        imported_count += 1
                    elif action == "i":
                        if remember and vendor:
                            save_vendor_preference(
                                vendor=vendor, business_expense=False
                            )
                            console.print(
                                "[yellow]Skipped and remembered to skip this vendor[/yellow]\n"
                            )
                        else:
                            console.print("[yellow]Skipped[/yellow]\n")
                        skipped_count += 1
                    else:
                        console.print("[yellow]Invalid action, skipping[/yellow]\n")
                        skipped_count += 1

                except Exception as e:
                    console.print(f"[red]Error processing line:[/red] {e}\n")
                    skipped_count += 1
                    continue

            console.print(f"\n[bold green]Import complete![/bold green]")
            console.print(f"[green]Imported:[/green] {imported_count}")
            console.print(f"[yellow]Skipped:[/yellow] {skipped_count}")

        except Exception as e:
            console.print(f"\n[red]Error:[/red] {e}")
