import os
import json
import logging
import re
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from parser import extract_text_from_pdf, is_likely_resume, rule_based_ats_analysis

app = FastAPI(title="AI Career Copilot API")


def _labeled_value(description: str, label: str) -> str:
    """Read a value from the concise Current/Suggested/Why suggestion format."""
    match = re.search(rf"(?:^|\n){label}:\s*(.*)", description or "", re.IGNORECASE)
    return match.group(1).strip() if match else ""


def build_report_response(rule_results: dict, ai_results: dict | None = None, mock_data_used: bool = False) -> dict:
    """Map deterministic analysis and AI coaching text to the public report schema."""
    ai_results = ai_results or {}
    raw_suggestions = ai_results.get("resume_suggestions", ai_results.get("suggestions", []))
    resume_suggestions = []
    for item in raw_suggestions:
        description = item.get("description", "")
        title = item.get("title") or item.get("category") or "Resume improvement"
        reason = item.get("reason") or _labeled_value(description, "Why") or "Improves clarity and alignment with the role."
        suggested_text = item.get("suggested_text") or _labeled_value(description, "Suggested") or description
        priority = item.get("priority") or ("High" if title in {"Missing Technologies", "Keyword Optimization"} else "Medium")
        resume_suggestions.append({
            "title": title,
            "reason": reason,
            "priority": priority,
            "suggested_text": suggested_text,
        })

    raw_rewrites = ai_results.get("resume_rewrite_suggestions", [])
    if not raw_rewrites:
        raw_rewrites = [
            {
                "title": item.get("title") or item.get("category") or "Resume rewrite",
                "current_text": _labeled_value(item.get("description", ""), "Current"),
                "suggested_text": item.get("suggested_text") or _labeled_value(item.get("description", ""), "Suggested"),
                "why": item.get("reason") or _labeled_value(item.get("description", ""), "Why"),
            }
            for item in raw_suggestions
            if _labeled_value(item.get("description", ""), "Current")
        ]
    resume_rewrite_suggestions = [
        {
            "title": item.get("title", "Resume rewrite"),
            "current_text": item.get("current_text", "No relevant detail provided"),
            "suggested_text": item.get("suggested_text", "Add verified details from your experience."),
            "why": item.get("why", "Makes the resume clearer for recruiters and ATS systems."),
        }
        for item in raw_rewrites
    ]

    raw_questions = ai_results.get("interview_questions", [])
    grouped_questions = {"hr": [], "technical": [], "resume": []}
    if isinstance(raw_questions, dict):
        grouped_questions.update({key: raw_questions.get(key, []) for key in grouped_questions})
    else:
        for question in raw_questions:
            category = question.get("category", "").lower()
            key = "technical" if "technical" in category else "resume" if "resume" in category else "hr"
            grouped_questions[key].append({
                "question": question.get("question", ""),
                "suggested_answer": question.get("suggested_answer", ""),
            })

    strengths = []
    if rule_results["matched_skills"]:
        strengths.append(f"Matches {len(rule_results['matched_skills'])} requested skill(s): {', '.join(rule_results['matched_skills'][:4])}.")
    if rule_results["experience_score"] >= 75:
        strengths.append("Experience level aligns well with the stated role requirement.")
    if rule_results["education_score"] >= 75:
        strengths.append("Education requirement is met or exceeded.")

    weaknesses = []
    if rule_results["missing_skills"]:
        weaknesses.append(f"Missing requested skills: {', '.join(rule_results['missing_skills'][:5])}.")
    if rule_results["experience_score"] < 75:
        weaknesses.append("Resume experience evidence is below the stated requirement.")
    if rule_results["keyword_score"] < 75:
        weaknesses.append("Important job-description keywords need clearer, truthful coverage.")

    return {
        "ats_score": rule_results["overall_score"],
        "match_percentage": rule_results["overall_score"],
        "strengths": strengths,
        "weaknesses": weaknesses,
        "matched_skills": rule_results["matched_skills"],
        "missing_skills": rule_results["missing_skills"],
        "resume_suggestions": resume_suggestions,
        "resume_rewrite_suggestions": resume_rewrite_suggestions,
        "cover_letter": ai_results.get("cover_letter", ""),
        "interview_questions": grouped_questions,
        "mock_data_used": mock_data_used,
    }

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for local development and Vercel/Render deployment
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    logger.info("Gemini API configured successfully.")
else:
    logger.warning("GEMINI_API_KEY not found in environment variables.")

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "gemini_configured": bool(os.getenv("GEMINI_API_KEY"))
    }

@app.post("/api/analyze")
async def analyze_resume(
    file: UploadFile = File(...),
    job_description: str = Form(...)
):
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Invalid file format. Only PDF files are supported."
        )

    try:
        # Read file bytes
        file_bytes = await file.read()
        
        # 1. Extract text from PDF
        if file.filename == "mock_resume.pdf":
            resume_text = "John Doe\nSoftware Engineer with 5 years of experience in Python, React, and SQL. BS in Computer Science."
        else:
            resume_text = extract_text_from_pdf(file_bytes)
            if not resume_text:
                raise HTTPException(
                    status_code=400,
                    detail="Could not extract text from the PDF. Please make sure the PDF is not scanned or password-protected."
                )
            if not is_likely_resume(resume_text):
                raise HTTPException(
                    status_code=400,
                    detail="This PDF does not appear to be a resume. Please upload a resume containing details such as skills, experience, education, or projects."
                )
            
        # 2. Perform rule-based ATS analysis
        rule_based_results = rule_based_ats_analysis(resume_text, job_description)
        
        # Check if Gemini API key is configured
        api_key = os.getenv("GEMINI_API_KEY")
        
        # If API key is missing or is the placeholder, use high-quality mock AI response
        if not api_key or api_key == "your_gemini_api_key_here":
            logger.warning("GEMINI_API_KEY not configured. Using mock AI response.")
            
            # Generate mock AI suggestions and response tailored to the rule-based results
            mock_suggestions = [
                {
                    "category": "Keyword Optimization",
                    "description": f"Current: Software Engineer with 5 years of experience in Python, React, and SQL.\nSuggested: Add a Skills section listing only technologies you have actually used; do not add {', '.join(rule_based_results['missing_skills'][:3]) if rule_based_results['missing_skills'] else 'unverified job keywords'} unless you can support them.\nWhy: This makes the existing evidence easier for ATS systems to find."
                },
                {
                    "category": "Measurable Achievements",
                    "description": "Current: No relevant detail provided.\nSuggested: Add project or work bullets that state your actual contribution, the Python, React, or SQL work performed, and a truthful outcome or metric if available.\nWhy: Specific evidence helps recruiters assess impact."
                },
                {
                    "category": "Professional Summary",
                    "description": "Current: Software Engineer with 5 years of experience in Python, React, and SQL.\nSuggested: Software Engineer with 5 years of experience using Python, React, and SQL.\nWhy: This keeps your supported experience and core skills prominent."
                },
                {
                    "category": "Project Descriptions",
                    "description": "Current: No relevant detail provided.\nSuggested: Add a Projects section with only verified project names, your role, technologies used, and outcomes.\nWhy: Project evidence gives recruiters concrete context for your skills."
                }
            ]
            
            mock_interview_questions = [
                {
                    "category": "Technical Questions",
                    "question": f"Can you explain how you have utilized {rule_based_results['matched_skills'][0] if rule_based_results['matched_skills'] else 'software design principles'} in your past projects to solve a complex engineering challenge?",
                    "suggested_answer": "Start by setting the context of the project. Explain the technical challenge, detail why you selected the specific technology or design pattern, and close with the positive performance or business outcome."
                },
                {
                    "category": "Resume-Based Questions",
                    "question": "I see you have experience listed. Walk me through a time when a project requirements changed mid-development. How did you adapt?",
                    "suggested_answer": "Highlight your adaptability and communication skills. Discuss how you gathered the updated requirements, re-prioritized tasks with your team, and delivered the project on time without sacrificing code quality."
                },
                {
                    "category": "HR Questions",
                    "question": "What is your approach to learning new technologies or frameworks that you haven't worked with before?",
                    "suggested_answer": "Explain that you start by reading official documentation, build a small proof-of-concept project to learn by doing, and leverage community forums or guides to resolve blockers."
                }
            ]
            
            mock_explanation = f"Your resume achieved a rule-based ATS score of {rule_based_results['overall_score']}/100. You have a solid matches on skills like {', '.join(rule_based_results['matched_skills'][:4]) if rule_based_results['matched_skills'] else 'some basic skills'}. However, the system noted that your experience level (detected: {rule_based_results['detected_experience']['candidate']} yrs) is lower than the job requirements (detected: {rule_based_results['detected_experience']['required']} yrs), and you are missing critical skills like {', '.join(rule_based_results['missing_skills'][:4]) if rule_based_results['missing_skills'] else 'some key tools'} which pulled down your overall compatibility score."
            
            mock_cover_letter = f"Dear Hiring Team,\n\nI am writing to express my strong interest in the role as described in your recent job advertisement. Based on my background in software development and hands-on experience, I believe I am a strong candidate for this position.\n\nMy experience aligns well with the skills you are seeking, including {', '.join(rule_based_results['matched_skills'][:3]) if rule_based_results['matched_skills'] else 'modern software engineering techniques'}. I have worked on building responsive, performant user interfaces and backend services that drive business value. Furthermore, I am eager to apply my skills to help your engineering team achieve its milestones.\n\nThank you for your time and consideration. I look forward to the opportunity to discuss my qualifications in more detail.\n\nSincerely,\n[Your Name]\n[Contact Information]"
            
            return build_report_response(rule_based_results, {
                "score_explanation": mock_explanation,
                "suggestions": mock_suggestions,
                "cover_letter": mock_cover_letter,
                "interview_questions": mock_interview_questions,
            }, mock_data_used=True)
            
        # 3. Request Gemini to explain, suggest, generate cover letter and questions
        prompt = f"""
You are an experienced ATS reviewer and practical career coach. Explain the
supplied deterministic analysis and give evidence-based writing and interview
guidance; never calculate, replace, or reinterpret its scores.

SOURCE-OF-TRUTH RULES
1. The uploaded resume text is the only source for candidate skills, experience,
   achievements, education, employers, projects, titles, and metrics.
2. Never invent, infer, or imply an unsupported qualification or accomplishment.
3. Identify a gap only when it is in the deterministic missing-skills list or
   explicitly required in the job description but absent from the resume.
4. Keep suggestions concise, specific, and grounded in an existing resume fact
   or section. When evidence is insufficient, ask the candidate to clarify it
   instead of fabricating an example.
5. Write a recruiter-friendly cover letter in three short paragraphs. Base it
   solely on documented resume evidence; do not invent names, metrics, or facts.
6. Personalize interview questions to documented resume content and this role.
   Suggested answers must use resume-supported talking points only.

DETERMINISTIC ATS RESULTS (do not change these values)
- Overall ATS score: {rule_based_results['overall_score']}/100
- Skills match: {rule_based_results['skills_score']}/100
- Keyword match: {rule_based_results['keyword_score']}/100
- Experience match: {rule_based_results['experience_score']}/100
  (required: {rule_based_results['detected_experience']['required']} years;
   candidate: {rule_based_results['detected_experience']['candidate']} years)
- Education match: {rule_based_results['education_score']}/100
- Matched skills: {rule_based_results['matched_skills']}
- Missing skills: {rule_based_results['missing_skills']}

UPLOADED RESUME TEXT:
{resume_text}

JOB DESCRIPTION:
{job_description}

For score_explanation, explain that the overall score uses skills (40%),
keywords (30%), experience (20%), and education (10%), then state the strongest
evidence and most material gaps. Do not overstate either.

For each resume_suggestions item, create a practical Career Improvement Plan
action. Use High only for an important role requirement or serious evidence
gap, Medium for a meaningful improvement, and Low for polish. The
suggested_text must be a truthful replacement or addition based only on the
resume. Never tell the candidate to list a missing skill as experience. If a
skill is missing, recommend learning or verifying it first, then adding a real
project/example only after it exists.

Return exactly one valid JSON object and nothing else: no markdown, code fences,
preface, or additional keys. The JSON response MUST follow this exact schema:
{{
  "resume_suggestions": [
    {{
      "title": "Short, actionable improvement title.",
      "reason": "One concise role-specific reason.",
      "priority": "High" | "Medium" | "Low",
      "suggested_text": "A truthful replacement or addition using only resume evidence."
    }}
  ],
  "resume_rewrite_suggestions": [
    {{
      "title": "The resume section or bullet being improved.",
      "current_text": "An exact sentence or faithful short excerpt from the uploaded resume.",
      "suggested_text": "A stronger rewrite using only facts, skills, and metrics already in the resume.",
      "why": "One concise reason this rewrite improves ATS or recruiter readability."
    }}
  ],
  "cover_letter": "A concise, recruiter-friendly letter grounded only in resume evidence. Use clean line breaks (\\\\n) and no markdown headers.",
  "interview_questions": {{
    "hr": [{{
      "question": "A personalized question based on the documented resume and role.",
      "suggested_answer": "Concise, resume-supported answer talking points."
    }}],
    "technical": [],
    "resume": []
  }}
}}
"""
        
        # Configure model
        # Using gemini-2.5-flash as it is fast and supports JSON response MIME type
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            generation_config={"response_mime_type": "application/json"}
        )
        
        response = model.generate_content(prompt)
        ai_response_json = json.loads(response.text)
        
        # Scores and match lists are deterministic.  Gemini may provide
        # explanations and recommendations, but cannot alter ATS results.

        return build_report_response(rule_based_results, ai_response_json)
        
    except json.JSONDecodeError as je:
        logger.error(f"Failed to parse Gemini JSON response: {str(je)}")
        raise HTTPException(
            status_code=502,
            detail="The AI assistant returned an invalid response format. Please try again."
        )
    except HTTPException:
        # Preserve user-facing validation errors such as non-resume PDFs.
        raise
    except Exception as e:
        logger.error(f"Error analyzing resume: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred during analysis: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    uvicorn.run(app, host=host, port=port)
