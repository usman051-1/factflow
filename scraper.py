import asyncio
import aiohttp
import aiofiles
import feedparser
import sqlite3
import os
import uuid
from bs4 import BeautifulSoup

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "static/images")
os.makedirs(IMAGE_DIR, exist_ok=True)

async def dig_image_from_url(session, url):
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        async with session.get(url, timeout=5, headers=headers) as res:
            if res.status == 200:
                html = await res.text()
                soup = BeautifulSoup(html, 'html.parser')
                og_image = soup.find("meta", property="og:image")
                if og_image: return og_image["content"]
    except: pass
    return None

async def download_image(session, url):
    if not url or not url.startswith('http'): return None
    try:
        filename = f"{uuid.uuid4().hex}.jpg"
        filepath = os.path.join(IMAGE_DIR, filename)
        async with session.get(url, timeout=10) as res:
            if res.status == 200:
                async with aiofiles.open(filepath, mode='wb') as f:
                    await f.write(await res.read())
                return f"/static/images/{filename}"
    except: return None

async def run_scraper():
    # Define feeds with categories
    feeds = [
        ("World", "https://www.reutersagency.com/feed/"),
        ("World", "http://feeds.bbci.co.uk/news/world/rss.xml"),
        ("Tech", "https://www.dawn.com/feeds/sci-tech"),
        ("Business", "https://www.dawn.com/feeds/business"),
        ("Sports", "http://feeds.bbci.co.uk/news/video_and_audio/headlines/rss.xml")
    ]
    
    async with aiohttp.ClientSession() as session:
        all_news = []
        for category, url in feeds:
            feed = await asyncio.to_thread(feedparser.parse, url)
            # Increased limit to 20 per feed for "More News"
            for entry in feed.entries[:20]:
                img_url = entry.media_content[0]['url'] if 'media_content' in entry else await dig_image_from_url(session, entry.link)
                local_path = await download_image(session, img_url)
                all_news.append((category, "Global", entry.title, entry.summary[:250], img_url, local_path, entry.link))

    with sqlite3.connect(os.path.join(BASE_DIR, 'factflow.db')) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS news (id INTEGER PRIMARY KEY, category TEXT, source TEXT, title TEXT UNIQUE, excerpt TEXT, image_url TEXT, local_image TEXT, link TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        conn.executemany('INSERT OR IGNORE INTO news (category, source, title, excerpt, image_url, local_image, link) VALUES (?,?,?,?,?,?,?)', all_news)
    print("Scrape Complete.")

if __name__ == "__main__":
    asyncio.run(run_scraper())
