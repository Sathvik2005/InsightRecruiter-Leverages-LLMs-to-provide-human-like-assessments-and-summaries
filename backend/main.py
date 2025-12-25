import json
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from typing import List
import shutil
import os
from dotenv import load_dotenv

from backend.services.resume_loader import ResumeLoader
from backend.services.jd_parser import JDParser
from backend.services.embedding_service import EmbeddingService
from backend.services.rag_engine import RAGEngine
from backend.services.matching_engine import MatchingEngine
from backend.services.llm_service import LLMService
from backend.services.analytics import AnalyticsEngine
from backend.models.schemas import JDInput, MatchResponse, CandidateResult, MatchRequest

load_dotenv()

app = FastAPI(title="AI Resume Screening API")

# Initialize Services
resume_loader = ResumeLoader()
jd_parser = JDParser()
embedding_service = EmbeddingService()
rag_engine = RAGEngine()
matching_engine = MatchingEngine()
llm_service = LLMService()
analytics_engine = AnalyticsEngine()

# Global state
PROCESSED_RESUMES = [] # List[Dict]
JD_DATA = {}
MATCH_RESULTS = [] # List[Dict]
DATA_FILE = "data/state.json"

def save_state():
    """Saves the current application state to a JSON file."""
    state = {
        "resumes": PROCESSED_RESUMES,
        "jd": JD_DATA,
        "matches": MATCH_RESULTS
    }
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(state, f, default=str) # default=str handles any non-serializable objects
    except Exception as e:
        print(f"Error saving state: {e}")

def load_state():
    """Loads application state from JSON file on startup."""
    global PROCESSED_RESUMES, JD_DATA, MATCH_RESULTS
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                state = json.load(f)
                PROCESSED_RESUMES = state.get("resumes", [])
                JD_DATA = state.get("jd", {})
                MATCH_RESULTS = state.get("matches", [])
                
                # Re-index RAG engine
                if PROCESSED_RESUMES:
                    print(f"Restoring {len(PROCESSED_RESUMES)} resumes to RAG index...")
                    rag_engine.add_documents(PROCESSED_RESUMES, embedding_service)
        except Exception as e:
            print(f"Error loading state: {e}")

# Load state on startup
load_state()

@app.post("/upload-resumes")
async def upload_resumes(files: List[UploadFile] = File(...)):
    file_paths = await resume_loader.save_files(files)
    processed_data = resume_loader.process_resumes(file_paths)
    
    # Add to global state and index
    PROCESSED_RESUMES.extend(processed_data)
    rag_engine.add_documents(processed_data, embedding_service)
    save_state()
    
    return {"message": f"Successfully processed {len(processed_data)} resumes", "count": len(PROCESSED_RESUMES)}

@app.post("/upload-jd")
async def upload_jd(file: UploadFile = File(...)):
    data = await jd_parser.parse_uploaded_file(file)
    if not data:
        raise HTTPException(status_code=400, detail="Failed to parse JD")
    
    global JD_DATA
    JD_DATA = data
    save_state()
    return {"message": "JD uploaded successfully", "skills_found": data['skills']}

@app.post("/input-jd")
async def input_jd(jd: JDInput):
    data = jd_parser.parse_text(jd.text)
    global JD_DATA
    JD_DATA = data
    save_state()
    return {"message": "JD text processed", "skills_found": data['skills']}

@app.post("/match", response_model=MatchResponse)
async def match_candidates(request: MatchRequest = None):
    if not PROCESSED_RESUMES:
        raise HTTPException(status_code=400, detail="No resumes uploaded")
    if not JD_DATA:
        raise HTTPException(status_code=400, detail="No JD provided")

    weights = request.weights if request and request.weights else None

    jd_text = JD_DATA['content']
    jd_skills = JD_DATA['skills']
    jd_experience = JD_DATA.get('experience_required', 0)
    jd_embedding = embedding_service.generate_embedding(jd_text)

    results = []

    for resume in PROCESSED_RESUMES:
        # 1. Semantic Similarity (Whole document approximation)
        resume_embedding = embedding_service.generate_embedding(resume['content'])
        semantic_score = matching_engine.calculate_semantic_similarity(jd_embedding, resume_embedding)

        # 2. Skill Match
        skill_score = matching_engine.calculate_skill_match(jd_skills, resume['skills'])

        # 3. Experience Match
        experience_score = matching_engine.calculate_experience_score(jd_experience, resume.get('experience_years', 0))

        # 4. Final Score
        final_score = matching_engine.calculate_final_score(semantic_score, skill_score, experience_score, weights)

        # 5. Missing Skills
        resume_skill_set = set(resume['skills'])
        jd_skill_set = set(jd_skills)
        missing_skills = list(jd_skill_set - resume_skill_set)

        # 6. LLM Summary (RAG-ish)
        summary = llm_service.generate_candidate_summary(resume['content'], jd_text)

        results.append(CandidateResult(
            filename=resume['filename'],
            match_score=round(final_score, 2),
            skills=resume['skills'],
            missing_skills=missing_skills,
            summary=summary,
            rank=0, # Placeholder
            experience_years=resume.get('experience_years', 0),
            quality_score=resume.get('quality_score', 0),
            quality_feedback=resume.get('quality_feedback', [])
        ))

    # Sort by score
    results.sort(key=lambda x: x.match_score, reverse=True)
    
    # Assign ranks
    for i, res in enumerate(results):
        res.rank = i + 1
    
    global MATCH_RESULTS
    MATCH_RESULTS = [res.dict() for res in results]
    save_state()

    return MatchResponse(results=results)

@app.post("/reset")
async def reset_state():
    global PROCESSED_RESUMES, JD_DATA, MATCH_RESULTS
    PROCESSED_RESUMES = []
    JD_DATA = {}
    MATCH_RESULTS = []
    rag_engine.clear()
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    return {"message": "System state reset successfully"}

@app.get("/analytics")
async def get_analytics():
    if not PROCESSED_RESUMES:
        return {"message": "No data available"}
    
    skill_dist = analytics_engine.get_skill_distribution(PROCESSED_RESUMES)
    
    # Use MATCH_RESULTS if available for score distribution, else empty
    score_dist = analytics_engine.get_match_score_distribution(MATCH_RESULTS) if MATCH_RESULTS else []
    exp_dist = analytics_engine.get_experience_distribution(PROCESSED_RESUMES)
    summary_stats = analytics_engine.get_summary_stats(MATCH_RESULTS) if MATCH_RESULTS else {}
    
    return {
        "skill_distribution": skill_dist,
        "score_distribution": score_dist,
        "experience_distribution": exp_dist,
        "summary_stats": summary_stats
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
