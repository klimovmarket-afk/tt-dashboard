import pandas as pd
import sqlite3
import os
import glob

# =====================================
# Поиск Excel файлов
# =====================================

all_files = glob.glob("exports/*.xlsx")

# =====================================
# Исключаем временные файлы Excel
# =====================================

files = [
    f for f in all_files
    if not os.path.basename(f).startswith("~$")
]

# =====================================
# Проверка наличия файлов
# =====================================

if not files:
    print("Нет Excel файлов для загрузки")
    exit()

# =====================================
# Берем самый новый файл
# =====================================

latest_file = max(
    files,
    key=os.path.getctime
)

print(f"Загружается файл: {latest_file}")

# =====================================
# Чтение Excel
# =====================================

df = pd.read_excel(latest_file)

# Убираем пробелы из названий колонок
df.columns = df.columns.str.strip()

# =====================================
# Проверка колонок
# =====================================

print("Колонки Excel:")
print(df.columns.tolist())

# =====================================
# Подключение к SQLite
# =====================================

conn = sqlite3.connect("tt_dashboard.db")
cursor = conn.cursor()

# =====================================
# Синхронизация
# =====================================

for _, row in df.iterrows():
    # ID задачи из 1С
    task_id = str(row["Номер задачи"])

    # Проверяем существование задачи
    cursor.execute(
        "SELECT id FROM tasks WHERE id = ?",
        (task_id,)
    )
    existing = cursor.fetchone()

    # =================================
    # UPDATE
    # =================================
    if existing:
        cursor.execute("""
        UPDATE tasks
        SET
            name = ?,
            status = ?,
            created_date = ?,
            deadline_date = ?
        WHERE id = ?
        """, (
            row["Наименование"],
            row["Статус"],
            str(row["Дата создания"]),
            str(row["Срок исполнения"]),
            task_id
        ))

    # =================================
    # INSERT
    # =================================
    else:
        cursor.execute("""
        INSERT INTO tasks (
            id,
            name,
            status,
            created_date,
            deadline_date
        )
        VALUES (?, ?, ?, ?, ?)
        """, (
            task_id,
            row["Наименование"],
            row["Статус"],
            str(row["Дата создания"]),
            str(row["Срок исполнения"])
        ))

# =====================================
# Сохранение
# =====================================

conn.commit()
conn.close()

print("Синхронизация завершена")