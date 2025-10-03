# Finance CLI Tool

A natural language expense tracker powered by OpenAI. Log, manage, and export your expenses using simple descriptions.

## Features

- **Natural Language Input**: Describe expenses in plain English (e.g., "Spent $45 on groceries at Whole Foods")
- **AI-Powered Parsing**: Automatically extracts date, amount, category, vendor, and payment method
- **Database Management**: Browse, edit, and delete expenses
- **CSV Export**: Export all expenses to CSV format
- **Business Expense Tracking**: Tag and track business expenses separately

## Prerequisites

- pipx
- OpenAI API key

### Installing pipx

**macOS:**
```bash
brew install pipx
pipx ensurepath
```

**Linux:**
```bash
python3 -m pip install --user pipx
python3 -m pipx ensurepath
```

**Windows:**
```bash
python -m pip install --user pipx
python -m pipx ensurepath
```

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/kaijya/expense-cli
   cd expense-cli
   ```

2. **Set up environment variables**

   Create a `.env` file in the project root:
   ```bash
   echo "OPENAI_API_KEY=your-api-key-here" > .env
   ```

3. **Install with pipx**
   ```bash
   make setup
   ```

   Or manually:
   ```bash
   pipx install --editable .
   alembic upgrade head
   ```

## Usage

### Interactive Menu

Run the CLI tool:
```bash
finance
```

This launches an interactive menu where you can:
1. Log a new expense
2. Manage the database (browse, edit, delete)
3. Export expenses to CSV

### Command Line Interface

You can also use specific commands directly:

- **Log an expense**: `finance log`
- **Manage database**: `finance manage`
- **Export to CSV**: `finance export`

### Example Usage

```bash
$ finance log
Expense: Business lunch $120 paid with credit card at Chipotle
```

The AI will parse this into:
- Amount: $120
- Category: food
- Payment Method: credit
- Vendor: Chipotle
- Business Expense: Yes

## Database Management

The application uses SQLite with Alembic for migrations.

**Database commands:**
- Initialize/upgrade database: `make db-init` or `alembic upgrade head`
- Downgrade one version: `make db-downgrade` or `alembic downgrade -1`

The database file (`expenses.db`) is created in the project root.

## Development

### Reinstall after changes
```bash
make reinstall
```

### Uninstall
```bash
make uninstall
```

### Clean build artifacts
```bash
make clean
```

## Project Structure

```
.
├── src/
│   ├── core/          # Core functionality
│   │   ├── console.py    # UI utilities
│   │   ├── database.py   # Database operations
│   │   └── models.py     # SQLAlchemy models
│   ├── services/      # External services
│   │   └── llm.py        # OpenAI integration
│   └── modules/       # CLI modules
│       ├── base.py           # Base module class
│       ├── csv_exporter.py   # CSV export functionality
│       ├── db_manager.py     # Database management UI
│       └── expense_logger.py # Expense logging UI
├── alembic/           # Database migrations
├── finance.py         # Main entry point
├── pyproject.toml     # Project configuration
└── Makefile           # Convenience commands
```

## Requirements

- sqlalchemy >= 2.0.43
- alembic >= 1.16.5
- openai >= 2.1.0
- python-dotenv >= 1.1.1
- rich >= 14.1.0

## TODO

- [ ] CSV Import: Read CSV files and log expenses, prompt user for business expense classification when uncertain
- [ ] External Database Support: Add configuration for connecting to external databases (PostgreSQL, MySQL, etc.)
- [ ] Receipt OCR: Import photo receipts, extract data using vision AI, and automatically label/log expenses

## License

MIT
