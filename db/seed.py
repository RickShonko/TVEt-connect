from datetime import datetime
from db.database import get_conn

def seed_if_empty():
    conn = get_conn()

    # skills
    skill_count = conn.execute("SELECT COUNT(*) AS c FROM skills").fetchone()["c"]
    if skill_count == 0:
        skills = [
            "Safety", "Wiring", "PLC", "AutoCAD", "CNC", "Python",
            "Networking", "Web Development", "HVAC", "Solar PV"
        ]
        conn.executemany("INSERT INTO skills(name) VALUES(?)", [(s,) for s in skills])

    # courses + units
    course_count = conn.execute("SELECT COUNT(*) AS c FROM courses").fetchone()["c"]
    if course_count == 0:
        courses = [
            ("Electrical Engineering", "Engineering", "Diploma",
             "Learn electrical installation, safety, control systems, and maintenance."),
            ("ICT", "Computing", "Certificate",
             "Learn networking basics, web systems, troubleshooting, and office productivity."),
            ("Mechatronics", "Engineering", "Diploma",
             "Mix of mechanical, electronics, PLC, automation, and robotics fundamentals.")
        ]
        conn.executemany(
            "INSERT INTO courses(name, department, level, description) VALUES(?,?,?,?)",
            courses
        )
        # add some units
        course_ids = conn.execute("SELECT id, name FROM courses").fetchall()
        for row in course_ids:
            cid = row["id"]
            cname = row["name"]
            units = []
            if "Electrical" in cname:
                units = [
                    ("Electrical Safety", "Hazards, PPE, standards, safe work procedures."),
                    ("Installation Practice", "Wiring methods, circuits, protection, testing."),
                    ("Industrial Control", "Contactors, relays, motor starters, basics of PLC.")
                ]
            elif cname == "ICT":
                units = [
                    ("Computer Networks", "LAN basics, IP addressing, routers, switches."),
                    ("Web Basics", "HTML/CSS/JS basics and simple web apps."),
                    ("Support & Troubleshooting", "Common hardware/software issues and fixes.")
                ]
            else:
                units = [
                    ("Automation & PLC", "PLC concepts, ladder logic, sensors/actuators."),
                    ("Electronics Fundamentals", "Components, circuits, measurements."),
                    ("Mechanical Systems", "Gears, bearings, motion systems and maintenance.")
                ]
            conn.executemany(
                "INSERT INTO course_units(course_id, unit_name, summary) VALUES(?,?,?)",
                [(cid, u, s) for (u, s) in units]
            )

    # sample employer + job (optional)
    # Keep empty for real use. Uncomment if you want demo data.
    conn.commit()
    conn.close()