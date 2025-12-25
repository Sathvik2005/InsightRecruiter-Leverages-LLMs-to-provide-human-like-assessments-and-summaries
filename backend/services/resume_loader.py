import os
from pypdf import PdfReader
from docx import Document
from fastapi import UploadFile
from typing import List, Dict
import shutil
from backend.utils.text_processing import clean_text, extract_email, extract_phone, extract_skills, extract_experience, calculate_resume_quality

class ResumeLoader:
    def __init__(self, upload_dir: str = "data/resumes"):
        self.upload_dir = upload_dir
        os.makedirs(self.upload_dir, exist_ok=True)

    async def save_files(self, files: List[UploadFile]) -> List[str]:
        saved_paths = []
        for file in files:
            file_path = os.path.join(self.upload_dir, file.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            saved_paths.append(file_path)
        return saved_paths

    def parse_pdf(self, file_path: str) -> str:
        try:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + " "
            return text
        except Exception as e:
            print(f"Error parsing PDF {file_path}: {e}")
            return ""

    def parse_docx(self, file_path: str) -> str:
        try:
            doc = Document(file_path)
            text = " ".join([para.text for para in doc.paragraphs])
            return text
        except Exception as e:
            print(f"Error parsing DOCX {file_path}: {e}")
            return ""

    def process_resumes(self, file_paths: List[str]) -> List[Dict]:
        results = []
        for path in file_paths:
            ext = os.path.splitext(path)[1].lower()
            text = ""
            
            if ext == ".pdf":
                text = self.parse_pdf(path)
            elif ext in [".docx", ".doc"]:
                text = self.parse_docx(path)
            
            if text:
                cleaned_text = clean_text(text)
                skills = extract_skills(cleaned_text)
                quality = calculate_resume_quality(cleaned_text, skills)
                
                results.append({
                    "filename": os.path.basename(path),
                    "content": cleaned_text,
                    "email": extract_email(cleaned_text),
                    "phone": extract_phone(cleaned_text),
                    "skills": skills,
                    "experience_years": extract_experience(cleaned_text),
                    "quality_score": quality["score"],
                    "quality_feedback": quality["feedback"]
                })
        return results
