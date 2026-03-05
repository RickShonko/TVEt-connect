from db.database import get_conn

def get_student_id_for_user(user_id: int):
    conn = get_conn()
    row = conn.execute("SELECT id FROM students WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    return row["id"] if row else None

def compute_matches_for_student(student_id: int, limit: int = 20):
    """
    Returns list of dict:
    {job_id, title, company, location, job_type, score (0..1), reasons[]}
    """
    conn = get_conn()

    # student skills
    sskills = conn.execute("""
        SELECT sk.id AS skill_id, sk.name, ss.level
        FROM student_skills ss
        JOIN skills sk ON sk.id = ss.skill_id
        WHERE ss.student_id = ?
    """, (student_id,)).fetchall()
    student_skill_map = {r["skill_id"]: (r["name"], r["level"]) for r in sskills}

    # student county (for small bonus)
    st = conn.execute("SELECT county FROM students WHERE id=?", (student_id,)).fetchone()
    student_county = (st["county"] or "").strip().lower() if st else ""

    jobs = conn.execute("""
        SELECT j.*, c.name AS company_name
        FROM jobs j
        JOIN companies c ON c.id = j.company_id
        ORDER BY j.created_at DESC
        LIMIT 200
    """).fetchall()

    results = []
    for job in jobs:
        reqs = conn.execute("""
            SELECT js.skill_id, js.weight, sk.name
            FROM job_skills js
            JOIN skills sk ON sk.id = js.skill_id
            WHERE js.job_id = ?
        """, (job["id"],)).fetchall()

        if not reqs:
            # if no skills listed, low confidence score
            base_score = 0.15
            reasons = ["No required skills listed (ask employer to add skills)."]
        else:
            total_w = sum(r["weight"] for r in reqs)
            matched_w = 0
            reasons = []
            for r in reqs:
                sid = r["skill_id"]
                w = r["weight"]
                if sid in student_skill_map:
                    matched_w += w
                    sname, lvl = student_skill_map[sid]
                    reasons.append(f"Matched: {sname} (your level {lvl}/5, weight {w})")
                else:
                    reasons.append(f"Missing: {r['name']} (weight {w})")

            base_score = matched_w / total_w if total_w > 0 else 0.0

        # location bonus
        job_loc = (job["location"] or "").strip().lower()
        loc_bonus = 0.05 if (student_county and job_loc and student_county in job_loc) else 0.0

        score = min(1.0, base_score + loc_bonus)

        results.append({
            "job_id": job["id"],
            "title": job["title"],
            "company": job["company_name"],
            "location": job["location"] or "",
            "job_type": job["job_type"],
            "score": score,
            "reasons": reasons[:6],  # keep short
            "deadline": job["deadline"] or ""
        })

    results.sort(key=lambda x: x["score"], reverse=True)
    conn.close()
    return results[:limit]