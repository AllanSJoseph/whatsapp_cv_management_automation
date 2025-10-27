# Program for handling the structured data to prevent exceptions from inserting incomplete data into Google Sheets
import datetime

g_sheet_fields = [
    "date",
    "name",
    "email",
    "contact_no",
    "linkedin_link",
    "github_link",
    "portfolio_website_link",
    "education",
    "tech_skills",
    "projects",
    "hobbies",
    "raw_pdf_text",
    "ai_summary",
    "errors"
]

def sanitize_data(data: dict, raw_pdf_text: str, user_wapp_contact: str, errors: str = "") -> dict:
    sanitized_data = {}
    for field in g_sheet_fields:
        if field == "date":
            sanitized_data[field] = datetime.datetime.now().strftime("%d/%m/%Y")
        elif field == "raw_pdf_text":
            sanitized_data[field] = raw_pdf_text
        elif field == "contact_no":
            if data["contact_no"] and data["contact_no"].strip() == f"'{user_wapp_contact}":
                sanitized_data[field] = data["contact_no"].strip()
            else:
                sanitized_data[field] = f"'{user_wapp_contact}" + f", {data['contact_no'].strip()}" if data["contact_no"] else user_wapp_contact
        elif field == "errors":
            sanitized_data[field] = errors
        else:
            sanitized_data[field] = data.get(field, "").strip() if data.get(field) else ""

    return sanitized_data

