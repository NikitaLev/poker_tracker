import sqlite3
import os

db_path = os.path.join('app', 'poker.db')

if not os.path.exists(db_path):
    print("База не найдена.")
    exit()

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # 1. Добавляем колонку
    cursor.execute("ALTER TABLE tournament ADD COLUMN total_spent FLOAT DEFAULT 0.0")
    print("Колонка total_spent добавлена.")

    # 2. Заполняем её данными для старых турниров (бай-ин * (1 + ре-энтри))
    # Это спасет старые записи от обнуления
    cursor.execute("UPDATE tournament SET total_spent = buyin * (1 + reentries) WHERE total_spent = 0")
    
    conn.commit()
    print("Старые данные успешно перенесены в новое поле.")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("Колонка уже существует, пропускаем.")
    else:
        print(f"Ошибка: {e}")
finally:
    conn.close()