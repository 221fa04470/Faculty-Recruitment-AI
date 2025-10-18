# main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from pymongo import MongoClient
from bson import ObjectId

# Import AI modules (simulated for demo)
from matching import match_candidates_to_job
from langchain_agent import screen_resumes

# ------------------------------
# MongoDB Connection
# ------------------------------
client = MongoClient("mongodb://localhost:27017/")
db = client["faculty_recruitment_db"]
candidates_collection = db["candidates"]
jobs_collection = db["jobs"]
crew_collection = db["recruitment_tasks"]
performance_collection = db["faculty_performance"]

# ------------------------------
# FastAPI Setup
# ------------------------------
app = FastAPI(title="Agentic AI Faculty Recruitment System")

# ------------------------------
# Pydantic Models
# ------------------------------
class Candidate(BaseModel):
    name: str
    email: str
    skills: List[str]
    experience: Optional[int] = 0
    position: Optional[str] = None

class Job(BaseModel):
    title: str
    description: str
    required_skills: List[str]
    min_experience: Optional[int] = 0

class RecruitmentTask(BaseModel):
    task_name: str
    candidate_id: str
    assigned_to: str
    status: str = "pending"  # pending, in_progress, completed

class FacultyPerformance(BaseModel):
    candidate_id: str
    performance_score: int  # 0-10
    development_plan: Optional[str] = None

# ------------------------------
# Helper: Convert ObjectId
# ------------------------------
def serialize_doc(doc) -> dict:
    return {
        "id": str(doc["_id"]),
        **{k: v for k, v in doc.items() if k != "_id"}
    }

# ------------------------------
# Routes
# ------------------------------

@app.get("/")
def home():
    return {"message": "Agentic AI Faculty Recruitment backend is running!"}

# ---------- Candidate Routes ----------
@app.post("/candidates")
def add_candidate(candidate: Candidate):
    result = candidates_collection.insert_one(candidate.dict())
    return {"id": str(result.inserted_id), "message": "Candidate added successfully"}

@app.get("/candidates")
def get_candidates():
    return [serialize_doc(c) for c in candidates_collection.find()]

@app.get("/candidates/{candidate_id}")
def get_candidate(candidate_id: str):
    candidate = candidates_collection.find_one({"_id": ObjectId(candidate_id)})
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return serialize_doc(candidate)

@app.put("/candidates/{candidate_id}")
def update_candidate(candidate_id: str, candidate: Candidate):
    result = candidates_collection.update_one(
        {"_id": ObjectId(candidate_id)},
        {"$set": candidate.dict()}
    )
    if result.modified_count == 1:
        return {"message": "Candidate updated successfully"}
    raise HTTPException(status_code=404, detail="Candidate not found")

@app.delete("/candidates/{candidate_id}")
def delete_candidate(candidate_id: str):
    result = candidates_collection.delete_one({"_id": ObjectId(candidate_id)})
    if result.deleted_count == 1:
        return {"message": "Candidate deleted successfully"}
    raise HTTPException(status_code=404, detail="Candidate not found")

# ---------- Job Routes ----------
@app.post("/jobs")
def add_job(job: Job):
    result = jobs_collection.insert_one(job.dict())
    return {"id": str(result.inserted_id), "message": "Job added successfully"}

@app.get("/jobs")
def get_jobs():
    return [serialize_doc(j) for j in jobs_collection.find()]

@app.post("/jobs/{job_id}/match")
def match_job_candidates(job_id: str):
    """Match candidates to a job using embeddings (dummy logic)."""
    job = jobs_collection.find_one({"_id": ObjectId(job_id)})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    candidates = list(candidates_collection.find())
    matches = match_candidates_to_job(job, candidates)  # from matching.py
    return {"job": serialize_doc(job), "matches": matches}

@app.get("/jobs/{job_id}/recommend")
def recommend_top_candidates(job_id: str):
    """Agentic recommendation: top candidates automatically."""
    job = jobs_collection.find_one({"_id": ObjectId(job_id)})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    candidates = list(candidates_collection.find())
    matches = match_candidates_to_job(job, candidates)
    top_candidates = sorted(matches, key=lambda x: x['score'], reverse=True)[:5]
    return {"job": serialize_doc(job), "top_candidates": top_candidates}

# ---------- AI Screening ----------
@app.post("/candidates/screen")
def screen_uploaded_resumes(resumes: List[str]):
    """Screen resumes using LangChain (simulated)."""
    results = screen_resumes(resumes)  # from langchain_agent.py
    return {"screening_results": results}

# ---------- Recruitment Tasks ----------
@app.post("/tasks")
def add_task(task: RecruitmentTask):
    result = crew_collection.insert_one(task.dict())
    return {"id": str(result.inserted_id), "message": "Task added successfully"}

@app.get("/tasks")
def get_tasks():
    tasks = list(crew_collection.find())
    return [serialize_doc(t) for t in tasks]

@app.put("/tasks/{task_id}")
def update_task(task_id: str, task: RecruitmentTask):
    result = crew_collection.update_one({"_id": ObjectId(task_id)}, {"$set": task.dict()})
    if result.modified_count == 1:
        return {"message": "Task updated successfully"}
    raise HTTPException(status_code=404, detail="Task not found")

# ---------- Performance Management ----------
@app.post("/performance")
def add_performance(perf: FacultyPerformance):
    existing = performance_collection.find_one({"candidate_id": perf.candidate_id})
    if existing:
        performance_collection.update_one({"candidate_id": perf.candidate_id}, {"$set": perf.dict()})
        return {"message": "Performance updated successfully"}
    else:
        performance_collection.insert_one(perf.dict())
        return {"message": "Performance added successfully"}

@app.get("/performance/{candidate_id}")
def get_performance(candidate_id: str):
    perf = performance_collection.find_one({"candidate_id": candidate_id})
    if not perf:
        raise HTTPException(status_code=404, detail="Performance record not found")
    return serialize_doc(perf)
