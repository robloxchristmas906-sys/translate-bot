import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters
from deep_translator import GoogleTranslator
from flask import Flask
from threading import Thread
import os

TOKEN = os.getenv("BOT_TOKEN")

app = Flask(__name__)

@app.route("/")
def home():
    return "TranslateBot is running!"

def run_web():
    app.run(host="0.0.0.0", port=10000)

async def translate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    try:
        result = GoogleTranslator(source="auto", target="en").translate(text)
        await update.message.reply_text(result)
    except Exception:
        await update.message.reply_text("Translation error. Try again!")

def main():
    Thread(target=run_web, daemon=True).start()

    bot = Application.builder().token(TOKEN).build()
    bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, translate))

    print("TranslateBot started!")
    bot.run_polling()

if __name__ == "__main__":
    main()
