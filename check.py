import time
from database import get_connection

QUERY = """
SELECT loans.id, books.title, loans.borrowed_at, loans.due_date
FROM loans
JOIN copies ON loans.copy_id = copies.id
JOIN books ON copies.book_id = books.id
WHERE loans.member_id = ?
AND loans.returned_at IS NULL
ORDER BY loans.borrowed_at DESC
"""

conn = get_connection()
conn.execute("DROP INDEX IF EXISTS idx_loans_member_active_date")
conn.commit()

def show_plan(label):
    print(f"\n *** Query plan {label}")
    for row in conn.execute("EXPLAIN QUERY PLAN " + QUERY, (1,)):
        print(row[3])

def measure(label):
    times = []
    for _ in range(20):
        start = time.perf_counter()
        conn.execute(QUERY, (1,)).fetchall()
        times.append((time.perf_counter() - start) * 1000)
    print(f"{label}: average {sum(times)/len(times):.2f} ms, worst {max(times):.2f} ms")

show_plan("BEFORE index")
measure("Time BEFORE index")

conn.execute("""CREATE INDEX idx_loans_member_active_date
                ON loans(member_id, returned_at, borrowed_at DESC)""")
conn.commit()

show_plan("AFTER index")
measure("Time AFTER index")

# --- Double lending test 
print("\n *** Double lending")
copy_id = conn.execute("SELECT copy_id FROM loans WHERE returned_at IS NULL LIMIT 1").fetchone()[0]
try:
    conn.execute("INSERT INTO loans (member_id, copy_id, borrowed_at, due_date) VALUES (1, ?, '2026-12-15', '2026-12-29')", (copy_id,))
    print("PROBLEM: second active loan was allowed")
except Exception as e:
    print("Rejected as expected:", e)
conn.rollback()

# return it, then borrow it again (should work)
conn.execute("UPDATE loans SET returned_at = '2026-12-15' WHERE copy_id = ? AND returned_at IS NULL", (copy_id,))
conn.execute("INSERT INTO loans (member_id, copy_id, borrowed_at, due_date) VALUES (1, ?, '2026-12-15', '2026-12-29')", (copy_id,))
print("Borrowing again after return: allowed")
conn.rollback()  # undo so the data stays untouched
conn.close()