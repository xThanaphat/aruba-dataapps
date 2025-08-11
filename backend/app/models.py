
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Numeric, DateTime

Base = declarative_base()

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    txn_id = Column(String(64), unique=True, nullable=False)
    account_no = Column(String(32), nullable=False, index=True)
    amount = Column(Numeric(12, 2), nullable=False)
    currency = Column(String(8), nullable=False, default="THB")
    category = Column(String(32))
    channel = Column(String(16))
    created_at = Column(DateTime, nullable=False, index=True)
