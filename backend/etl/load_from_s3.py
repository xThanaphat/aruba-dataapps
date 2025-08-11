
import os
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from app.models import Base, Transaction
from app.s3 import read_csv_from_s3
from datetime import datetime

DB_USER = os.getenv("POSTGRES_USER", "bankuser")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "bankpass")
DB_NAME = os.getenv("POSTGRES_DB", "bankdb")
DB_HOST = os.getenv("POSTGRES_HOST", "db")
DB_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

def load_s3(key: str):
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    Base.metadata.create_all(bind=engine)
    rows = read_csv_from_s3(key)
    with Session(engine) as session:
        inserted = 0
        for r in rows:
            tx = Transaction(
                txn_id=r["txn_id"],
                account_no=r["account_no"],
                amount=float(r["amount"]),
                currency=r.get("currency") or "THB",
                category=r.get("category"),
                channel=r.get("channel"),
                created_at=datetime.fromisoformat(r["created_at"]),
            )
            session.add(tx); inserted += 1
        session.commit()
        print(f"Inserted {inserted} rows from s3://{os.getenv('S3_BUCKET','raw')}/{key}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python etl/load_from_s3.py raw/transactions_sample.csv")
        sys.exit(1)
    load_s3(sys.argv[1])
