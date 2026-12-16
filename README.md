# Library Loans API

This is a library database with a FastAPI service. It stores books, copies of books, members and loans, and has 10000 seeded loans.

## Run it

pip install -r requirements.txt
python seed.py
uvicorn main:app --reload
python check.py (prints the query plans, timing and double lending test)

## Tables

books (id, title, author)
copies (id, book_id)
members (id, name, email)
loans (id, member_id, copy_id, borrowed_at, due_date, returned_at)

A book has many copies and a loan is one member borrowing one copy. returned_at is NULL while the copy is still out.

## Endpoints

GET /books
GET /members
GET /members/{member_id}/loans
POST /loans
PUT /loans/{loan_id}/return

## Seeding

seed.py uses random.seed(42) and executemany() to insert 100 books, 1000 copies, 500 members and 10000 loans. Each copy gets 10 loans one after another and only the last can still be out so no copy has two active loans.

## Double lending

A unique index in the database blocks it:

CREATE UNIQUE INDEX unique_active_loan ON loans(copy_id) WHERE returned_at IS NULL;

I used the database instead of Python code because every insert has to go through it so it can't be bypassed or beaten by two requests at the same time. check.py tests that a second active loan is rejected and that a copy can be borrowed again after it is returned.

## Query plan before the index

```
SCAN loans USING INDEX unique_active_loan
SEARCH copies USING INTEGER PRIMARY KEY (rowid=?)
SEARCH books USING INTEGER PRIMARY KEY (rowid=?)
USE TEMP B-TREE FOR ORDER BY
```

## Query plan after the index

CREATE INDEX idx_loans_member_active_date ON loans(member_id, returned_at, borrowed_at DESC);

```
SEARCH loans USING INDEX idx_loans_member_active_date (member_id=? AND returned_at=?)
SEARCH copies USING INTEGER PRIMARY KEY (rowid=?)
SEARCH books USING INTEGER PRIMARY KEY (rowid=?)
```

The index finds one member's active loans directly and returns them already in date order so the sort step is gone.

## Performance

Measured with time.perf_counter() on 10000 loans. Target was under 200 ms.

Before index: 0.22 ms average.
After index: 0.03 ms average.