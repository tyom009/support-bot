import os
from pathlib import Path

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

import httpx


ENV_FILE = Path(__file__).parent.parent / ".env"
load_dotenv(ENV_FILE)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


async def start_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "Hi! I'm the Plannly support assistant. "
        "Ask me a question about Plannly."
    )



async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user_message = update.message.text

    await update.message.chat.send_action(
        action="typing"
    )

    try:
        async with httpx.AsyncClient(
            timeout=60.0
        ) as client:
            response = await client.post(
                "http://backend:8000/chat",
                json={"message": user_message}
            )

            response.raise_for_status()
            result = response.json()

    except httpx.HTTPError:
        await update.message.reply_text(
            "Sorry, the support service is "
            "temporarily unavailable. Please try again."
        )
        return

    answer = result.get(
        "answer",
        "I can't answer this reliably. "
        "I'll hand this over to human support."
    )

    sources = result.get("sources", [])

    response_text = answer

    if sources:
        response_text += "\n\nSources:"

        for source in sources:
            response_text += (
                f"\n• {source['title']}\n"
                f"  {source['url']}"
            )

    await update.message.reply_text(
        response_text
    )



def main():
    if not TELEGRAM_BOT_TOKEN:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN is missing from .env"
        )

    application = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .build()
    )

    application.add_handler(
        CommandHandler(
            "start",
            start_command
        )
    )

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    print("Telegram bot is running...")

    application.run_polling()


if __name__ == "__main__":
    main()