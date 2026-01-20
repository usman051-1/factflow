import sqlite3

def init_db():
    conn = sqlite3.connect('factflow.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT,
            title TEXT UNIQUE,
            excerpt TEXT,
            image_url TEXT,      -- The original web link
            local_image TEXT,     -- Path to the file on your VPS
            time TEXT,
            link TEXT,
            priority INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()
