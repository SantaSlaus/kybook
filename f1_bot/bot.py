import asyncio
import logging
import sqlite3
import os
from datetime import datetime
from typing import List, Optional

import aiohttp
import feedparser
from bs4 import BeautifulSoup
from aiogram import Bot, types
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

# Basic configuration
load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID")
DB_NAME = "news.db"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            link TEXT UNIQUE,
            published TEXT
        )
    """)
    conn.commit()
    conn.close()

def is_new(link: str) -> bool:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM news WHERE link = ?", (link,))
    result = cursor.fetchone()
    conn.close()
    return result is None

def save_news(link: str):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO news (link, published) VALUES (?, ?)", (link, datetime.now().isoformat()))
    conn.commit()
    conn.close()

async def get_f1news_image(session: aiohttp.ClientSession, url: str) -> Optional[str]:
    try:
        async with session.get(url, timeout=10) as response:
            if response.status == 200:
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                # Try OpenGraph first
                og_image = soup.find("meta", property="og:image")
                if og_image:
                    return og_image["content"]

                # Fallback to the first main article image
                img = soup.find("img", class_="article-img") # Common class on f1news
                if img:
                    return img["src"]
    except Exception as e:
        logger.error(f"Error fetching image from {url}: {e}")
    return None

async def fetch_f1news(session: aiohttp.ClientSession):
    url = "https://www.f1news.ru/export/news.xml"
    news_list = []
    try:
        async with session.get(url, timeout=10) as response:
            if response.status == 200:
                content = await response.text()
                feed = feedparser.parse(content)
                for entry in feed.entries[:10]: # Process last 10
                    if is_new(entry.link):
                        image_url = await get_f1news_image(session, entry.link)
                        news_list.append({
                            "title": entry.title,
                            "link": entry.link,
                            "summary": entry.summary if 'summary' in entry else "",
                            "image": image_url,
                            "source": "F1News.ru"
                        })
    except Exception as e:
        logger.error(f"Error fetching F1News: {e}")
    return news_list

async def fetch_championat(session: aiohttp.ClientSession):
    url = "https://www.championat.com/rss/news/auto/"
    news_list = []
    try:
        async with session.get(url, timeout=10) as response:
            if response.status == 200:
                content = await response.text()
                feed = feedparser.parse(content)
                for entry in feed.entries[:10]:
                    # Check if it's F1 news
                    tags = [tag.term for tag in entry.tags] if 'tags' in entry else []
                    if "Формула-1" in tags or "Формула 1" in tags:
                        if is_new(entry.link):
                            image_url = None
                            if 'enclosures' in entry:
                                for enc in entry.enclosures:
                                    if enc.type.startswith('image/'):
                                        image_url = enc.href
                                        break

                            news_list.append({
                                "title": entry.title,
                                "link": entry.link,
                                "summary": entry.description if 'description' in entry else "",
                                "image": image_url,
                                "source": "Championat"
                            })
    except Exception as e:
        logger.error(f"Error fetching Championat: {e}")
    return news_list

def format_message(item: dict) -> str:
    title = f"<b>{item['title']}</b>"
    source = f"Источник: {item['source']}"
    summary = item['summary']

    # Clean HTML from summary if needed
    soup = BeautifulSoup(summary, 'html.parser')
    summary_text = soup.get_text()

    # Telegram limits for captions is 1024
    # For regular messages is 4096
    # We will try to stay under 1024 to be safe with images
    max_len = 900
    if len(summary_text) > max_len:
        summary_text = summary_text[:max_len] + "..."

    return f"{title}\n\n{summary_text}\n\n{source}"

async def check_news(bot: Bot):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    async with aiohttp.ClientSession(headers=headers) as session:
        f1news = await fetch_f1news(session)
        championat = await fetch_championat(session)

        all_news = f1news + championat

        for item in all_news:
            try:
                text = format_message(item)
                kb = InlineKeyboardBuilder()
                kb.row(types.InlineKeyboardButton(text="Читать далее", url=item['link']))

                if item['image']:
                    await bot.send_photo(
                        CHANNEL_ID,
                        photo=item['image'],
                        caption=text,
                        parse_mode="HTML",
                        reply_markup=kb.as_markup()
                    )
                else:
                    await bot.send_message(
                        CHANNEL_ID,
                        text=text,
                        parse_mode="HTML",
                        reply_markup=kb.as_markup(),
                        disable_web_page_preview=False
                    )

                save_news(item['link'])
                logger.info(f"Sent news: {item['title']}")
                await asyncio.sleep(3) # Small delay between posts
            except Exception as e:
                logger.error(f"Error sending message: {e}")

async def main():
    if not TOKEN or not CHANNEL_ID:
        print("Error: TELEGRAM_BOT_TOKEN and TELEGRAM_CHANNEL_ID must be set in .env")
        return

    init_db()
    bot = Bot(token=TOKEN)
    logger.info("Bot started...")

    while True:
        await check_news(bot)
        logger.info("Checked for news. Sleeping 10 minutes...")
        await asyncio.sleep(600) # 10 minutes

if __name__ == "__main__":
    asyncio.run(main())
