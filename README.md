# WhatsApp CV Management Automation

 A simple demo system, that can automatically read messages or files received on WhatsApp, extract basic details (like name, contact number, email, etc.) from resumes and store the parsed data in a structured Google Sheet or Google Drive folder.

 ## Tools Used:
1. **FastAPI**: A Python Framework for creating RESTful API’s
2. **Twilio API**: A whatsapp API service for processing Whatsapp messages.
3. **Google Gemini**: For Processing raw text from resumes and returning the important details in a structured manner with the help of Gemini 2.5 flash LLM
4. **Google Sheet API**: For storing the output data to a google sheets file.
5. **Ngrok**: A tunnelling tool to expose my local Rest API server to the internet for Twilio API to access.
6. **PyPDF2**: A python library to parse and extract raw text data from the pdf.


## Folder Structure:
```
.
├── app
│   ├── package.json
│   ├── services/
|   ├── uploads/
│   └── utils/
│      
├── .env
├── credentials.json
├── main.py
└── README.md

```

## How to Set Up Project
### Requirements
1. Python Installed in system
2. Install uv python package manager
3. Install and configure ngrok tunnelling client
4. Set Up Twilio API
5. Set Up google Gemini API
6. Set Up Google Sheets API

### Run the Server
1. Clone the repository
2. Navigate to the repository installed directory.
3. Install the dependencies and enter the virtual environment. uv will automatically install and create a .venv
```powershell
uv sync
.venv\Scripts\activate.ps1
```
4. Create a file .env and fill with the fields as in .env.example given with the repository
5. Start the server
```powershell
uv run main.py
```
6. Open terminal and give the local port where the server is running on ngrok, you will get the ngrok link that maps to your port.
```powershell
ngrok http 8000
```
7. Now on Twilio API give this ngrok link with the webhook endpoint. (Provided you configured the Twilio API and got your credentials)

8. On your whatsapp send a resume pdf file to the Whatsapp no provided by Twilio, and if you see a new entry on your google sheet, then Operation Success...


## References
- **Twilio Docs** 
    - [TwiML™ for Programmable Messaging | Twilio](https://www.twilio.com/docs/messaging/twiml)
- **Google Sheets API Docs**
    - [Google Sheets API Overview](https://developers.google.com/workspace/sheets/api/guides/concepts)
    - [Read & write cell values](https://developers.google.com/workspace/sheets/api/guides/values#python_2)
- **Video References (Youtube)**
    - [Automate Google Sheets With Python - Google Sheets API Tutorial By Tech with Tim](https://youtu.be/zCEJurLGFRk?si=hNOxfpcRsgYENRM5)
    - [How To Connect OpenAI To WhatsApp (Twilio & Python Tutorial) By Lena Shakurova](https://youtu.be/WGklRhIYvOc?si=i5mu0ZAmE8LEx3MB)