import os
import json
import gspread
from datetime import datetime
from google.oauth2.service_account import Credentials


def get_sheet():

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]

    credentials = Credentials.from_service_account_info(
    json.loads(os.getenv("GOOGLE_CREDENTIALS")),
    scopes=scopes
   )

    client = gspread.authorize(credentials)

    spreadsheet = client.open("FinanceBot")

    sheet = spreadsheet.worksheet("Transactions")

    return sheet



def add_expense_to_sheet(expense):

    sheet = get_sheet()

    date = datetime.strptime(
        expense["date"],
        "%Y-%m-%d"
    ).strftime("%d.%m.%Y")


    sheet.append_row(
        [
            expense["id"],
            date,
            expense["category"],
            expense["amount"],
            expense["comment"]
        ]
    )



# =========================
# Видалення з Google Sheets
# =========================

def delete_expense_from_sheet(expense_id):

    sheet = get_sheet()

    print("Видаляємо ID:", expense_id)

    all_values = sheet.get_all_values()

    print("Всі рядки таблиці:")
    print(all_values)


    for index, row in enumerate(all_values[1:], start=2):

        print(
            "Перевіряю рядок:",
            index,
            "значення:",
            row[0]
        )


        if str(row[0]) == str(expense_id):

            sheet.delete_rows(index)

            print(
                "Рядок видалено:",
                index
            )

            return True


    print(
        "ID не знайдений"
    )

    return False