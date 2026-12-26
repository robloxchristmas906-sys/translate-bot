import os
import logging
import asyncio
from threading import Thread

import requests
from flask import Flask
from langdetect import detect
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)

@app.route("/")
def home():
    return "TranslateBot is running!"

def run_web():
    app.run(host="0.0.0.0", port=10000)

def translate_text(text):
    if len(text.encode("utf-8")) > 500:
        raise ValueError("Текст слишком длинный. Максимум 500 байт.")

    source = detect(text)

    response = requests.get(
        "https://api.mymemory.translated.net/get",
        params={
            "q": text,
            "langpair": f"{source}|en",
            "mt": "1"
        },
        timeout=20
    )

    response.raise_for_status()
    data = response.json()

    if data.get("responseStatus") != 200:
        raise Exception(data.get("responseDetails", "Translation failed"))

    result = data.get("responseData", {}).get("translatedText")

    if not result:
        raise Exception("Empty translation")

    return result

async def translate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    text = update.message.text

    try:
        result = await asyncio.to_thread(translate_text, text)
        await update.message.reply_text(result)

    except Exception as e:
        logging.exception("Translation error")
        await update.message.reply_text(
            "Не удалось перевести текст. Попробуй ещё раз!"
        )

def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN not found!")

    Thread(target=run_web, daemon=True).start()

    bot = Application.builder().token(TOKEN).build()

    bot.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            translate
        )
    )

    print("TranslateBot started!")

    bot.run_polling()

if __name__ == "__main__":
    main()
