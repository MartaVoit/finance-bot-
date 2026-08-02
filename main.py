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


app.run_polling()