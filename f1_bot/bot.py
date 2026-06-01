from aiogram import Bot
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.utils.markdown import hbold, hide_link
import os
import html
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID")

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML)) if TOKEN else None

async def send_news_to_channel(title, link, description):
    if not bot or not CHANNEL_ID:
        print("Bot token or Channel ID not set. Skipping sending.")
        return False

    # Escape title to prevent HTML parsing errors
    safe_title = html.escape(title)
    text = f"<b>{safe_title}</b>\n\n{link}"

    try:
        await bot.send_message(chat_id=CHANNEL_ID, text=text)
        return True
    except Exception as e:
        print(f"Error sending message: {e}")
        return False
