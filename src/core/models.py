from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class Expense(Base):
    __tablename__ = 'expenses'

    id = Column(Integer, primary_key=True)
    date = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    category = Column(String)
    description = Column(String)
    payment_method = Column(String)
    vendor = Column(String)
    business_expense = Column(Boolean, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date,
            'amount': self.amount,
            'category': self.category,
            'description': self.description,
            'payment_method': self.payment_method,
            'vendor': self.vendor,
            'business_expense': self.business_expense,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class VendorPreference(Base):
    __tablename__ = 'vendor_preferences'

    id = Column(Integer, primary_key=True)
    vendor = Column(String, unique=True, nullable=False)
    business_expense = Column(Boolean)
    category = Column(String)
    payment_method = Column(String)
    created_at = Column(DateTime, nullable=False, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'vendor': self.vendor,
            'business_expense': self.business_expense,
            'category': self.category,
            'payment_method': self.payment_method,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
