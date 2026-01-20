import os
import sqlite3
import math
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

def get_db():
    conn = sqlite3.connect(os.path.join(BASE_DIR, 'factflow.db'), timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/")
async def home(request: Request, page: int = 1, cat: str = None):
    limit = 15
    offset = (page - 1) * limit
    
    conn = get_db()
    cursor = conn.cursor()
    
    if cat:
        query = 'SELECT * FROM news WHERE category = ? ORDER BY created_at DESC LIMIT ? OFFSET ?'
        news = cursor.execute(query, (cat, limit, offset)).fetchall()
        total_count = cursor.execute('SELECT COUNT(*) FROM news WHERE category = ?', (cat,)).fetchone()[0]
    else:
        query = 'SELECT * FROM news ORDER BY created_at DESC LIMIT ? OFFSET ?'
        news = cursor.execute(query, (limit, offset)).fetchall()
        total_count = cursor.execute('SELECT COUNT(*) FROM news').fetchone()[0]
        
    total_pages = math.ceil(total_count / limit)
    conn.close()

    return templates.TemplateResponse("index.html", {
        "request": request, 
        "news": news, 
        "current_page": page, 
        "total_pages": total_pages,
        "active_cat": cat
    })

if __name__ == "__main__":
    import uvicorn
    # Use your specific Hetzner IPv6
    uvicorn.run("main:app", host="2a01:4f9:c013:45fd::2", port=80, workers=4)
