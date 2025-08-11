
CREATE TABLE IF NOT EXISTS transactions (
    id SERIAL PRIMARY KEY,
    txn_id VARCHAR(64) UNIQUE NOT NULL,
    account_no VARCHAR(32) NOT NULL,
    amount NUMERIC(12,2) NOT NULL,
    currency VARCHAR(8) NOT NULL DEFAULT 'THB',
    category VARCHAR(32),
    channel VARCHAR(16),
    created_at TIMESTAMP NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_txn_account ON transactions(account_no);
CREATE INDEX IF NOT EXISTS idx_txn_created ON transactions(created_at);
