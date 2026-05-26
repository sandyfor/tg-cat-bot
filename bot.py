import asyncio
import os
import random
import httpx
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
CAT_API_URL = "https://api.thecatapi.com/v1/images/search"


async def fetch_cat() -> dict:
    # Randomly request gif or static image
    mime = random.choice(["gif", "jpg,png"])
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(CAT_API_URL, params={"mime_types": mime, "limit": 1})
        resp.raise_for_status()
        return resp.json()[0]


def more_button() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton("More 🐱", callback_data="more")]])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Привет! Нажми кнопку, чтобы получить котика 🐱",
        reply_markup=more_button(),
    )


async def send_cat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    cat = await fetch_cat()
    url = cat["url"]

    if url.endswith(".gif"):
        await query.message.reply_animation(animation=url, reply_markup=more_button())
    else:
        await query.message.reply_photo(photo=url, reply_markup=more_button())


def main() -> None:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(send_cat, pattern="^more$"))
    print("Бот запущен. Нажмите Ctrl+C для остановки.")
    app.run_polling()


if __name__ == "__main__":
    main()
