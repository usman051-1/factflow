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

def make_page_list(current: int, total: int, radius: int = 2):
    """
    Return a list containing page numbers and '...' markers to render a compact pagination control.

    Example for current=10, total=20, radius=2:
    [1, '...', 8, 9, 10, 11, 12, '...', 20]
    """
    if total <= 1:
        return [1]

    pages = []
    left = max(1, current - radius)
    right = min(total, current + radius)

    # always include first page
    if left > 1:
        pages.append(1)
        if left > 2:
            pages.append('...')

    for p in range(left, right + 1):
        pages.append(p)

    # always include last page
    if right < total:
        if right < total - 1:
            pages.append('...')
        pages.append(total)

    return pages

@app.get("/")
async def home(request: Request, page: int = 1, cat: str = None):
    limit = 15
    # sanitize page param
    page = max(1, int(page))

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

    total_pages = max(1, math.ceil(total_count / limit))
    # make compact page list (adjust radius to show more/fewer nearby pages)
    pages = make_page_list(page, total_pages, radius=2)

    conn.close()

    return templates.TemplateResponse("index.html", {
        "request": request,
        "news": news,
        "current_page": page,
        "total_pages": total_pages,
        "pages": pages,
        "active_cat": cat
    })

if __name__ == "__main__":
    import uvicorn
    # Use your specific Hetzner IPv6
    uvicorn.run("main:app", host="2a01:4f9:c013:45fd::2", port=80, workers=4)