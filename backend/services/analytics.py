import pandas as pd
from typing import List, Dict, Any

class AnalyticsEngine:
    def __init__(self):
        pass

    def get_skill_distribution(self, candidates: List[Dict]) -> Dict[str, int]:
        all_skills = []
        for c in candidates:
            all_skills.extend(c.get('skills', []))
        
        if not all_skills:
            return {}
            
        df = pd.DataFrame(all_skills, columns=['Skill'])
        counts = df['Skill'].value_counts().to_dict()
        return counts

    def get_match_score_distribution(self, candidates: List[Dict]) -> List[float]:
        scores = [c.get('match_score', 0) * 100 for c in candidates]
        return scores

    def get_experience_distribution(self, candidates: List[Dict]) -> Dict[str, int]:
        # Group into ranges: 0-2, 3-5, 5-8, 8+
        ranges = {"0-2 years": 0, "3-5 years": 0, "5-8 years": 0, "8+ years": 0}
        
        for c in candidates:
            exp = c.get('experience_years', 0)
            if exp <= 2:
                ranges["0-2 years"] += 1
            elif exp <= 5:
                ranges["3-5 years"] += 1
            elif exp <= 8:
                ranges["5-8 years"] += 1
            else:
                ranges["8+ years"] += 1
        return ranges

    def get_summary_stats(self, candidates: List[Dict]) -> Dict[str, Any]:
        if not candidates:
            return {
                "total_candidates": 0,
                "average_score": 0,
                "top_score": 0
            }
            
        scores = [c.get('match_score', 0) for c in candidates]
        return {
            "total_candidates": len(candidates),
            "average_score": sum(scores) / len(scores) if scores else 0,
            "top_score": max(scores) if scores else 0
        }
