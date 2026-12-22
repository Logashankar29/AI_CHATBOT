"""Reliable KEC FAQ retrieval.

For strong FAQ matches, return the stored database answer directly. This avoids
letting a small local language model rewrite, refuse, or distort correct college
information. Unknown topics receive a clear, topic-aware fallback.
"""

import re
from collections import Counter
from math import log

STOP_WORDS = set("""a an the is are was were be been being do does did can could would should
what where when why who whom which how i me my we our you your please tell explain give
about for of to in on at by from with and or it this that these those college kec student
students campus information please""".split())

SYNONYMS = {
    "hostel": {"accommodation", "stay", "room", "rooms", "dorm", "dormitory", "residence", "boarding", "lodging"},
    "transport": {"bus", "buses", "route", "routes", "pickup", "pickups", "commute", "travel"},
    "admission": {"admissions", "joining", "join", "enroll", "enrol", "enrolment", "application", "apply"},
    "contact": {"phone", "telephone", "number", "call", "email", "mail", "reach"},
    "location": {"address", "place", "situated", "located", "map", "directions"},
    "portal": {"website", "login", "kms", "dashboard", "online"},
    "examination": {"exam", "exams", "test", "timetable", "schedule", "result", "marks", "date", "dates"},
    "attendance": {"present", "absent", "percentage", "attend"},
    "scholarship": {"scholarships", "financial", "aid", "stipend", "fee-waiver"},
    "department": {"branch", "branches", "stream", "streams"},
    "course": {"courses", "degree", "degrees", "program", "programs", "programme", "programmes", "btech"},
    "library": {"books", "borrow", "reading", "study", "issue"},
    "facilities": {"amenities", "infrastructure", "services"},
    "helpdesk": {"help", "support", "assistance", "problem", "issue", "complaint", "technical"},
    "certificate": {"bonafide", "bonafide-certificate", "document", "documents"},
    "faculty": {"faculties", "staff", "teacher", "teachers", "professor", "professors", "teaching", "hod", "lecturer", "lecturers"},
}
REVERSE = {word: canonical for canonical, words in SYNONYMS.items() for word in words}


def tokenize(text):
    text = str(text or "").lower().replace("&", " and ")
    text = re.sub(r"\bai\b", "artificial intelligence", text)
    text = re.sub(r"\bds\b", "data science", text)
    result = set()
    for word in re.findall(r"[a-z0-9]+", text):
        if len(word) < 2 or word in STOP_WORDS:
            continue
        result.add(word)
        if word in REVERSE:
            result.add(REVERSE[word])
    return result


def retrieve_faqs(question, faqs, limit=4):
    """Rank FAQ records with weighted overlap; question/category terms dominate."""
    q_tokens = tokenize(question)
    if not q_tokens or not faqs:
        return []

    docs, df = [], Counter()
    for faq in faqs:
        qt = tokenize(faq.get("question", ""))
        ct = tokenize(faq.get("category", ""))
        at = tokenize(faq.get("answer", ""))
        docs.append((faq, qt, ct, at, qt | ct | at))
        df.update(qt | ct | at)

    n = max(len(docs), 1)
    total = sum(1 + log((n + 1) / (df[t] + 1)) for t in q_tokens)
    ranked = []
    for faq, qt, ct, at, all_tokens in docs:
        weight = lambda tokens: sum(1 + log((n + 1) / (df[t] + 1)) for t in q_tokens & tokens)
        q_hit, c_hit, a_hit = weight(qt), weight(ct), weight(at)
        score = (0.78 * q_hit + 0.17 * c_hit + 0.05 * a_hit) / total if total else 0
        if "course" in q_tokens and "course" in qt:
            score += 0.30
        q_norm = re.sub(r"[^a-z0-9 ]", " ", str(question).lower()).strip()
        f_norm = re.sub(r"[^a-z0-9 ]", " ", str(faq.get("question", "")).lower()).strip()
        if q_norm and (q_norm in f_norm or f_norm in q_norm):
            score += 0.15
        ranked.append({"faq": faq, "score": min(score, 1.0), "matched": sorted(q_tokens & all_tokens)})
    return sorted(ranked, key=lambda x: x["score"], reverse=True)[:limit]


def _unknown_topic_reply(question):
    tokens = tokenize(question)
    if tokens & {"faculty", "staff", "teacher", "professor", "hod", "lecturer"}:
        return ("I don't yet have faculty profiles or faculty contact details in the KEC knowledge base. "
                "Which department are you asking about (for example, AIDS, CSE, ECE or Mechanical)? "
                "I can answer once reliable department or faculty information is added.",
                "Faculty information not yet available")
    if tokens & {"examination", "exam", "timetable", "schedule"}:
        return ("The knowledge base does not contain a current exam timetable. Please check the official student portal "
                "or the examination cell notice for the latest schedule.",
                "Exam timetable not in knowledge base")
    if tokens & {"hostel"}:
        return ("The FAQ says that KEC has separate hostels for boys and girls, but it does not contain room-allocation "
                "steps, availability or fees. Please contact the college office for those details.",
                "Hostel details partially available")
    if tokens & {"attendance"}:
        return ("The current FAQ advises students to check the student portal or contact their class tutor for attendance details. "
                "It does not provide a live attendance percentage.",
                "Attendance guidance")
    if tokens & {"scholarship"}:
        return ("The current FAQ advises students to contact the scholarship section or college office for eligibility, "
                "deadlines and required documents. Specific scholarship details are not stored yet.",
                "Scholarship guidance")
    return ("I couldn't find an FAQ entry that confidently answers this question. Please try a different wording or "
            "contact the relevant college office. The assistant will not guess missing college information.",
            "No confident FAQ match")


def find_best_answer(question, faqs):
    """Return the best matching FAQ answer, never an unrelated AI-generated guess."""
    query = str(question or "").strip()
    if not query:
        return "Please enter a question about Kongu Engineering College.", "No question provided"
    if not faqs:
        return "The KEC knowledge base is empty. Please add college FAQ information first.", "Knowledge base empty"

    matches = retrieve_faqs(query, faqs)
    if not matches or matches[0]["score"] < 0.25:
        return _unknown_topic_reply(query)

    best = matches[0]
    answer = str(best["faq"].get("answer", "")).strip()
    if not answer:
        return _unknown_topic_reply(query)
    category = best["faq"].get("category", "General")
    source_url = str(best["faq"].get("source_url", "") or "").strip()
    source_status = "reference URL recorded" if source_url else "no reference URL recorded"
    return answer, f"KEC FAQ · {category} · {source_status}"
