from fastapi import FastAPI, File, UploadFile, HTTPException, Form, Request
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

load_dotenv()

from app.utils.store_pdf import store_pdf
from app.utils.pdf_parser import extract_raw_data
from app.utils.data_handler import sanitize_data
from app.services.gemini_service import process_cv
from app.services.google_sheet import add_new_row
from app.services.twilio_service import download_pdf, send_reply

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.get("/")
async def reply_root():
    return {"Hello":"World"}

@app.get("/isallok")
async def is_all_ok():
    return {"status": "ok"}

@app.post("/whatsapp_webhook")
async def whatsapp_webhook(request: Request, From: str = Form(None), Body: str = Form(""), NumMedia: str = Form("0")):
    # 1. Check if message contains a CV (PDF)
    # 2. If yes, download and store the PDF using store_pdf
    # 3. Parse the PDF using pdf_parser
    # 4. Process the parsed data with gemini_service
    # 5. Sanitize the data using data_handler
    # 6. Store relevant data in Google Sheets using google_sheet service
    reply_flags = {"server_error": False, "success": False, "too_many_media": False, "wrong_media": False}
    try:
        from_number = From
        num_media = int(NumMedia or 0) # If user sends multiple files, only the first file will be processed.

        if num_media > 1:
            reply_flags["too_many_media"] = True
        
        form_data = await request.form()
        print(form_data)

        media_type = form_data.get("MediaContentType0", "")
        if media_type != "application/pdf":
            reply_flags["wrong_media"] = True
            return {"status": "ignored", "message": "Only PDF files are processed."}
        
        media_url = form_data.get("MediaUrl0")
    
        pdf_path = download_pdf(media_url, from_number)

        raw_text = extract_raw_data(pdf_path)

        llm_failed_flag = False

        structured_data = process_cv(raw_text)

        if not structured_data:
            llm_failed_flag = True
        
        if llm_failed_flag:
            sanitized_data = sanitize_data({}, raw_text, from_number.replace("whatsapp:", ""), errors="LLM processing failed. Raw data will be stored instead.")
        else:
            sanitized_data = sanitize_data(structured_data, raw_text, from_number.replace("whatsapp:", ""))

        if add_new_row(sanitized_data):
            reply_flags["success"] = True
            return {"status": "success", "message": "CV data processed and stored successfully."}
        else:
            raise HTTPException(status_code=500, detail="Failed to store CV data.")
        
    except Exception as e:
        reply_flags["server_error"] = True
        raise HTTPException(status_code=500, detail=f"Failed process CV: {str(e)}")
    
    except HTTPException as e:
        reply_flags["server_error"] = True
        raise HTTPException(status_code=500, detail=f"Internal Server Error{e}")
    
    finally:
        send_reply(reply_flags, from_number)
    


# Sample Endpoint to test CV processing by direct upload
@app.post("/upload_cv/")
async def upload_cv(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    file_path = await store_pdf(file)

    raw_text = extract_raw_data(file_path)

    llm_failed_flag = False

    structured_data = process_cv(raw_text)

    if not structured_data:
        llm_failed_flag = True
    
    if llm_failed_flag:
        sanitized_data = sanitize_data({}, raw_text, "", errors="LLM processing failed. Raw data will be stored instead.")
    else:
        sanitized_data = sanitize_data(structured_data, raw_text, "")
    
    if add_new_row(sanitized_data):
        return {"status": "success", "message": "CV data stored successfully."}
    else:
        raise HTTPException(status_code=500, detail="Failed to store CV data.")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)