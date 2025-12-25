import os
from openai import OpenAI
from typing import List

class LLMService:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.client = None
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)

    def generate_candidate_summary(self, candidate_text: str, jd_text: str) -> str:
        if not self.client:
            return "LLM Summary unavailable (No API Key provided). Please set OPENAI_API_KEY."

        prompt = f"""
        You are an expert HR assistant. Analyze the following candidate resume text against the job description.
        
        Job Description:
        {jd_text[:2000]}... (truncated)

        Candidate Resume Snippet:
        {candidate_text[:2000]}... (truncated)

        Provide a concise summary (max 3-4 sentences) of why this candidate is a good or bad fit.
        Highlight 2 strengths and 1 weakness/gap.
        """

        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful HR assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error generating summary: {str(e)}"
