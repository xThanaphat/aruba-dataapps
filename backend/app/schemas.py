
from pydantic import BaseModel, Field
from datetime import datetime

class TransactionIn(BaseModel):
    txn_id: str
    account_no: str
    amount: float
    currency: str = "THB"
    category: str | None = None
    channel: str | None = None
    created_at: datetime

class TransactionOut(TransactionIn):
    id: int

    class Config:
        from_attributes = True

class PaginatedTransactions(BaseModel):
    total: int = Field(..., description="Total rows")
    items: list[TransactionOut]

class S3PullRequest(BaseModel):
    key: str

class ScoreRequest(BaseModel):
    txn_id: str
    amount: float
    channel: str | None = None
    category: str | None = None

class ScoreResponse(BaseModel):
    txn_id: str
    score: float
    reasons: list[str] = []
