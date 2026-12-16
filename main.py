import sqlite3
from datetime import date, timedelta
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import get_connection

app = FastAPI()

class LoanIn(BaseModel):
    member_id: int
    copy_id: int

@app.get("/books")
def list_books():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM books").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.get("/members")
def list_members():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM members").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.get("/members/{member_id}/loans")
def member_loans(member_id: int):
    conn = get_connection()
    rows = conn.execute("""
        SELECT loans.id, books.title, loans.borrowed_at, loans.due_date
        FROM loans
        JOIN copies ON loans.copy_id = copies.id
        JOIN books ON copies.book_id = books.id
        WHERE loans.member_id = ?
        AND loans.returned_at IS NULL
        ORDER BY loans.borrowed_at DESC
    """, (member_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.post("/loans", status_code=201)
def create_loan(loan: LoanIn):
    today = date.today()
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO loans (member_id, copy_id, borrowed_at, due_date) VALUES (?, ?, ?, ?)",
            (loan.member_id, loan.copy_id, today.isoformat(),
             (today + timedelta(days=14)).isoformat()))
        conn.commit()
        return {"id": cur.lastrowid}
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Copy is already on loan, or member/copy does not exist")
    finally:
        conn.close()

@app.put("/loans/{loan_id}/return")
def return_loan(loan_id: int):
    conn = get_connection()
    cur = conn.execute(
        "UPDATE loans SET returned_at = ? WHERE id = ? AND returned_at IS NULL",
        (date.today().isoformat(), loan_id))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(404, "No active loan with that id")
    return {"returned": loan_id}