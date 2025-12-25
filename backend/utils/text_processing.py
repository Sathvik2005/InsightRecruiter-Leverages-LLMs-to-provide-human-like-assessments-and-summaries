import re
import string

def clean_text(text: str) -> str:
    """
    Cleans the input text by removing special characters, extra spaces, and lowercasing.
    """
    if not text:
        return ""
    
    # Remove non-printable characters
    text = ''.join(filter(lambda x: x in string.printable, text))
    
    # Replace newlines and tabs with spaces
    text = text.replace('\n', ' ').replace('\t', ' ')
    
    # Remove multiple spaces
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()

def extract_email(text: str) -> str:
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(email_pattern, text)
    return match.group(0) if match else ""

def extract_phone(text: str) -> str:
    # Simple phone extraction (can be improved)
    phone_pattern = r'(\+?\d{1,3}[-.\s]?)?(\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}'
    match = re.search(phone_pattern, text)
    return match.group(0) if match else ""

# Expanded list of common tech skills
COMMON_SKILLS = {
    # Programming Languages
    "python", "java", "c++", "c#", "javascript", "typescript", "ruby", "php", "swift", "kotlin", "go", "rust", "scala", "r", "matlab", "perl", "lua", "dart", "assembly", "vba",
    
    # Web Development
    "html", "css", "react", "angular", "vue", "node.js", "django", "flask", "fastapi", "spring", "spring boot", "asp.net", "ruby on rails", "laravel", "express.js", "jquery", "bootstrap", "tailwind", "sass", "less", "graphql", "rest api", "soap", "websocket",
    
    # Data Science & AI
    "machine learning", "deep learning", "nlp", "computer vision", "tensorflow", "pytorch", "keras", "scikit-learn", "pandas", "numpy", "matplotlib", "seaborn", "opencv", "hugging face", "transformers", "llm", "generative ai", "langchain", "spacy", "nltk", "tableau", "power bi", "excel", "sql", "nosql", "big data", "spark", "hadoop", "kafka", "airflow",
    
    # Cloud & DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "gitlab ci", "github actions", "circleci", "travis ci", "terraform", "ansible", "chef", "puppet", "linux", "bash", "shell scripting", "powershell", "nginx", "apache", "serverless", "lambda", "ec2", "s3", "rds", "dynamodb", "cloudformation",
    
    # Databases
    "postgresql", "mysql", "sqlite", "oracle", "sql server", "mongodb", "redis", "cassandra", "elasticsearch", "firebase", "dynamodb", "neo4j",
    
    # Mobile Development
    "android", "ios", "react native", "flutter", "xamarin", "ionic", "swiftui", "jetpack compose",
    
    # Tools & Methodologies
    "git", "github", "gitlab", "bitbucket", "jira", "confluence", "trello", "asana", "slack", "agile", "scrum", "kanban", "waterfall", "sdlc", "ci/cd", "tdd", "bdd", "unit testing", "integration testing", "selenium", "cypress", "jest", "mocha", "chai", "junit", "pytest",
    
    # Soft Skills
    "communication", "leadership", "teamwork", "problem solving", "critical thinking", "time management", "adaptability", "creativity", "emotional intelligence", "negotiation", "conflict resolution", "mentoring", "presentation", "public speaking", "writing", "collaboration"
}

def extract_skills(text: str) -> list[str]:
    """
    Extracts skills from text using a comprehensive list.
    Handles multi-word skills and case-insensitive matching.
    """
    text_lower = text.lower()
    found_skills = set()
    
    # Sort skills by length (descending) to prioritize longer matches (e.g., "machine learning" over "learning")
    sorted_skills = sorted(COMMON_SKILLS, key=len, reverse=True)
    
    for skill in sorted_skills:
        # Use word boundary to avoid partial matches
        # Escape special characters in skill name (like C++, C#)
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.add(skill)
            # Optional: Remove found skill from text to avoid double counting if needed, 
            # but for now we keep it simple.
            
    return list(found_skills)

def extract_experience(text: str) -> float:
    """
    Extracts years of experience using regex.
    Returns the maximum number of years found mentioned near 'experience' or 'years'.
    """
    # Look for patterns like "5 years", "5+ years", "5.5 years"
    # We'll take the max number found to be safe, assuming it's the total experience.
    # This is a heuristic.
    
    # Pattern: number followed by "year" or "years" or "+"
    pattern = r'(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)'
    matches = re.findall(pattern, text.lower())
    
    if not matches:
        return 0.0
    
    try:
        years = [float(m) for m in matches]
        return max(years)
    except:
        return 0.0

def calculate_resume_quality(text: str, skills: list[str]) -> dict:
    """
    Calculates a heuristic quality score (0-100) for the resume.
    """
    score = 0
    feedback = []
    
    # 1. Length Check (Ideal: 500-2000 words)
    word_count = len(text.split())
    if 500 <= word_count <= 2000:
        score += 20
        feedback.append("✅ Optimal word count")
    elif word_count < 500:
        score += 10
        feedback.append("⚠️ Resume might be too short")
    else:
        score += 10
        feedback.append("⚠️ Resume might be too long")
        
    # 2. Contact Info Check
    has_email = bool(extract_email(text))
    has_phone = bool(extract_phone(text))
    if has_email and has_phone:
        score += 20
        feedback.append("✅ Contact info present")
    elif has_email or has_phone:
        score += 10
        feedback.append("⚠️ Partial contact info")
    else:
        feedback.append("❌ Missing contact info")
        
    # 3. Skills Density
    if len(skills) >= 5:
        score += 30
        feedback.append("✅ Good skill listing")
    elif len(skills) > 0:
        score += 15
        feedback.append("⚠️ Few skills detected")
    else:
        feedback.append("❌ No skills detected")
        
    # 4. Section Headers (Heuristic)
    sections = ["experience", "education", "skills", "projects", "summary", "objective"]
    found_sections = [s for s in sections if s in text.lower()]
    if len(found_sections) >= 3:
        score += 30
        feedback.append("✅ Clear sections detected")
    else:
        score += 10
        feedback.append("⚠️ Structure could be improved")
        
    return {
        "score": score,
        "feedback": feedback,
        "word_count": word_count
    }
