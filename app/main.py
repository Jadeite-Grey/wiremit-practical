import sqlite3
from contextlib import asynccontextmanager, closing
from decimal import Decimal
from pathlib import Path
from fastapi import Depends, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from app.database import database_path, get_db, open_connection
from app.fees import calculate_fee
from db.init_db import init_db

MIN_AMOUNT = Decimal("10")
MAX_AMOUNT = Decimal("1000")
VALID_STATUSES = {"PENDING", "PAID", "FAILED", "CANCELLED"}

@asynccontextmanager
async def lifespan(app):
    if not Path(database_path()).exists():
        init_db(database_path()).close()
    yield

app = FastAPI(title="Wiremit Transfers Service", lifespan=lifespan)

class TransferCreate(BaseModel):
    customerId: int
    recipientId: int
    amount: Decimal = Field(decimal_places=2)

def to_cents(value):
    return int((value * 100).to_integral_value())

def to_dollars(cents):
    return str((Decimal(cents) / 100).quantize(Decimal("0.01")))

def transfer_to_dict(row):
    return {
        "id": row["id"],
        "customerId": row["customer_id"],
        "recipientId": row["recipient_id"],
        "amount": to_dollars(row["amount_cents"]),
        "fee": to_dollars(row["fee_cents"]),
        "total": to_dollars(row["total_cents"]),
        "status": row["status"],
        "createdAt": row["created_at"],
    }

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):
    messages = []
    for error in exc.errors():
        field = ".".join(str(part) for part in error["loc"] if part != "body") or "body"
        messages.append(f"{field}: {error['msg']}")
    return JSONResponse(status_code=400, content={"detail": "; ".join(messages)})

@app.get("/health")
def health():
    try:
        with closing(open_connection()) as conn:
            conn.execute("SELECT 1")
    except sqlite3.Error:
        raise HTTPException(status_code=503, detail="database unreachable")
    return {"status": "ok"}

@app.post("/transfers", status_code=201)
def create_transfer(body: TransferCreate, conn: sqlite3.Connection = Depends(get_db)):
    amount = body.amount
    if not amount.is_finite() or not MIN_AMOUNT <= amount <= MAX_AMOUNT:
        raise HTTPException(status_code=400, detail="amount must be between 10 and 1000")
    customer = conn.execute("SELECT id FROM customers WHERE id = ?", (body.customerId,)).fetchone()
    if customer is None:
        raise HTTPException(status_code=400, detail=f"customer {body.customerId} does not exist")
    recipient = conn.execute(
        "SELECT id FROM recipients WHERE id = ? AND customer_id = ?",
        (body.recipientId, body.customerId),
    ).fetchone()
    if recipient is None:
        raise HTTPException(
            status_code=400,
            detail=f"recipient {body.recipientId} does not belong to customer {body.customerId}",
        )
    amount_cents = to_cents(amount)
    fee_cents = to_cents(calculate_fee(amount))
    cursor = conn.execute(
        "INSERT INTO transfers (customer_id, recipient_id, amount_cents, fee_cents, total_cents) VALUES (?, ?, ?, ?, ?)",
        (body.customerId, body.recipientId, amount_cents, fee_cents, amount_cents + fee_cents),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM transfers WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return transfer_to_dict(row)

@app.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: int, conn: sqlite3.Connection = Depends(get_db)):
    row = conn.execute("SELECT * FROM transfers WHERE id = ?", (transfer_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"transfer {transfer_id} not found")
    return transfer_to_dict(row)


@app.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int, conn: sqlite3.Connection = Depends(get_db)):
    cursor = conn.execute(
        "UPDATE transfers SET status = 'CANCELLED' WHERE id = ? AND status = 'PENDING'",
        (transfer_id,),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM transfers WHERE id = ?", (transfer_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"transfer {transfer_id} not found")
    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=409,
            detail=f"transfer {transfer_id} is {row['status']} and cannot be cancelled",
        )
    return transfer_to_dict(row)

@app.get("/customers/{customer_id}/transfers")
def list_customer_transfers(customer_id: int, status: str | None = None, conn: sqlite3.Connection = Depends(get_db)):
    customer = conn.execute("SELECT id FROM customers WHERE id = ?", (customer_id,)).fetchone()
    if customer is None:
        raise HTTPException(status_code=404, detail=f"customer {customer_id} not found")
    query = "SELECT * FROM transfers WHERE customer_id = ?"
    params = [customer_id]
    if status is not None:
        status = status.upper()
        if status not in VALID_STATUSES:
            raise HTTPException(
                status_code=400,
                detail=f"status must be one of {', '.join(sorted(VALID_STATUSES))}",
            )
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY created_at DESC, id DESC"
    rows = conn.execute(query, params).fetchall()
    return [transfer_to_dict(row) for row in rows]

