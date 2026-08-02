import os

from dotenv import load_dotenv
from telegram.ext import Application

from handlers import get_handlers


load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")


app = Application.builder().token(TOKEN).build()


for handler in get_handlers():
    app.add_handler(handler)


print("FinanceBot запущений 🚀")


# маленький сервер для Render
from flask import Flask
from threading import Thread

web_app = Flask(__name__)


@web_app.route("/")
def home():
    return "FinanceBot is running 🚀"


def run_web():
    web_app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))


Thread(target=run_web).start()


app.run_polling()