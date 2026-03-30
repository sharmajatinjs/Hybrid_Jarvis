import sqlite3
import config
import os

def init_db():
    # Make sure the folder exists before creating the file
    os.makedirs(os.path.dirname(config.DB_PATH), exist_ok=True)
    conn = sqlite3.connect(config.DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS interactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            role TEXT,
            content TEXT
        )
    ''')
    conn.commit()
    conn.close()
    print("[VAULT] Memory system online.")

def save_memory(role, content):
    conn = sqlite3.connect(config.DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO interactions (role, content) VALUES (?, ?)", (role, content))
    conn.commit()
    conn.close()

def get_recent_memory(limit=5):
    conn = sqlite3.connect(config.DB_PATH)
    cursor = conn.cursor()
    # Pura data nahi nikalna, sirf last 5 messages so it stays fast
    cursor.execute("SELECT role, content FROM interactions ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    # Return in correct order for the AI to read
    return [{"role": r[0], "content": r[1]} for r in reversed(rows)]