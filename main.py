import os
import logging
import asyncio
import requests

from threading import Thread
from flask import Flask

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

app = Flask(__name__)

# Бесплатные публичные LibreTranslate-серверы
SERVERS = [
    "https://libretranslate.de",
    "https://translate.mentality.rip",
    "https://translate.argosopentech.com",
    "https://translate.api.skitzen.com",
    "https://trans.zillyhuhn.com",
    "https://libretranslate.esmailelbob.xyz",
    "https://libretranslate.pussthecat.org"
]


@app.route("/")
def home():
    return "TranslateBot is running!"


def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)


def translate_text(text):
    errors = []

    for server in SERVERS:
        try:
            response = requests.post(
                server + "/translate",
                json={
                    "q": text,
                    "source": "auto",
                    "target": "en",
                    "format": "text"
                },
                headers={
                    "Content-Type": "application/json"
                },
                timeout=20
            )

            response.raise_for_status()

            data = response.json()
            result = data.get("translatedText")

            if result:
                logging.info("Translation successful: %s", server)
                return result

            errors.append(f"{server}: empty response")

        except Exception as e:
            logging.warning("%s failed: %s", server, e)
            errors.append(f"{server}: {e}")

    raise Exception("All translation servers failed: " + "; ".join(errors))


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌐 TranslateBot запущен!\n\n"
        "Отправь любое сообщение, и я переведу его на английский."
    )


async def translate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    text = update.message.text.strip()

    if not text:
        return

    if len(text) > 4000:
        await update.message.reply_text(
            "Слишком длинный текст! Отправь сообщение покороче."
        )
        return

    try:
        result = await asyncio.to_thread(translate_text, text)
        await update.message.reply_text("🇬🇧 " + result)

    except Exception:
        logging.exception("Translation failed")
        await update.message.reply_text(
            "❌ Все серверы перевода сейчас недоступны. Попробуй позже."
        )


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN is missing!")

    Thread(
        target=run_web,
        daemon=True
    ).start()

    bot = Application.builder().token(TOKEN).build()

    bot.add_handler(CommandHandler("start", start))

    bot.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            translate
        )
    )

    logging.info("TranslateBot started!")

    bot.run_polling()


if __name__ == "__main__":
    main()
