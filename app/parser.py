# app/parser.py
import re
import spacy
from pdfminer.high_level import extract_text

nlp = spacy.load("en_core_web_sm")

def parse_resume(path, raw_bytes=None):
    try:
        text = extract_text(path)
    except Exception:
        text = ""
    if not text and raw_bytes:
        text = raw_bytes.decode(errors="ignore")

    doc = nlp(text[:10000])
    name, email, phone = None, None, None

    for ent in doc.ents:
        if ent.label_ == "PERSON" and not name:
            name = ent.text
    email_match = re.search(r"[\w\.-]+@[\w\.-]+", text)
    phone_match = re.search(r"\+?\d[\d\-\s]{7,}\d", text)
    if email_match:
        email = email_match.group(0)
    if phone_match:
        phone = phone_match.group(0)

    skills = [t.text.lower() for t in doc if t.text.lower() in {"python","ml","nlp","deep","keras"}]

    return {
        "name": name,
        "email": email,
        "phone": phone,
        "skills": list(set(skills)),
        "raw_text": text
    }
