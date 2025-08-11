
import os, io, csv
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from .database import get_db, engine
from .models import Base
from . import crud, schemas, s3
from .metrics import setup_metrics

app = FastAPI(title="Aruba Data App", version="0.2.0")

# DB init
Base.metadata.create_all(bind=engine)

# Metrics
setup_metrics(app)

@app.get("/health")
def health():
    return {"status": "ok", "env": os.getenv("ENV", "dev")}

@app.get("/transactions", response_model=schemas.PaginatedTransactions)
def list_transactions(
    account_no: str | None = None,
    start: datetime | None = None,
    end: datetime | None = None,
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    total, rows = crud.list_transactions(db, account_no, start, end, limit, offset)
    return {"total": total, "items": rows}

@app.get("/features/aggregate")
def features_aggregate(
    group_by: str | None = "category",
    start: datetime | None = None,
    end: datetime | None = None,
    db: Session = Depends(get_db),
):
    if group_by not in (None, "category", "channel", "currency"):
        raise HTTPException(400, "group_by must be one of: category, channel, currency")
    data = crud.aggregate(db, group_by, start, end)
    return {"group_by": group_by, "data": data}

@app.post("/ingest/batch")
async def ingest_batch(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV supported")
    content = (await file.read()).decode("utf-8")
    reader = csv.DictReader(io.StringIO(content))
    rows = []
    for r in reader:
        r["amount"] = float(r["amount"])
        r["created_at"] = datetime.fromisoformat(r["created_at"])
        rows.append(r)
    created = crud.insert_transactions(db, rows)
    return {"inserted": created}

@app.post("/ingest/s3")
def ingest_s3(req: schemas.S3PullRequest, db: Session = Depends(get_db)):
    rows = s3.read_csv_from_s3(req.key)
    payload = []
    for r in rows:
        r["amount"] = float(r["amount"])
        r["created_at"] = datetime.fromisoformat(r["created_at"])
        payload.append(r)
    created = crud.insert_transactions(db, payload)
    return {"inserted": created, "source": req.key}

@app.post("/models/score", response_model=list[schemas.ScoreResponse])
def score(transactions: list[schemas.ScoreRequest]):
    # Simple rule-based baseline to discuss future ML replacement
    out = []
    for t in transactions:
        score = 0.1
        reasons = []
        if t.amount < 0:
            score += 0.2; reasons.append("negative amount")
        if (t.category or '').lower() in {"shopping", "luxury"}:
            score += 0.3; reasons.append("spend category")
        if (t.channel or '').lower() in {"api"}:
            score += 0.1; reasons.append("api channel")
        score = min(score, 1.0)
        out.append({"txn_id": t.txn_id, "score": round(score, 2), "reasons": reasons})
    return out
