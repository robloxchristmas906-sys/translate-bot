import os
import logging
from threading import Thread

from flask import Flask
from deep_translator import GoogleTranslator
from telegram import Update
from telegram.ext import (
    Application,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

app = Flask(__name__)

@app.route("/")
def home():
    return "TranslateBot is running!"

def run_web():
    app.run(host="0.0.0.0", port=10000)

async def translate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    text = update.message.text

    try:
        translator = GoogleTranslator(
            source="auto",
            target="en"
        )

        result = translator.translate(text)

        if result:
            await update.message.reply_text(result)
        else:
            await update.message.reply_text("Не удалось перевести текст.")

    except Exception as e:
        logging.exception("Translation error")
        await update.message.reply_text(
            "Ошибка перевода. Попробуй ещё раз!"
        )

def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN не найден в Environment!")

    Thread(target=run_web, daemon=True).start()

    application = Application.builder().token(TOKEN).build()

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            translate
        )
    )

    logging.info("TranslateBot started!")

    application.run_polling()

if __name__ == "__main__":
    main()
