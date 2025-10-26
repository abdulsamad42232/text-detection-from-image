from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import shutil
import os
import easyocr
import re

# Initialize FastAPI app
app = FastAPI()

# Initialize Jinja2 template loader
templates = Jinja2Templates(directory="templates")

# Initialize EasyOCR reader
reader = easyocr.Reader(['en'])

# Define Regex patterns for email and phone number
email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
phone_pattern = r'(\+?\d{1,3}[-.\s]?)?(\(?\d{2,5}\)?[-.\s]?)?(\d{3,4}[-.\s]?){2,3}'

# Function to detect contact info in image
def detect_contact_info(image_path):
    results = reader.readtext(image_path, detail=0)
    print("Detected Text Strings:", results)
    for text in results:
        if re.search(email_pattern, text) or re.search(phone_pattern, text):
            print("Matched Text:", text)
            return True
    return False

# Route: Home / Health Check
@app.get("/")
def read_root():
    return {"message": "Contact Info Detection API is running"}

# Route: Show Upload Form (GET)
@app.get("/upload_form/")
def upload_form(request: Request):
    return templates.TemplateResponse("upload.html", {"request": request, "result": None})

# Route: Handle Uploaded Image (POST)
@app.post("/upload_form/")
async def upload_image_form(request: Request, file: UploadFile = File(...)):
    if not (file.filename.lower().endswith(('.png', '.jpg', '.jpeg'))):
        return templates.TemplateResponse("upload.html", {"request": request, "result": "❌ Only PNG and JPG images supported."})

    temp_file_path = f"temp_{file.filename}"
    with open(temp_file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        result = detect_contact_info(temp_file_path)
        return templates.TemplateResponse("upload.html", {"request": request, "result": result})
    except Exception as e:
        return templates.TemplateResponse("upload.html", {"request": request, "result": f"Error: {str(e)}"})
    finally:
        os.remove(temp_file_path)
