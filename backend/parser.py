import io
import re
from collections.abc import Iterable
from pypdf import PdfReader

# Comprehensive list of common technical and soft skills for matching
COMMON_SKILLS = {
    # Programming Languages
    "python", "javascript", "typescript", "java", "c++", "c#", "ruby", "golang", "rust", "php", "swift", "kotlin", "sql", "html", "css", "r", "scala", "shell", "bash",
    # Frameworks & Libraries
    "react", "angular", "vue", "next.js", "nuxt", "svelte", "node.js", "nodejs", "express", "django", "flask", "fastapi", "spring boot", "laravel", "rails", "asp.net", "nest.js",
    "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "keras", "opencv", "tailwind", "bootstrap", "sass", "jquery", "redux", "graphql", "apollo",
    # Databases & Caching
    "postgresql", "postgres", "mysql", "mongodb", "sqlite", "redis", "elasticsearch", "cassandra", "dynamodb", "mariadb", "oracle", "firebase", "supabase",
    # DevOps & Cloud
    "aws", "amazon web services", "azure", "gcp", "google cloud", "docker", "kubernetes", "jenkins", "git", "github", "gitlab", "terraform", "ansible", "ci/cd", "circleci",
    "nginx", "apache", "linux", "unix", "heroku", "netlify", "vercel", "digitalocean",
    # Testing & Tools
    "jest", "mocha", "cypress", "selenium", "playwright", "postman", "jira", "confluence", "trello", "figma", "webflow",
    # Data & AI
    "machine learning", "deep learning", "artificial intelligence", "data science", "natural language processing", "nlp", "computer vision", "data analysis",
    "big data", "hadoop", "spark", "tableau", "power bi", "analytics",
    # Software Engineering Concepts
    "rest api", "graphql", "microservices", "system design", "oop", "object-oriented", "mvc", "agile", "scrum", "kanban", "test driven development", "tdd",
    # Soft Skills & Operations
    "communication", "teamwork", "leadership", "problem solving", "management", "collaboration", "analytical", "creativity", "adaptability", "critical thinking"
}

# Stopwords for general keyword matching
STOP_WORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are", "arent", "as", "at", "be", "because",
    "been", "before", "being", "below", "between", "both", "but", "by", "cant", "cannot", "could", "couldnt", "did", "didnt", "do",
    "does", "doesnt", "doing", "dont", "down", "during", "each", "few", "for", "from", "further", "had", "hadnt", "has", "hasnt",
    "have", "havent", "having", "he", "hed", "hell", "hes", "her", "here", "heres", "hers", "herself", "him", "himself", "his",
    "how", "hows", "i", "id", "ill", "im", "ive", "if", "in", "into", "is", "isnt", "it", "its", "itself", "lets", "me", "more",
    "most", "mustnt", "my", "myself", "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "ought", "our", "ours",
    "ourselves", "out", "over", "own", "same", "shant", "she", "shed", "shell", "shes", "should", "shouldnt", "so", "some", "such",
    "than", "that", "thats", "the", "their", "theirs", "them", "themselves", "then", "there", "theres", "these", "they", "theyd",
    "theyll", "theyre", "theyve", "this", "those", "through", "to", "too", "under", "until", "up", "very", "was", "wasnt", "we",
    "wed", "well", "were", "weve", "werent", "what", "whats", "when", "whens", "where", "wheres", "which", "while", "who", "whos",
    "whom", "why", "whys", "with", "wont", "would", "wouldnt", "you", "youd", "youll", "youre", "youve", "your", "yours", "yourself",
    "yourselves"
}

# Words that frequently appear in job descriptions but do not describe a
# qualification.  Keeping these out prevents generic prose from dominating
# the keyword score.
JOB_DESCRIPTION_NOISE_WORDS = {
    "ability", "applicant", "apply", "candidate", "company", "detail",
    "duties", "employer", "excellent", "including", "job", "looking",
    "preferred", "requirement", "requirements", "required", "requires",
    "responsible", "responsibilities", "role", "senior", "strong", "team",
    "work", "working",
    "years",
}

SCORE_WEIGHTS = {
    "skills": 0.40,
    "keywords": 0.30,
    "experience": 0.20,
    "education": 0.10,
}

RESUME_SECTION_INDICATORS = (
    r"(?im)^\s*(experience|work history|employment history|professional experience)\b",
    r"(?im)^\s*(education|academic background|qualifications)\b",
    r"(?im)^\s*(skills|technical skills|core competencies|key skills)\b",
    r"(?im)^\s*(projects?|professional projects?)\b",
)

RESUME_SUPPORTING_INDICATORS = (
    r"\b[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}\b",
    r"\b(linkedin\.com|github\.com)\b",
    r"\b\d+(?:\.\d+)?\+?\s*(?:years?|yrs?)\b",
    r"\b(developer|engineer|analyst|designer|manager|consultant|intern)\b",
)

NON_RESUME_DOCUMENT_INDICATORS = (
    r"\bcertificate\s+(?:is\s+)?awarded\b",
    r"\bsuccessfully\s+complet(?:ed|ing)\s+(?:the\s+)?course\b",
    r"\bissued\s+on:\b",
    r"\bto\s+verify,?\s+scan\s+(?:the\s+)?qr\s+code\b",
)

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extracts text content from PDF file bytes.
    """
    try:
        pdf_file = io.BytesIO(file_bytes)
        reader = PdfReader(pdf_file)
        text = ""
        for page_num in range(len(reader.pages)):
            page = reader.pages[page_num]
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text.strip()
    except Exception as e:
        raise ValueError(f"Failed to extract text from PDF: {str(e)}")


def is_likely_resume(text: str) -> bool:
    """Return whether extracted PDF text contains enough resume-like evidence.

    This intentionally uses multiple broad signals instead of requiring a
    particular template, so standard resumes are accepted while unrelated PDFs
    are stopped before costly ATS or AI analysis runs.
    """
    if not text or len(text.strip()) < 80:
        return False
    if any(re.search(pattern, text, re.IGNORECASE) for pattern in NON_RESUME_DOCUMENT_INDICATORS):
        return False
    section_matches = sum(bool(re.search(pattern, text, re.IGNORECASE)) for pattern in RESUME_SECTION_INDICATORS)
    supporting_matches = sum(bool(re.search(pattern, text, re.IGNORECASE)) for pattern in RESUME_SUPPORTING_INDICATORS)
    # A resume normally has multiple dedicated sections. A concise resume can
    # still pass with one section plus two independent supporting signals.
    return section_matches >= 2 or (section_matches >= 1 and supporting_matches >= 2)

def tokenize_and_clean(text: str) -> list[str]:
    """
    Cleans, tokenizes and lowercases text.
    """
    # Replace non-alphabetic/numeric characters with space, then split
    tokens = re.sub(r'[^a-zA-Z0-9\s\+\#\-\.]', ' ', text.lower()).split()
    # Keep characters that are meaningful in technical terms (for example,
    # ``c++`` and ``c#``), but discard sentence-ending periods.
    return [t.strip(".") for t in tokens if t.strip(".")]


def contains_term(text: str, term: str) -> bool:
    """Return whether *term* occurs as a case-insensitive standalone phrase."""
    # Negative lookarounds work for punctuation-heavy skills such as C++ and
    # C#, while still preventing ``java`` from matching ``javascript``.
    pattern = rf"(?<![a-z0-9]){re.escape(term.casefold())}(?![a-z0-9])"
    return bool(re.search(pattern, text.casefold()))


def extract_job_skills(job_description: str) -> list[str]:
    """Extract unique known skills explicitly mentioned in a job description."""
    return sorted(skill for skill in COMMON_SKILLS if contains_term(job_description, skill))


def extract_job_keywords(job_description: str) -> list[str]:
    """Extract unique, meaningful single-word keywords from a job description.

    The result is normalized and sorted so repeated wording, capitalization,
    and input order never affect the scoring result.
    """
    keywords = {
        token.casefold()
        for token in tokenize_and_clean(job_description)
        if len(token) > 2
        and not token.isdigit()
        and token.casefold() not in STOP_WORDS
        and token.casefold() not in JOB_DESCRIPTION_NOISE_WORDS
    }
    return sorted(keywords)


def match_terms(required_terms: Iterable[str], resume_text: str) -> tuple[list[str], list[str]]:
    """Split unique required terms into deterministically ordered matches/gaps."""
    unique_terms = sorted({term.casefold() for term in required_terms if term})
    matched = [term for term in unique_terms if contains_term(resume_text, term)]
    missing = [term for term in unique_terms if term not in matched]
    return matched, missing


def percentage(numerator: int, denominator: int, default: float = 100.0) -> float:
    """Return a bounded percentage, using a neutral score when no criterion exists."""
    if not denominator:
        return default
    return min(100.0, max(0.0, (numerator / denominator) * 100))

def extract_years_of_experience(text: str) -> float:
    """
    Extracts experience in years from text.
    First, it looks for phrases like "X+ years", "X years of experience".
    Second, it checks for date ranges to estimate experience (e.g. 2018-2022).
    """
    text_lower = text.lower()
    
    # 1. Look for explicit mentions of years of experience
    # e.g., "5+ years", "3 years", "8 yrs", "1.5 year"
    exp_patterns = [
        r'(\d+(?:\.\d+)?)\s*(?:\+|to\s+\d+)?\s*(?:year|yr)s?\s*(?:of\s*)?(?:experience|exp)?\b',
        r'(?:experience|exp)\s*(?:of\s*)?(\d+(?:\.\d+)?)\s*(?:year|yr)s?\b'
    ]
    
    found_years = []
    for pattern in exp_patterns:
        matches = re.findall(pattern, text_lower)
        for m in matches:
            try:
                found_years.append(float(m))
            except ValueError:
                pass
                
    if found_years:
        return max(found_years)
        
    # 2. Look for date ranges (e.g., 2018 - 2022, 2021 to Present)
    # This is a fallback to approximate candidate experience
    date_pattern = r'\b(20\d{2})\s*(?:-|–|—|to)\s*(present|20\d{2})\b'
    date_matches = re.findall(date_pattern, text_lower)
    
    total_years = 0.0
    for start, end in date_matches:
        start_year = int(start)
        if end == "present":
            # Assume current year is 2026 (as per system metadata)
            end_year = 2026
        else:
            end_year = int(end)
        
        diff = end_year - start_year
        if diff > 0:
            total_years += diff
            
    if total_years > 0:
        return total_years
        
    # Default fallback if no pattern matches
    return 0.0

def get_highest_education(text: str) -> int:
    """
    Returns education level as an integer:
    3: PhD / Doctorate
    2: Master's / MS / MBA
    1: Bachelor's / BS / BTech / Degree
    0: Not specified
    """
    text_lower = text.lower()
    
    phd_patterns = [r'\bph\.?d\b', r'\bdoctorate\b', r'\bdoctor of philosophy\b']
    masters_patterns = [r'\bmaster\'?s\b', r'\bm\.?s\.?\b', r'\bmtech\b', r'\bm\.b\.a\b', r'\bmba\b']
    bachelors_patterns = [r'\bbachelor\'?s\b', r'\bb\.?s\.?\b', r'\bbtech\b', r'\bb\.a\.\b', r'\bdegree\b']
    
    for p in phd_patterns:
        if re.search(p, text_lower):
            return 3
            
    for p in masters_patterns:
        if re.search(p, text_lower):
            return 2
            
    for p in bachelors_patterns:
        if re.search(p, text_lower):
            return 1
            
    return 0

def rule_based_ats_analysis(resume_text: str, job_description: str) -> dict:
    """
    Calculate a deterministic ATS score from explicitly weighted criteria.

    AI-generated content may explain these results elsewhere, but it must not
    participate in calculating or changing them.
    """
    jd_skills = extract_job_skills(job_description)
    matched_skills, missing_skills = match_terms(jd_skills, resume_text)
    skills_score = percentage(len(matched_skills), len(jd_skills))

    jd_keywords = extract_job_keywords(job_description)
    matched_keywords, missing_keywords = match_terms(jd_keywords, resume_text)
    keyword_score = percentage(len(matched_keywords), len(jd_keywords))
        
    # 3. Experience Match
    required_exp = extract_years_of_experience(job_description)
    candidate_exp = extract_years_of_experience(resume_text)
    
    if required_exp > 0:
        if candidate_exp >= required_exp:
            experience_score = 100.0
        else:
            experience_score = (candidate_exp / required_exp) * 100
    else:
        # If no experience limit specified, check if candidate has any experience
        experience_score = 100.0 if candidate_exp > 0 else 80.0
        
    # 4. Education Match
    required_edu = get_highest_education(job_description)
    candidate_edu = get_highest_education(resume_text)
    
    if required_edu > 0:
        if candidate_edu >= required_edu:
            education_score = 100.0
        elif candidate_edu > 0:
            education_score = 70.0  # Partially matched
        else:
            education_score = 40.0
    else:
        education_score = 100.0
        
    # The published weights intentionally total 100%: skills 40%, keywords
    # 30%, experience 20%, and education 10%.
    overall_score = (
        SCORE_WEIGHTS["skills"] * skills_score +
        SCORE_WEIGHTS["keywords"] * keyword_score +
        SCORE_WEIGHTS["experience"] * experience_score +
        SCORE_WEIGHTS["education"] * education_score
    )
    
    return {
        "overall_score": round(overall_score),
        "skills_score": round(skills_score),
        "keyword_score": round(keyword_score),
        "experience_score": round(experience_score),
        "education_score": round(education_score),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords,
        "detected_experience": {
            "required": required_exp,
            "candidate": candidate_exp
        },
        "detected_education": {
            "required": required_edu,
            "candidate": candidate_edu
        }
    }
