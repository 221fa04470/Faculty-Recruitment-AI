# langchain_agent.py

def screen_resumes(resumes: list[str]) -> list[dict]:
    """
    Dummy LangChain-like resume screening.
    Replace with real LLM pipeline later.
    """
    results = []
    for i, resume in enumerate(resumes, 1):
        results.append({
            "resume_id": i,
            "resume_text": resume[:100] + "...",  # preview
            "score": len(resume) % 10 + 1,        # fake score
            "status": "selected" if "PhD" in resume or "Professor" in resume else "review"
        })
    return results
