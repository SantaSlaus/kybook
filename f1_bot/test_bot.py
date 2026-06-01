import asyncio
from parser import fetch_rss, get_news_items
from database import init_db, is_news_sent, mark_as_sent
import os

async def test_workflow():
    print("Starting test workflow...")

    # 1. Init DB
    if os.path.exists("f1_bot/news.db"):
        os.remove("f1_bot/news.db")
    init_db()
    print("Database initialized.")

    # 2. Fetch and parse
    feed = await fetch_rss()
    items = get_news_items(feed)
    print(f"Fetched {len(items)} items.")

    if not items:
        print("No items found. Test failed.")
        return

    # 3. Check database logic
    test_item = items[0]
    print(f"Testing with item: {test_item['title']}")

    sent = is_news_sent(test_item["id"])
    print(f"Is sent (should be False): {sent}")
    assert sent == False

    mark_as_sent(test_item["id"])
    print("Marked as sent.")

    sent = is_news_sent(test_item["id"])
    print(f"Is sent (should be True): {sent}")
    assert sent == True

    print("Test workflow completed successfully!")

if __name__ == "__main__":
    asyncio.run(test_workflow())
