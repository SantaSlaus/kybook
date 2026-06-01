import feedparser
import asyncio
import aiohttp

RSS_URL = "https://www.f1news.ru/export/news.xml"

async def fetch_rss():
    async with aiohttp.ClientSession() as session:
        async with session.get(RSS_URL) as response:
            if response.status == 200:
                content = await response.text()
                return feedparser.parse(content)
            else:
                print(f"Failed to fetch RSS: {response.status}")
                return None

def get_news_items(feed):
    if not feed:
        return []

    items = []
    for entry in feed.entries:
        items.append({
            "id": entry.id if hasattr(entry, "id") else entry.link,
            "title": entry.title,
            "link": entry.link,
            "description": entry.summary if hasattr(entry, "summary") else ""
        })
    return items

if __name__ == "__main__":
    async def test():
        feed = await fetch_rss()
        items = get_news_items(feed)
        for item in items[:3]:
            print(f"Title: {item['title']}")
            print(f"Link: {item['link']}")
            print("-" * 20)

    asyncio.run(test())
