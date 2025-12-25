import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

class MatchingEngine:
    def __init__(self):
        pass

    def calculate_semantic_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        # Reshape for sklearn
        v1 = vec1.reshape(1, -1)
        v2 = vec2.reshape(1, -1)
        return float(cosine_similarity(v1, v2)[0][0])

    def calculate_skill_match(self, jd_skills: list[str], resume_skills: list[str]) -> float:
        if not jd_skills:
            return 0.0
        
        jd_set = set(jd_skills)
        resume_set = set(resume_skills)
        
        intersection = jd_set.intersection(resume_set)
        return len(intersection) / len(jd_set)

    def calculate_experience_score(self, jd_experience: float, resume_experience: float) -> float:
        if jd_experience == 0:
            return 1.0 # No experience required
        
        if resume_experience >= jd_experience:
            return 1.0
        
        return resume_experience / jd_experience

    def calculate_final_score(self, semantic_score: float, skill_score: float, experience_score: float, weights: dict = None) -> float:
        if weights is None:
            weights = {"semantic": 0.4, "skills": 0.4, "experience": 0.2}
            
        return (weights["semantic"] * semantic_score) + (weights["skills"] * skill_score) + (weights["experience"] * experience_score)
