import asyncio
import aiohttp
from bot import fetch_f1news, fetch_championat, init_db
import os

async def test_parsers():
    # Remove old db if exists for clean test
    if os.path.exists("news.db"):
        os.remove("news.db")

    init_db()

    async with aiohttp.ClientSession() as session:
        print("Testing F1News.ru...")
        f1news = await fetch_f1news(session)
        print(f"Fetched {len(f1news)} news items from F1News.ru")
        for item in f1news[:2]:
            print(f"- {item['title']}")
            print(f"  Link: {item['link']}")
            print(f"  Image: {item['image']}")
            print("-" * 20)

        print("\nTesting Championat.com...")
        championat = await fetch_championat(session)
        print(f"Fetched {len(championat)} news items from Championat.com")
        for item in championat[:2]:
            print(f"- {item['title']}")
            print(f"  Link: {item['link']}")
            print(f"  Image: {item['image']}")
            print("-" * 20)

if __name__ == "__main__":
    asyncio.run(test_parsers())
