# app/utils/sheets.py
import os
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build

# Замените на ID вашей таблицы и название листа
SPREADSHEET_ID = os.getenv("GSHEET_ID")
SHEET_NAME = os.getenv("GSHEET_SHEET", "Заявки")

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
CREDENTIALS_FILE = os.getenv("GSHEET_CREDENTIALS", "google-credentials.json")


def append_submission_to_sheet(data):
    credentials = service_account.Credentials.from_service_account_file(
        CREDENTIALS_FILE, scopes=SCOPES
    )
    service = build("sheets", "v4", credentials=credentials)
    sheet = service.spreadsheets()

    # Добавим строку
    sheet.values().append(
        spreadsheetId=SPREADSHEET_ID,
        range=f"{SHEET_NAME}!A1",
        valueInputOption="RAW",
        insertDataOption="INSERT_ROWS",
        body={"values": [data]},
    ).execute()
