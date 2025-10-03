import csv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.core.models import Base, Expense

DATABASE_URL = "sqlite:///expenses.db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def get_session():
    return SessionLocal()

def add_expense(date, amount, category=None, description=None, payment_method=None, vendor=None, business_expense=False):
    session = get_session()
    try:
        expense = Expense(
            date=date,
            amount=amount,
            category=category,
            description=description,
            payment_method=payment_method,
            vendor=vendor,
            business_expense=business_expense
        )
        session.add(expense)
        session.commit()
        session.refresh(expense)
        return expense
    finally:
        session.close()

def get_all_expenses():
    session = get_session()
    try:
        expenses = session.query(Expense).order_by(Expense.date.desc()).all()
        return [expense.to_dict() for expense in expenses]
    finally:
        session.close()

def export_to_csv(filename="expenses.csv"):
    expenses = get_all_expenses()
    if not expenses:
        return False

    with open(filename, 'w', newline='') as csvfile:
        fieldnames = ['id', 'date', 'amount', 'category', 'description', 'payment_method', 'vendor', 'business_expense', 'created_at']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(expenses)
    return True
