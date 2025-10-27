import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

spreadsheet_id = os.getenv("GOOGLE_SHEET_ID")
CREDENTIALS_FILE = os.path.join(os.getenv("GOOGLE_APPLICATION_CREDENTIALS"),'credentials.json')

credentials = service_account.Credentials.from_service_account_file(
    CREDENTIALS_FILE,
    scopes=["https://www.googleapis.com/auth/spreadsheets"],
)

def add_new_row(data: dict) -> bool:
    try:
        service = build("sheets", "v4", credentials=credentials)
        
        values = [list(data.values())]
        body = { "values": values }
        result = (
            service.spreadsheets()
            .values()
            .append(
                spreadsheetId = spreadsheet_id,
                range = "Sheet1!B1",
                valueInputOption = "USER_ENTERED",
                body = body
            )
            .execute()
        )

        print(f"{(result.get('updates').get('updatedCells'))} cells appended.")
        return True
    
    except HttpError as e:
        print(f"Error preparing data for Google Sheets: {e}")
        return False


    