import csv
import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.core.models import Base, Expense, VendorPreference

DB_PATH = Path(__file__).parent.parent.parent / "expenses.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"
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

def check_duplicate_expense(date, vendor, amount):
    session = get_session()
    try:
        exists = session.query(Expense).filter(
            Expense.date == date,
            Expense.vendor == vendor,
            Expense.amount == amount
        ).first()
        return exists is not None
    finally:
        session.close()

def export_to_csv(expenses_data, filename="expenses.csv"):
    if not expenses_data:
        return False

    with open(filename, 'w', newline='') as csvfile:
        fieldnames = ['id', 'date', 'amount', 'category', 'description', 'payment_method', 'vendor', 'business_expense', 'created_at']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(expenses_data)
    return True

def get_vendor_preference(vendor):
    if not vendor:
        return None
    session = get_session()
    try:
        pref = session.query(VendorPreference).filter(VendorPreference.vendor == vendor).first()
        return pref.to_dict() if pref else None
    finally:
        session.close()

def save_vendor_preference(vendor, business_expense=None, category=None, payment_method=None):
    if not vendor:
        return None
    session = get_session()
    try:
        pref = session.query(VendorPreference).filter(VendorPreference.vendor == vendor).first()
        if pref:
            if business_expense is not None:
                pref.business_expense = business_expense
            if category is not None:
                pref.category = category
            if payment_method is not None:
                pref.payment_method = payment_method
        else:
            pref = VendorPreference(
                vendor=vendor,
                business_expense=business_expense,
                category=category,
                payment_method=payment_method
            )
            session.add(pref)
        session.commit()
        session.refresh(pref)
        return pref.to_dict()
    finally:
        session.close()
