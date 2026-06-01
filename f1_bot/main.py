import asyncio
from parser import fetch_rss, get_news_items
from database import init_db, is_news_sent, mark_as_sent
from bot import send_news_to_channel

# Interval between checks (in seconds)
CHECK_INTERVAL = 600  # 10 minutes

async def check_for_new_news():
    print("Checking for new news...")
    feed = await fetch_rss()
    if not feed:
        return

    items = get_news_items(feed)
    # Process items in reverse order to post older ones first
    for item in reversed(items):
        if not is_news_sent(item["id"]):
            print(f"New news found: {item['title']}")
            success = await send_news_to_channel(item["title"], item["link"], item["description"])
            if success:
                mark_as_sent(item["id"])
                # Avoid hitting Telegram rate limits
                await asyncio.sleep(1)
        else:
            # Since news is usually sorted by date in RSS,
            # if we encounter a sent one, we might stop if we trust the order.
            # But for safety, we check all items in the feed.
            pass

async def main():
    init_db()
    print("F1 News Bot started.")
    while True:
        try:
            await check_for_new_news()
        except Exception as e:
            print(f"Error in main loop: {e}")

        print(f"Waiting for {CHECK_INTERVAL} seconds...")
        await asyncio.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    asyncio.run(main())
