# matching.py

def match_candidates_to_job(job: dict, candidates: list[dict]) -> list[dict]:
    """
    Very simple rule-based candidate matching.
    Later, replace with embeddings or ML model.
    """
    required_skills = set(job.get("required_skills", []))
    min_experience = job.get("min_experience", 0)

    matches = []
    for c in candidates:
        candidate_skills = set(c.get("skills", []))
        candidate_exp = c.get("experience", 0)

        # Score based on skills & experience
        skill_match = len(required_skills.intersection(candidate_skills))
        exp_match = 1 if candidate_exp >= min_experience else 0
        score = skill_match + exp_match

        matches.append({
            "candidate_id": str(c["_id"]),
            "name": c.get("name"),
            "email": c.get("email"),
            "score": score,
            "matched_skills": list(required_skills.intersection(candidate_skills)),
            "enough_experience": candidate_exp >= min_experience
        })

    # Sort by score
    matches.sort(key=lambda x: x["score"], reverse=True)
    return matches
