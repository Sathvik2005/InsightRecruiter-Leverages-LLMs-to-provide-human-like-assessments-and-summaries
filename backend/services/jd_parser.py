from pypdf import PdfReader
from fastapi import UploadFile
from backend.utils.text_processing import clean_text, extract_skills, extract_experience
import shutil
import os

class JDParser:
    def __init__(self, upload_dir: str = "data/jds"):
        self.upload_dir = upload_dir
        os.makedirs(self.upload_dir, exist_ok=True)

    async def parse_uploaded_file(self, file: UploadFile) -> dict:
        file_path = os.path.join(self.upload_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        text = ""
        try:
            reader = PdfReader(file_path)
            for page in reader.pages:
                text += page.extract_text() + " "
        except Exception as e:
            print(f"Error reading PDF JD: {e}")
            return None

        cleaned_text = clean_text(text)
        return {
            "content": cleaned_text,
            "skills": extract_skills(cleaned_text),
            "experience_required": extract_experience(cleaned_text)
        }

    def parse_text(self, text: str) -> dict:
        cleaned_text = clean_text(text)
        return {
            "content": cleaned_text,
            "skills": extract_skills(cleaned_text),
            "experience_required": extract_experience(cleaned_text)
        }
