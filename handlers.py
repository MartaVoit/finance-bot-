from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

import json
import os
from datetime import datetime

from dotenv import load_dotenv

from google_sheet import (
    add_expense_to_sheet,
    delete_expense_from_sheet,
    get_all_expenses
)
from pathlib import Path

env_path = Path(".env")

load_dotenv(dotenv_path=env_path)

ALLOWED_USERS = [
    int(user_id)
    for user_id in os.getenv("ALLOWED_USERS").split(",")
]

print("Дозволені користувачі:", ALLOWED_USERS)

# =========================
# Головне меню
# =========================

def is_allowed(update):

    return update.effective_user.id in ALLOWED_USERS

def main_keyboard():

    keyboard = [
        ["➕ Додати витрату"],
        ["📊 Статистика", "📅 За місяць"],
        ["📝 Останні витрати"],
        ["🗑 Видалити витрату"]
    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )


# =========================
# Категорії
# =========================

def load_categories():

    with open(
        "categories.json",
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# =========================
# Витрати JSON
# =========================

def load_expenses():

    try:

        with open(
            "expenses.json",
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except:

        return []



def save_expenses(expenses):

    with open(
        "expenses.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            expenses,
            file,
            ensure_ascii=False,
            indent=4
        )



def add_expense_json(expense):

    expenses = load_expenses()


    # шукаємо останній використаний ID
    try:

        with open(
            "counter.json",
            "r",
            encoding="utf-8"
        ) as file:

            counter = json.load(file)

    except:

        counter = {
            "last_id": 0
        }


    counter["last_id"] += 1


    expense["id"] = counter["last_id"]


    with open(
        "counter.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            counter,
            file,
            indent=4
        )


    expenses.append(expense)

    save_expenses(expenses)



# =========================
# START
# =========================

async def start_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if not is_allowed(update):

        await update.message.reply_text(
            "⛔ Доступ заборонено"
        )

        return


    context.user_data.clear()

    await update.message.reply_text(
        "💶 FinanceBot\n\nОберіть дію:",
        reply_markup=main_keyboard()
    )



# =========================
# Додати витрату
# =========================

async def add_expense(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if not is_allowed(update):

        await update.message.reply_text(
            "⛔ Доступ заборонено"
        )

        return

    categories = load_categories()


    keyboard = []

    for i in range(0, len(categories), 2):

        keyboard.append(
            categories[i:i+2]
        )


    await update.message.reply_text(

        "Оберіть категорію витрати 👇",

        reply_markup=ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True
        )
    )



# =========================
# Статистика
# =========================

async def statistics(update: Update, context: ContextTypes.DEFAULT_TYPE):

    expenses = get_all_expenses()


    if not expenses:

        await update.message.reply_text(
            "Витрат немає 💶",
            reply_markup=main_keyboard()
        )

        return


    categories = {}

    total = 0


    for expense in expenses:

        category = expense["category"]

        amount = expense["amount"]

        total += amount

        categories[category] = (
            categories.get(category, 0) + amount
        )


    text = "📊 Статистика:\n\n"


    for category, amount in categories.items():

        text += f"{category} — {amount:.2f} €\n"


    text += f"\n💶 Разом: {total:.2f} €"


    await update.message.reply_text(
        text,
        reply_markup=main_keyboard()
    )
    # =========================
# За місяць
# =========================

async def month_statistics(update: Update, context: ContextTypes.DEFAULT_TYPE):

    expenses = get_all_expenses()

    now = datetime.now()

    total = 0
    categories = {}


    for expense in expenses:

        date = datetime.strptime(
            expense["date"],
            "%Y-%m-%d"
        )


        if date.month == now.month and date.year == now.year:

            category = expense["category"]
            amount = expense["amount"]

            total += amount

            categories[category] = (
                categories.get(category, 0) + amount
            )


    if total == 0:

        await update.message.reply_text(
            "За цей місяць витрат немає 💶",
            reply_markup=main_keyboard()
        )

        return


    text = f"📅 За {now.strftime('%m.%Y')}\n\n"


    for category, amount in categories.items():

        text += f"{category} — {amount:.2f} €\n"


    text += f"\n💶 Разом: {total:.2f} €"


    await update.message.reply_text(
        text,
        reply_markup=main_keyboard()
    )



# =========================
# Останні 5 витрат
# =========================

async def last_expenses(update: Update, context: ContextTypes.DEFAULT_TYPE):

    expenses = get_all_expenses()


    if not expenses:

        await update.message.reply_text(
            "Витрат немає 💶",
            reply_markup=main_keyboard()
        )

        return


    text = "📝 Останні 5 витрат:\n\n"


    for expense in expenses[-5:]:

        text += (
            f"#{expense['id']} | "
            f"{expense['category']} | "
            f"{expense['amount']} €\n"
            f"📝 {expense['comment']}\n"
            f"📅 {expense['date']}\n\n"
        )


    await update.message.reply_text(
        text,
        reply_markup=main_keyboard()
    )



# =========================
# Видалення витрати
# =========================

async def delete_expense_start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    context.user_data["delete_mode"] = True


    await update.message.reply_text(
        "Введіть номер витрати для видалення 🗑\n\n"
        "Наприклад: 15"
    )



async def delete_expense_by_id(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if not context.user_data.get("delete_mode"):

        return False


    try:

        delete_id = int(update.message.text)

    except:

        await update.message.reply_text(
            "Введіть тільки номер витрати"
        )

        return True



    expenses = load_expenses()


    new_expenses = [
        e for e in expenses
        if e["id"] != delete_id
    ]


    if len(new_expenses) == len(expenses):

        await update.message.reply_text(
            "Такої витрати немає ❌",
            reply_markup=main_keyboard()
        )

    else:

        save_expenses(new_expenses)

        try:
            delete_expense_from_sheet(delete_id)

            print(
            "Google Sheets: видалення успішне ✅"
            )

        except Exception as e:
            print(
            "Google Sheets видалення помилка ❌:",
            e
           )


        await update.message.reply_text(
            f"✅ Витрату #{delete_id} видалено",
            reply_markup=main_keyboard()
        )


    context.user_data.clear()

    return True



# =========================
# Повідомлення
# =========================

async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if not is_allowed(update):
        await update.message.reply_text(
            "⛔ Доступ заборонено"
        )
        return
    
    text = update.message.text


    # видалення
    if await delete_expense_by_id(update, context):

        return


    if text == "➕ Додати витрату":

        await add_expense(update, context)

        return


    if text == "📊 Статистика":

        await statistics(update, context)

        return


    if text == "📅 За місяць":

        await month_statistics(update, context)

        return


    if text == "📝 Останні витрати":

        await last_expenses(update, context)

        return


    if text == "🗑 Видалити витрату":

        await delete_expense_start(update, context)

        return



    categories = load_categories()


    if text in categories:

        context.user_data["category"] = text

        context.user_data["step"] = "amount"


        await update.message.reply_text(
            "Введіть суму 💶"
        )

        return



    if context.user_data.get("step") == "amount":

        try:

            amount = float(text)

        except:

            await update.message.reply_text(
                "Введіть число"
            )

            return


        context.user_data["amount"] = amount

        context.user_data["step"] = "comment"


        await update.message.reply_text(
            "Напишіть коментар 📝"
        )

        return



    if context.user_data.get("step") == "comment":


        expense = {

            "category": context.user_data["category"],

            "amount": context.user_data["amount"],

            "comment": text,

            "date": datetime.now().strftime("%Y-%m-%d")

        }


        add_expense_json(expense)

        # отримуємо збережену витрату з правильним ID
        expenses = load_expenses()

        saved_expense = expenses[-1]



        try:

            add_expense_to_sheet(saved_expense)

            print("Google Sheets: запис успішний ✅")


        except Exception as e:

            print(
                "Google Sheets помилка ❌:",
                e
            )


        context.user_data.clear()


        await update.message.reply_text(

            "✅ Витрату збережено!",

            reply_markup=main_keyboard()
        )



# =========================
# Handlers
# =========================

def get_handlers():

    return [

        CommandHandler(
            "start",
            start_menu
        ),


        CommandHandler(
            "add",
            add_expense
        ),


        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            text_handler
        )
    ]