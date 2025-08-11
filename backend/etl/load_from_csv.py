
import sys, csv
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from app.models import Base, Transaction
import os

DB_USER = os.getenv("POSTGRES_USER", "bankuser")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "bankpass")
DB_NAME = os.getenv("POSTGRES_DB", "bankdb")
DB_HOST = os.getenv("POSTGRES_HOST", "db")
DB_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

def load_csv(path: str):
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    Base.metadata.create_all(bind=engine)
    with Session(engine) as session:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = 0
            for r in reader:
                tx = Transaction(
                    txn_id=r["txn_id"],
                    account_no=r["account_no"],
                    amount=float(r["amount"]),
                    currency=r.get("currency") or "THB",
                    category=r.get("category"),
                    channel=r.get("channel"),
                    created_at=datetime.fromisoformat(r["created_at"]),
                )
                session.add(tx); rows += 1
            session.commit()
            print(f"Inserted {rows} rows from {path}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python etl/load_from_csv.py data/transactions_sample.csv")
        sys.exit(1)
    load_csv(sys.argv[1])
