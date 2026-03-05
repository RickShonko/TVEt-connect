#!/usr/bin/env python3
"""
Add more courses (and optionally skills + units) to the existing SQLite DB
without deleting tvet_connect.db.

Run:
  python3 add_courses.py
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "tvet_connect.db"

MORE_SKILLS = [
    "Motor Rewinding", "Electronics", "Embedded Systems",
    "Graphic Design", "Video Editing", "Accounting Basics",
    "Customer Service", "Welding", "Plumbing", "Carpentry",
    "Refrigeration", "Cybersecurity", "Database", "Android",
    "Machine Learning", "Data Analysis", "Office Applications"
]

MORE_COURSES = [
    # (name, department, level, description)
    ("Electrical Installation", "Engineering", "Certificate",
     "Learn electrical wiring, safety, domestic/commercial installation, testing and fault finding."),
    ("Plumbing Technology", "Construction", "Certificate",
     "Water supply, drainage, fittings, reading drawings, and safe installation practices."),
    ("Welding & Fabrication", "Engineering", "Certificate",
     "Arc/MIG welding, metal fabrication, measurement, finishing and workshop safety."),
    ("Carpentry & Joinery", "Construction", "Certificate",
     "Woodwork tools, joints, doors/windows, finishing, and construction drawings."),
    ("HVAC & Refrigeration", "Engineering", "Diploma",
     "Cooling systems, refrigeration cycles, servicing, troubleshooting and safety."),
    ("Solar PV Installation", "Energy", "Certificate",
     "Solar sizing, installation, wiring, batteries/inverters, maintenance and safety."),
    ("Motor Vehicle Mechanics", "Automotive", "Certificate",
     "Vehicle systems, servicing, diagnostics, engine basics and workshop practices."),
    ("Software Development", "Computing", "Diploma",
     "Python, databases, web apps, APIs, and practical software project work."),
    ("Cybersecurity", "Computing", "Diploma",
     "Security fundamentals, networks, risk, safe systems, and incident basics."),
    ("Accounting & Finance", "Business", "Certificate",
     "Bookkeeping, basic accounting, budgeting, and financial documents."),
    ("Graphic Design", "Creative", "Certificate",
     "Design principles, branding, posters, layout, and digital tools workflow."),
]

UNITS_BY_COURSE = {
    "Electrical Installation": [
        ("Electrical Safety", "Hazards, PPE, wiring standards, and safe work procedures."),
        ("Wiring & Circuits", "Lighting circuits, socket circuits, protection devices."),
        ("Testing & Fault Finding", "Continuity, insulation resistance, troubleshooting methods."),
    ],
    "Plumbing Technology": [
        ("Plumbing Tools & Safety", "Tools, PPE, site safety and materials handling."),
        ("Water Supply Systems", "Pipes, valves, fittings, installation and testing."),
        ("Drainage & Sanitation", "Drainage layouts, traps, venting, and inspections."),
    ],
    "Welding & Fabrication": [
        ("Workshop Safety", "PPE, handling gas/equipment, safe welding practices."),
        ("Arc/MIG Welding", "Welding techniques, joints, settings and finishing."),
        ("Fabrication & Measurement", "Reading drawings, measuring, cutting and assembly."),
    ],
    "Carpentry & Joinery": [
        ("Tools & Materials", "Hand/power tools, timber types, safety."),
        ("Joinery & Joints", "Common joints, doors/windows frames and fittings."),
        ("Finishing", "Sanding, varnishing, painting and quality checks."),
    ],
    "HVAC & Refrigeration": [
        ("Refrigeration Cycle", "Compressors, refrigerants, pressure/temperature basics."),
        ("Installation & Servicing", "Mounting, piping, evacuation, charging and testing."),
        ("Troubleshooting", "Common faults, diagnosis, and maintenance routines."),
    ],
    "Solar PV Installation": [
        ("PV System Basics", "Solar components, types of systems and safety."),
        ("Sizing & Design", "Load estimation, panel sizing, batteries and inverters."),
        ("Installation & Maintenance", "Mounting, wiring, testing and maintenance."),
    ],
    "Motor Vehicle Mechanics": [
        ("Engine Basics", "Engine components, servicing, lubricants and cooling."),
        ("Diagnostics", "Common faults, scan tools basics and repair workflow."),
        ("Brakes & Suspension", "Inspection, replacement and safety checks."),
    ],
    "Software Development": [
        ("Python Programming", "Programming basics, projects, and problem solving."),
        ("Databases", "SQLite/MySQL basics, queries, and data modeling."),
        ("Web Apps", "APIs, web fundamentals, and deployment basics."),
    ],
    "Cybersecurity": [
        ("Security Fundamentals", "Threats, vulnerabilities, safe behavior."),
        ("Network Security", "Firewalls, safe configs, basic monitoring."),
        ("Incident Basics", "Reporting, response steps, and backups."),
    ],
    "Accounting & Finance": [
        ("Bookkeeping", "Cashbook, receipts, and basic entries."),
        ("Budgeting", "Planning expenses, tracking and simple analysis."),
        ("Financial Documents", "Invoices, statements, and basic reporting."),
    ],
    "Graphic Design": [
        ("Design Principles", "Balance, contrast, hierarchy, alignment."),
        ("Branding", "Logos, colors, typography, and brand consistency."),
        ("Digital Workflow", "Posters, layouts, exporting for print/social."),
    ],
}

def connect():
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"{DB_PATH} not found. Run `streamlit run app.py` once to create the DB."
        )
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def ensure_skill(conn, skill_name: str) -> int:
    conn.execute("INSERT OR IGNORE INTO skills(name) VALUES(?)", (skill_name,))
    row = conn.execute("SELECT id FROM skills WHERE name=?", (skill_name,)).fetchone()
    return int(row["id"])

def ensure_course(conn, name: str, department: str, level: str, description: str) -> int:
    # Avoid duplicates by name+level+department (practical uniqueness)
    existing = conn.execute(
        "SELECT id FROM courses WHERE name=? AND department=? AND level=?",
        (name, department, level),
    ).fetchone()
    if existing:
        # optional: update description if changed
        conn.execute("UPDATE courses SET description=? WHERE id=?", (description, existing["id"]))
        return int(existing["id"])

    cur = conn.execute(
        "INSERT INTO courses(name, department, level, description) VALUES(?,?,?,?)",
        (name, department, level, description),
    )
    return int(cur.lastrowid)

def ensure_unit(conn, course_id: int, unit_name: str, summary: str):
    # prevent duplicates per course_id + unit_name
    existing = conn.execute(
        "SELECT id FROM course_units WHERE course_id=? AND unit_name=?",
        (course_id, unit_name),
    ).fetchone()
    if existing:
        conn.execute("UPDATE course_units SET summary=? WHERE id=?", (summary, existing["id"]))
        return

    conn.execute(
        "INSERT INTO course_units(course_id, unit_name, summary) VALUES(?,?,?)",
        (course_id, unit_name, summary),
    )

def main():
    conn = connect()
    added_courses = 0
    added_units = 0
    added_skills = 0

    # Add skills
    for s in MORE_SKILLS:
        before = conn.execute("SELECT 1 FROM skills WHERE name=?", (s,)).fetchone()
        ensure_skill(conn, s)
        after = conn.execute("SELECT 1 FROM skills WHERE name=?", (s,)).fetchone()
        if not before and after:
            added_skills += 1

    # Add courses + units
    for (name, dept, level, desc) in MORE_COURSES:
        existed = conn.execute(
            "SELECT 1 FROM courses WHERE name=? AND department=? AND level=?",
            (name, dept, level),
        ).fetchone()
        course_id = ensure_course(conn, name, dept, level, desc)
        if not existed:
            added_courses += 1

        for (unit_name, summary) in UNITS_BY_COURSE.get(name, []):
            unit_existed = conn.execute(
                "SELECT 1 FROM course_units WHERE course_id=? AND unit_name=?",
                (course_id, unit_name),
            ).fetchone()
            ensure_unit(conn, course_id, unit_name, summary)
            if not unit_existed:
                added_units += 1

    conn.commit()
    conn.close()

    print("✅ Done.")
    print(f"Skills added: {added_skills}")
    print(f"Courses added: {added_courses}")
    print(f"Units added:  {added_units}")
    print(f"DB: {DB_PATH}")

if __name__ == "__main__":
    main()