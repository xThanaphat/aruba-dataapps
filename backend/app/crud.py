
from sqlalchemy.orm import Session
from sqlalchemy import select, func, and_
from datetime import datetime
from .models import Transaction

def insert_transactions(db: Session, items: list[dict]):
    created = 0
    for r in items:
        tx = Transaction(**r)
        db.add(tx)
        created += 1
    db.commit()
    return created

def list_transactions(db: Session, account_no: str | None, start: datetime | None, end: datetime | None, limit: int, offset: int):
    conds = []
    if account_no:
        conds.append(Transaction.account_no == account_no)
    if start:
        conds.append(Transaction.created_at >= start)
    if end:
        conds.append(Transaction.created_at <= end)
    where = and_(*conds) if conds else True

    total = db.scalar(select(func.count()).select_from(Transaction).where(where)) or 0
    rows = db.execute(
        select(Transaction).where(where).order_by(Transaction.created_at.desc()).limit(limit).offset(offset)
    ).scalars().all()
    return total, rows

def aggregate(db: Session, group_by: str | None, start: datetime | None, end: datetime | None):
    from sqlalchemy import case
    conds = []
    if start:
        conds.append(Transaction.created_at >= start)
    if end:
        conds.append(Transaction.created_at <= end)
    where = and_(*conds) if conds else True

    from sqlalchemy import select, func
    group_col = {
        "category": Transaction.category,
        "channel": Transaction.channel,
        "currency": Transaction.currency,
        None: None
    }[group_by]

    if group_col is None:
        stmt = select(
            func.count().label("count"),
            func.sum(Transaction.amount).label("sum_amount"),
            func.avg(Transaction.amount).label("avg_amount")
        ).where(where)
    else:
        stmt = select(
            group_col.label("group"),
            func.count().label("count"),
            func.sum(Transaction.amount).label("sum_amount"),
            func.avg(Transaction.amount).label("avg_amount")
        ).where(where).group_by(group_col)

    res = db.execute(stmt).mappings().all()
    return [dict(r) for r in res]
