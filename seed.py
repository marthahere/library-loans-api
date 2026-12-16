import os
import random
from datetime import date, timedelta
from database import DB, get_connection, create_tables

random.seed(42)  # same data every time

# start fresh
if os.path.exists(DB):
    os.remove(DB)
create_tables()
conn = get_connection()

books = []
for i in range(1, 101):
    books.append((i, "Book " + str(i), "Author " + str(i % 30)))

copies = []
for i in range(1, 1001):
    copies.append((i, (i % 100) + 1))

members = []
for i in range(1, 501):
    members.append((i, "Member " + str(i), "member" + str(i) + "@example.com"))

# every copy gets 10 loans, one after the other
loans = []
for copy_id in range(1, 1001):
    for n in range(10):
        member_id = random.randint(1, 500)
        borrowed = date(2024, 1, 1) + timedelta(days=n * 30 + copy_id % 20)
        due = borrowed + timedelta(days=14)
        returned = borrowed + timedelta(days=random.randint(1, 14))
        returned_at = returned.isoformat()

        # only the last loan of a copy can still be out
        if n == 9 and random.random() < 0.5:
            returned_at = None

        loans.append((member_id, copy_id, borrowed.isoformat(), due.isoformat(), returned_at))

conn.executemany("INSERT INTO books VALUES (?, ?, ?)", books)
conn.executemany("INSERT INTO copies VALUES (?, ?)", copies)
conn.executemany("INSERT INTO members VALUES (?, ?, ?)", members)
conn.executemany(
    "INSERT INTO loans (member_id, copy_id, borrowed_at, due_date, returned_at) VALUES (?, ?, ?, ?, ?)",
    loans)
conn.commit()

print("loans:", conn.execute("SELECT COUNT(*) FROM loans").fetchone()[0])
conn.close()