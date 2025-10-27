import os
import requests
from twilio.rest import Client

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
twilio_wapp_no = os.getenv("TWILIO_WHATSAPP_NUMBER")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE_DIR = os.path.join(BASE_DIR, "uploads")

def download_pdf(media_url: str, sender_no: str) -> str:
    response = requests.get(media_url, auth=(account_sid, auth_token))
    if response.status_code == 200:
        file_name = f"{sender_no}_media.pdf"
        with open(os.path.join(STORE_DIR, file_name), "wb") as f:
            f.write(response.content)
        return os.path.join(STORE_DIR, file_name)
    else:
        raise Exception(f"Failed to download and store media: {response.status_code}")
    

def send_reply(reply_flags, twilio_wapp_receiver):
    reply_message = ""
    twilio_wapp_sender = "whatsapp:" + twilio_wapp_no

    if reply_flags["too_many_media"]:
        reply_message += "You have sent too many files, we will only process your first file... "

    if reply_flags["wrong_media"]:
        reply_message += "We can't process your CV... Please send your CV in pdf Format! "

    if reply_flags["server_error"]:
        reply_message += "Sorry something went wrong on our side, please try sending your CV again later... "

    elif reply_flags["success"]:
        reply_message += "We have processed your CV Successfully, we will review your details and contact you if you are eligible... "
    
    twilio_client = Client(account_sid, auth_token)

    twilio_client.messages.create(
        body = reply_message,
        from_= twilio_wapp_sender,
        to = twilio_wapp_receiver
    )
    

    
    
