import sqlite3

conn = sqlite3.connect("tt_dashboard.db")

cursor = conn.cursor()

cursor.execute("""

CREATE TABLE IF NOT EXISTS tasks (

    id TEXT PRIMARY KEY,

    name TEXT,

    status TEXT,

    created_date TEXT,

    deadline_date TEXT,

    planned_start TEXT,

    planned_end TEXT,

    priority TEXT,

    estimated_hours REAL,

    comment TEXT

)

""")

conn.commit()

conn.close()

print("База создана")