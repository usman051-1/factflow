import sqlite3
import requests
import os
import uuid
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# Setup Directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "static/images")
os.makedirs(IMAGE_DIR, exist_ok=True)

def init_db():
    conn = sqlite3.connect('factflow.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT,
            title TEXT UNIQUE,
            excerpt TEXT,
            image_url TEXT,
            local_image TEXT,
            link TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def download_image(url):
    try:
        filename = f"{uuid.uuid4().hex}.jpg"
        path = os.path.join(IMAGE_DIR, filename)
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            with open(path, 'wb') as f:
                f.write(r.content)
            return f"/static/images/{filename}"
    except:
        return None
    return None
