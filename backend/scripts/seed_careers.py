"""Builds backend/data/india_careers.json, the curated Indian career catalogue.

Each career says which quiz streams can lead to it, which roadmap steps it uses,
the Indian entry route, an indicative salary, practical skills, matching strengths,
goal keywords and the closest Resume Studio role. Interest profiles (RIASEC) are
taken from O*NET at load time through the `soc` code; `code` is the fallback.

Usage: python -m backend.scripts.seed_careers
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "india_careers.json"

PCM, PCB, COM, ARTS = "science_pcm", "science_pcb", "commerce", "arts"
ANY12 = f"{PCM} {PCB} {COM} {ARTS}"
DIP = "dip_cs dip_it dip_aiml dip_mech dip_civil dip_ece dip_elec"
CAREERS: list[dict] = []


# Careers reached with a short skill course or ITI trade. They rank a little lower
# for students who have already finished Class 12 or a diploma.
SKILL_LEVEL = {"computer_operator", "beautician", "customer_service", "garment_technician", "patient_care_assistant"}


def c(id, title, domain, soc, code, streams, nodes, route, salary, strengths, skills, keywords, role=None):
    CAREERS.append({
        "id": id, "title": title, "domain": domain, "soc": soc, "code": code,
        "level": "skill" if domain == "Skilled Trades" or id in SKILL_LEVEL else "degree",
        "streams": streams.split(), "nodes": nodes.split(), "route": route, "salary": salary,
        "strengths": strengths.split(), "skills": skills, "keywords": keywords, "resume_role": role,
    })


# ------------------------------------------------------------------ technology
c("software_developer", "Software Developer", "Technology", "15-1252.00", "ICR",
  f"{PCM} dip_cs dip_it dip_aiml dip_ece", "a10_sci_pcm a12_btech a12_emerging a10_dip_cs a10_dip_it ad_dse ad_industry",
  "B.Tech/BE in CSE or IT (JEE Main / state CET), BCA + MCA, or Diploma CS → DSE", "₹4–12 LPA fresher",
  "programming problem_solving maths", ["Python or Java", "Data structures", "Git", "SQL"],
  ["software", "developer", "programmer", "coder", "sde", "app developer", "coding"], "Software Developer")
c("web_developer", "Full Stack / Web Developer", "Technology", "15-1254.00", "CIA",
  f"{PCM} {COM} dip_cs dip_it dip_aiml", "a10_sci_pcm a12_btech a12_bsc a10_dip_cs a10_dip_it ad_dse ad_industry",
  "B.Tech, BCA or B.Sc CS, or Diploma IT/CS, plus a portfolio of live projects", "₹3.5–10 LPA",
  "programming design problem_solving", ["HTML & CSS", "JavaScript", "React", "Node.js"],
  ["web", "full stack", "frontend", "backend", "website"], "Full Stack Developer")
c("data_scientist", "Data Scientist", "Technology", "15-2051.00", "ICA",
  f"{PCM} dip_aiml dip_cs", "a10_sci_pcm a12_emerging a12_btech a12_bsc a10_dip_aiml ad_dse",
  "B.Tech AI & Data Science, or B.Sc Statistics / Maths, then projects or an M.Sc", "₹6–15 LPA",
  "maths programming problem_solving numbers", ["Python", "Statistics", "Machine learning", "SQL"],
  ["data science", "data scientist", "big data"], "Data Scientist")
c("ai_ml_engineer", "AI / ML Engineer", "Technology", "15-1221.00", "ICR",
  f"{PCM} dip_aiml dip_cs dip_it", "a10_sci_pcm a12_emerging a12_btech a10_dip_aiml ad_dse",
  "B.Tech CSE (AI & ML) via JEE Main / state CET, or Diploma AI & ML → DSE", "₹6–18 LPA",
  "maths programming problem_solving", ["Python", "Machine learning", "Deep learning", "PyTorch / TensorFlow"],
  ["ai", "artificial intelligence", "ml", "machine learning", "deep learning", "chatgpt"], "AI/ML Engineer")
c("data_analyst", "Data Analyst", "Technology", "15-2041.00", "CIE",
  f"{PCM} {COM} dip_cs dip_it dip_aiml", "a12_bsc a12_bcom a12_bba a12_emerging a10_dip_aiml ad_industry",
  "B.Sc Statistics/CS, BCA, B.Com or BBA (Analytics) plus Excel, SQL and Power BI", "₹3.5–8 LPA",
  "numbers maths problem_solving", ["Excel", "SQL", "Power BI / Tableau", "Statistics"],
  ["data analyst", "analytics", "business analyst", "excel"], "Data Analyst")
c("cyber_security", "Cyber Security Analyst", "Technology", "15-1212.00", "CIR",
  f"{PCM} dip_cs dip_it", "a10_sci_pcm a12_emerging a12_btech a10_dip_it a10_dip_cs ad_dse ad_industry",
  "B.Tech CSE (Cyber Security) or Diploma IT, plus CEH / CompTIA Security+ certification", "₹5–14 LPA",
  "programming problem_solving", ["Networking", "Linux", "Ethical hacking", "Security tools"],
  ["cyber", "security", "hacker", "hacking", "ethical hacker"], "Information Technology")
c("network_admin", "Network & Systems Administrator", "Technology", "15-1244.00", "CRI",
  f"{PCM} dip_cs dip_it dip_ece", "a10_dip_it a10_dip_cs a10_dip_ece ad_industry ad_dse a12_btech",
  "Diploma IT/CS or B.Tech, plus CCNA and cloud certifications", "₹3–7 LPA",
  "hands_on problem_solving programming", ["Networking", "Linux", "Windows Server", "CCNA"],
  ["network", "system administrator", "sysadmin", "cloud"], "Information Technology")
c("it_support", "IT Support Engineer", "Technology", "15-1232.00", "CRI",
  f"{PCM} dip_cs dip_it dip_ece iti vocational", "a10_iti a10_dip_it a10_dip_cs ad_industry ad_apprentice",
  "Diploma IT/CS or ITI COPA, plus a hardware & networking course", "₹2–4.5 LPA",
  "hands_on problem_solving communication", ["Hardware troubleshooting", "Windows", "Networking basics", "Customer handling"],
  ["it support", "technical support", "helpdesk", "hardware", "computer repair"], "Information Technology")
c("game_designer", "Game Designer / Developer", "Technology", "15-1255.01", "AIE",
  f"{PCM} {ARTS} {COM} dip_cs dip_it dip_aiml", "a12_design a12_btech a12_emerging a10_dip_cs",
  "B.Des Game Design (UCEED, NID DAT) or B.Tech CSE, plus a Unity / Unreal portfolio", "₹3.5–10 LPA",
  "design creativity programming", ["Unity or Unreal", "C#", "Game design", "Storytelling"],
  ["game", "gaming", "game designer", "game developer", "esports"], "Software Developer")
c("ui_ux_designer", "UI / UX Designer", "Design & Arts", "15-1255.00", "AIC",
  f"{PCM} {ARTS} {COM} dip_cs dip_it dip_aiml", "a12_design a12_arts_ba a12_btech a10_dip_it",
  "B.Des Interaction / Communication Design (UCEED, NID DAT) or any degree plus a UI/UX portfolio", "₹4–12 LPA",
  "design creativity communication", ["Figma", "Wireframing", "User research", "Prototyping"],
  ["ui", "ux", "product designer", "app design", "interface"], "Graphic / UI Designer")
c("it_project_manager", "IT Project / Product Manager", "Technology", "15-1299.09", "ECI",
  f"{PCM} {COM} dip_cs dip_it dip_aiml", "a12_btech a12_bba a12_mtech ad_dse",
  "B.Tech or BCA, a few years of experience, then an MBA or PMP / Scrum certification", "₹8–20 LPA (with experience)",
  "leadership communication problem_solving", ["Agile & Scrum", "Jira", "Stakeholder management", "Product thinking"],
  ["project manager", "product manager", "scrum master", "team lead"], "Business Development")

# ---------------------------------------------------------------- engineering
c("mechanical_engineer", "Mechanical Engineer", "Engineering", "17-2141.00", "RIC",
  f"{PCM} dip_mech", "a10_sci_pcm a12_btech a10_dip_mech ad_dse ad_industry",
  "B.Tech Mechanical (JEE Main / state CET) or Diploma Mechanical → DSE", "₹3.5–8 LPA",
  "maths hands_on problem_solving science", ["AutoCAD", "SolidWorks", "Thermodynamics", "Manufacturing"],
  ["mechanical", "machine design", "mechanical engineer"], "Mechanical Engineer")
c("automobile_engineer", "Automobile / EV Engineer", "Engineering", "17-3027.01", "RIC",
  f"{PCM} dip_mech", "a10_sci_pcm a12_btech a10_dip_mech ad_dse ad_industry",
  "B.Tech Automobile / Mechanical or Diploma Automobile / Mechanical → DSE", "₹3–7 LPA",
  "hands_on maths problem_solving", ["Vehicle systems", "CATIA", "EV technology", "Diagnostics"],
  ["automobile", "automotive", "car", "ev", "electric vehicle", "vehicle"], "Mechanical Engineer")
c("civil_engineer", "Civil Engineer", "Engineering", "17-2051.00", "RIC",
  f"{PCM} dip_civil", "a10_sci_pcm a12_btech a10_dip_civil ad_dse ad_ssc_je ad_state_je",
  "B.Tech Civil (JEE Main / state CET) or Diploma Civil → DSE or SSC JE", "₹3–7 LPA",
  "maths hands_on problem_solving", ["AutoCAD", "STAAD.Pro", "Surveying", "Estimation"],
  ["civil", "structural", "building", "infrastructure"], "Civil Engineer")
c("site_engineer", "Site / Construction Engineer", "Engineering", "11-9021.00", "ERC",
  f"{PCM} dip_civil", "a10_dip_civil ad_industry ad_dse a12_btech",
  "Diploma or B.Tech Civil; start as a site supervisor with a contractor", "₹2.5–6 LPA",
  "hands_on leadership problem_solving", ["Site supervision", "Estimation & costing", "Quantity surveying", "AutoCAD"],
  ["site engineer", "construction", "contractor", "builder"], "Civil Engineer")
c("architect", "Architect", "Engineering", "17-1011.00", "ARI",
  f"{PCM} dip_civil", "a10_sci_pcm a12_design a10_dip_civil",
  "B.Arch (5 years) via NATA or JEE Main Paper 2", "₹4–10 LPA",
  "design maths creativity", ["AutoCAD", "Revit", "SketchUp", "Design studio"],
  ["architect", "architecture", "building design"], "Civil Engineer")
c("urban_planner", "Urban / Town Planner", "Engineering", "19-3051.00", "IEC",
  PCM, "a10_sci_pcm a12_design",
  "B.Plan via JEE Main Paper 2 (Planning), or M.Plan after B.Arch / B.Tech Civil", "₹4–8 LPA",
  "design problem_solving leadership", ["GIS", "AutoCAD", "Urban design", "Policy analysis"],
  ["urban planning", "town planner", "smart city", "city planning"], "Civil Engineer")
c("electrical_engineer", "Electrical Engineer", "Engineering", "17-2071.00", "RIC",
  f"{PCM} dip_elec", "a10_sci_pcm a12_btech a10_dip_elec ad_dse ad_state_je ad_ssc_je",
  "B.Tech Electrical or Diploma Electrical → DSE, or JE exams (MSEB, SSC JE)", "₹3.5–8 LPA",
  "maths science hands_on problem_solving", ["Circuit analysis", "PLC", "Power systems", "AutoCAD Electrical"],
  ["electrical", "power", "electrical engineer", "msedcl", "mseb"], "Electrical Engineer")
c("electronics_engineer", "Electronics & Telecom Engineer", "Engineering", "17-2072.00", "RIC",
  f"{PCM} dip_ece", "a10_sci_pcm a12_btech a10_dip_ece ad_dse ad_rrb_je",
  "B.Tech ECE / E&TC or Diploma E&TC → DSE", "₹3.5–9 LPA",
  "maths science programming hands_on", ["Embedded C", "Microcontrollers", "PCB design", "IoT"],
  ["electronics", "embedded", "vlsi", "iot", "telecom", "chip"], "Electronics Engineer")
c("robotics_engineer", "Robotics & Automation Engineer", "Engineering", "17-2199.08", "RIC",
  f"{PCM} dip_ece dip_mech dip_aiml dip_cs", "a10_sci_pcm a12_emerging a12_btech a10_dip_ece ad_dse",
  "B.Tech Robotics / Mechatronics / ECE, or a relevant diploma → DSE", "₹4–12 LPA",
  "programming hands_on maths", ["ROS", "Python", "Arduino", "Control systems"],
  ["robotics", "robot", "mechatronics", "automation", "drone"], "Electronics Engineer")
c("aerospace_engineer", "Aerospace Engineer", "Engineering", "17-2011.00", "IRC",
  PCM, "a10_sci_pcm a12_btech",
  "B.Tech Aerospace / Aeronautical (JEE Advanced for IITs, IIST for ISRO)", "₹5–12 LPA",
  "maths science problem_solving", ["Aerodynamics", "MATLAB", "CATIA", "CFD"],
  ["aerospace", "aeronautical", "aircraft", "isro", "rocket", "space"], "Mechanical Engineer")
c("chemical_engineer", "Chemical Engineer", "Engineering", "17-2041.00", "RIC",
  PCM, "a10_sci_pcm a12_btech",
  "B.Tech Chemical (JEE Main / state CET)", "₹4–9 LPA",
  "science maths problem_solving", ["Process design", "Aspen Plus", "Thermodynamics", "Plant safety"],
  ["chemical", "process", "petroleum", "refinery"], "Mechanical Engineer")
c("renewable_engineer", "Renewable Energy Engineer", "Engineering", "17-2199.11", "RIC",
  f"{PCM} dip_elec dip_mech", "a10_sci_pcm a12_btech a10_dip_elec ad_dse ad_industry",
  "B.Tech or Diploma Electrical / Mechanical plus solar PV training (NISE, Skill India)", "₹3–8 LPA",
  "science hands_on problem_solving", ["Solar PV design", "Power systems", "AutoCAD", "Energy audit"],
  ["solar", "renewable", "green energy", "wind energy", "clean energy"], "Electrical Engineer")
c("quality_engineer", "Quality / Production Engineer", "Engineering", "17-2112.00", "CIR",
  f"{PCM} dip_mech dip_elec dip_ece", "a10_dip_mech a12_btech ad_industry ad_dse",
  "Diploma or B.Tech Mechanical / Production, plus Six Sigma / Lean certification", "₹3–7 LPA",
  "problem_solving numbers hands_on", ["Quality control", "Six Sigma", "Lean manufacturing", "Excel"],
  ["quality", "production", "industrial", "manufacturing", "six sigma"], "Mechanical Engineer")
c("junior_engineer", "Junior Engineer (Govt: SSC, RRB, State)", "Government & Defence", "17-3022.00", "RCI",
  f"{PCM} dip_civil dip_mech dip_elec dip_ece dip_cs dip_it", "ad_ssc_je ad_rrb_je ad_state_je a10_dip_civil a10_dip_mech a10_dip_elec",
  "Engineering diploma or B.Tech → SSC JE, RRB JE or state JE / PSU exams", "Pay Level 6 (₹35,400+ basic per month)",
  "maths problem_solving numbers", ["Branch fundamentals", "Reasoning", "General awareness", "Mock tests"],
  ["junior engineer", "je", "government job", "govt job", "railway", "ssc", "psu", "sarkari"], "Diploma Engineer (Fresher)")
c("draughtsman", "CAD Draughtsman", "Engineering", "17-3011.00", "RCA",
  "dip_civil dip_mech iti vocational", "a10_iti a10_dip_civil a10_dip_mech ad_industry ad_apprentice",
  "ITI Draughtsman (Civil / Mechanical) or a diploma, plus AutoCAD certification", "₹2–4.5 LPA",
  "design hands_on", ["AutoCAD", "Technical drawing", "Revit", "Measurements"],
  ["draughtsman", "draftsman", "drafter", "cad", "drawing"], "Diploma Engineer (Fresher)")
c("surveyor", "Land / Quantity Surveyor", "Engineering", "17-1022.00", "CRI",
  f"{PCM} dip_civil iti", "a10_dip_civil a10_iti ad_industry ad_ssc_je",
  "Diploma Civil or ITI Surveyor, plus Total Station / GIS training", "₹2.5–5 LPA",
  "maths numbers hands_on", ["Total Station", "AutoCAD", "Estimation", "GIS"],
  ["surveyor", "survey", "quantity surveyor", "estimation", "gis"], "Civil Engineer")

# ------------------------------------------------------------ skilled trades
c("electrician", "Electrician", "Skilled Trades", "47-2111.00", "RCI",
  "iti vocational dip_elec", "a10_iti a10_vocational ad_apprentice ad_industry",
  "ITI Electrician (2 years, NCVT) → apprenticeship → wireman / electrician licence", "₹1.8–4 LPA (more as a contractor)",
  "hands_on problem_solving", ["House & industrial wiring", "Safety", "Troubleshooting", "Electrical panels"],
  ["electrician", "wiring", "wireman"], "Diploma Engineer (Fresher)")
c("auto_mechanic", "Automobile Mechanic / Service Technician", "Skilled Trades", "49-3023.00", "RCI",
  "iti vocational dip_mech", "a10_iti a10_vocational ad_apprentice ad_industry",
  "ITI Mechanic Motor Vehicle → apprenticeship at a company service centre", "₹1.8–4 LPA",
  "hands_on problem_solving", ["Engine diagnostics", "Servicing", "EV basics", "Customer handling"],
  ["mechanic", "bike", "car repair", "service technician", "garage"], "Diploma Engineer (Fresher)")
c("cnc_machinist", "CNC Machinist / Fitter", "Skilled Trades", "51-4041.00", "RCI",
  "iti vocational dip_mech", "a10_iti ad_apprentice ad_industry a10_dip_mech",
  "ITI Fitter / Machinist or Diploma Mechanical, plus an apprenticeship (NAPS)", "₹1.8–4 LPA",
  "hands_on numbers", ["CNC programming", "Machining", "Measuring instruments", "Workshop safety"],
  ["cnc", "machinist", "fitter", "turner", "factory"], "Diploma Engineer (Fresher)")
c("welder", "Welder / Fabricator", "Skilled Trades", "51-4121.00", "RCI",
  "iti vocational", "a10_iti ad_apprentice ad_industry",
  "ITI Welder (1 year) plus certification; shipyards, construction and jobs abroad", "₹1.8–4 LPA",
  "hands_on", ["Arc welding", "MIG / TIG welding", "Blueprint reading", "Safety"],
  ["welder", "welding", "fabrication", "fabricator"], "Diploma Engineer (Fresher)")
c("ac_technician", "AC & Refrigeration Technician", "Skilled Trades", "49-9021.00", "RCI",
  "iti vocational dip_mech dip_elec", "a10_iti a10_vocational ad_apprentice ad_industry",
  "ITI Refrigeration & Air-Conditioning Mechanic (2 years)", "₹1.8–4 LPA",
  "hands_on problem_solving", ["HVAC systems", "Refrigerant handling", "Electrical basics", "Servicing"],
  ["ac", "air conditioning", "refrigeration", "hvac"], "Diploma Engineer (Fresher)")
c("plumber", "Plumber", "Skilled Trades", "47-2152.00", "RCI",
  "iti vocational", "a10_iti a10_vocational ad_apprentice",
  "ITI Plumber (1 year) or an NSQF plumbing course", "₹1.5–3.5 LPA (more self-employed)",
  "hands_on", ["Pipe fitting", "Sanitary installation", "Leak repair", "Reading drawings"],
  ["plumber", "plumbing"], None)
c("electronics_repair", "Electronics & Mobile Repair Technician", "Skilled Trades", "49-2022.00", "RCI",
  "iti vocational dip_ece", "a10_iti a10_vocational ad_industry ad_apprentice",
  "ITI Electronics Mechanic or an NSQF mobile-repair course", "₹1.5–3.5 LPA (more self-employed)",
  "hands_on problem_solving", ["Soldering", "Circuit repair", "Diagnostics", "Customer handling"],
  ["mobile repair", "electronics repair", "tv repair", "technician"], "Diploma Engineer (Fresher)")
c("solar_technician", "Solar PV Technician", "Skilled Trades", "47-2231.00", "RCI",
  "iti vocational dip_elec", "a10_vocational a10_iti ad_apprentice ad_industry",
  "Suryamitra course (NISE) or ITI Electrician plus solar training", "₹1.8–3.5 LPA",
  "hands_on science", ["Solar panel installation", "Wiring", "Safety", "Maintenance"],
  ["solar technician", "solar panel", "suryamitra"], "Diploma Engineer (Fresher)")
c("computer_operator", "Computer Operator / Data Entry", "Business & Finance", "43-9021.00", "CRE",
  f"iti vocational {COM} {ARTS}", "a10_iti a10_vocational ad_industry",
  "ITI COPA (1 year) or a computer course with good typing speed", "₹1.5–3 LPA",
  "numbers", ["MS Office", "Typing", "Tally", "Data entry"],
  ["computer operator", "data entry", "copa", "typing", "office assistant"], None)
c("instrument_technician", "Instrumentation Technician", "Engineering", "17-3023.00", "RIC",
  "iti dip_ece dip_elec", "a10_iti a10_dip_ece a10_dip_elec ad_apprentice ad_industry",
  "ITI Instrument Mechanic or Diploma Instrumentation / E&TC → process plants, refineries and power stations", "₹2.5–5 LPA",
  "hands_on problem_solving science", ["Calibration", "Sensors & transmitters", "PLC basics", "Process control"],
  ["instrumentation", "instrument mechanic", "calibration", "plant technician"], "Electronics Engineer")
c("garment_technician", "Tailor / Garment Technician", "Design & Arts", "51-6052.00", "RAC",
  "iti vocational", "a10_iti a10_vocational ad_apprentice ad_industry",
  "ITI Sewing Technology or Fashion Design & Technology trade → garment units or your own boutique", "₹1.5–3.5 LPA (more with a boutique)",
  "creativity hands_on design", ["Pattern cutting", "Sewing machines", "Garment finishing", "Measurements"],
  ["tailor", "tailoring", "garment", "boutique", "stitching", "dress making"], None)
c("patient_care_assistant", "Patient Care / General Duty Assistant", "Healthcare", "31-1131.00", "SRC",
  "vocational iti", "a10_vocational a10_iti ad_industry",
  "NSQF General Duty Assistant course (Healthcare Sector Skill Council), then hospital or home-care jobs", "₹1.5–3 LPA",
  "communication teamwork hands_on", ["Patient care", "First aid", "Hygiene", "Vital signs"],
  ["patient care", "general duty assistant", "ward assistant", "home care", "caretaker"], "Healthcare / Nursing")
c("iti_instructor", "ITI / Polytechnic Instructor", "Education & Social", "25-1194.00", "SRI",
  f"iti {DIP}", "a10_iti ad_industry ad_dse",
  "ITI or diploma + Craft Instructor Training (CITS) at an NSTI; B.Tech / M.Tech for polytechnic lecturer posts", "₹3–6 LPA (government pay is higher)",
  "communication teamwork hands_on", ["Trade / branch skills", "Lesson planning", "Workshop demonstration", "Assessment"],
  ["instructor", "craft instructor", "polytechnic lecturer", "teacher", "teaching"], "Teacher / Trainer")
c("industrial_designer", "Product / Industrial Designer", "Design & Arts", "27-1021.00", "ARI",
  f"{PCM} {ARTS} {COM} dip_mech dip_ece dip_elec dip_civil", "a12_design ad_dse a10_dip_mech",
  "B.Des Product / Industrial Design via UCEED, NID DAT or CEED; diploma holders can apply to B.Des", "₹4–10 LPA",
  "design creativity hands_on", ["Sketching", "CAD (SolidWorks / Fusion 360)", "Prototyping", "Design thinking"],
  ["product designer", "industrial designer", "product design", "furniture design"], "Graphic / UI Designer")
c("technical_writer", "Technical Writer", "Media & Communication", "27-3042.00", "CAI",
  f"{PCM} {ARTS} {COM} {DIP}", "ad_industry a12_arts_ba a12_btech",
  "Any degree or diploma in a technical field, plus writing samples (manuals, how-to guides)", "₹3.5–8 LPA",
  "communication creativity programming", ["Documentation", "Markdown / DITA", "Diagrams", "Editing"],
  ["technical writer", "documentation", "manual"], "Content Writer / Journalist")

# ------------------------------------------------------------------ healthcare
c("doctor", "Doctor (MBBS)", "Healthcare", "29-1216.00", "ISR",
  PCB, "a10_sci_pcb a12_mbbs",
  "NEET-UG → MBBS (5.5 years incl. internship) → NEET-PG for MD / MS", "₹8–20 LPA after MBBS (higher after PG)",
  "science communication problem_solving", ["Biology", "Patient care", "Diagnosis", "Empathy"],
  ["doctor", "mbbs", "physician", "surgeon", "medical"], "Healthcare / Nursing")
c("dentist", "Dentist (BDS)", "Healthcare", "29-1021.00", "IRS",
  PCB, "a10_sci_pcb a12_mbbs",
  "NEET-UG → BDS (5 years) → MDS", "₹4–10 LPA",
  "science hands_on communication", ["Oral anatomy", "Clinical procedures", "Patient care", "Hand skills"],
  ["dentist", "bds", "dental"], "Healthcare / Nursing")
c("veterinarian", "Veterinary Doctor", "Healthcare", "29-1131.00", "RIC",
  PCB, "a10_sci_pcb a12_mbbs",
  "NEET-UG → B.V.Sc & A.H. (5.5 years)", "₹4–8 LPA",
  "science hands_on", ["Animal anatomy", "Diagnosis", "Surgery basics", "Animal handling"],
  ["vet", "veterinary", "animal doctor", "animals"], "Healthcare / Nursing")
c("nurse", "Nurse", "Healthcare", "29-1141.00", "SCI",
  PCB, "a10_sci_pcb a12_pharm",
  "B.Sc Nursing (4 years, state / AIIMS entrance) or GNM diploma", "₹3–6 LPA (higher abroad)",
  "science communication teamwork", ["Patient care", "First aid", "Medication", "Infection control"],
  ["nurse", "nursing", "gnm", "staff nurse"], "Healthcare / Nursing")
c("pharmacist", "Pharmacist", "Healthcare", "29-1051.00", "ISC",
  f"{PCB} {PCM}", "a10_sci_pcb a12_pharm a10_dip_pharm",
  "D.Pharm (2 years) or B.Pharm (4 years) via state CET; register with the State Pharmacy Council", "₹2.5–6 LPA",
  "science numbers", ["Pharmacology", "Drug dispensing", "Regulatory basics", "Patient counselling"],
  ["pharmacist", "pharmacy", "b.pharm", "d.pharm", "medical store", "pharma"], "Healthcare / Nursing")
c("physiotherapist", "Physiotherapist", "Healthcare", "29-1123.00", "SIR",
  PCB, "a10_sci_pcb a12_pharm",
  "BPT (4.5 years) via state CET or merit", "₹3–6 LPA",
  "science hands_on communication", ["Anatomy", "Exercise therapy", "Rehabilitation", "Patient care"],
  ["physiotherapist", "physio", "sports injury", "rehabilitation"], "Healthcare / Nursing")
c("lab_technician", "Medical Lab Technologist", "Healthcare", "29-2011.00", "IRC",
  PCB, "a10_sci_pcb a12_pharm a12_bsc",
  "DMLT (2 years) or B.Sc Medical Laboratory Technology", "₹2–4.5 LPA",
  "science numbers", ["Sample testing", "Lab equipment", "Pathology basics", "Accuracy"],
  ["lab technician", "pathology", "dmlt", "laboratory"], "Healthcare / Nursing")
c("radiology_tech", "Radiology / Imaging Technologist", "Healthcare", "29-2034.00", "RCI",
  PCB, "a10_sci_pcb a12_pharm a12_bsc",
  "B.Sc Radiology / Medical Imaging Technology", "₹2.5–5 LPA",
  "science hands_on", ["X-ray & CT operation", "Radiation safety", "Patient positioning", "Anatomy"],
  ["radiology", "x-ray", "mri", "ct scan", "imaging"], "Healthcare / Nursing")
c("dietitian", "Dietitian / Nutritionist", "Healthcare", "29-1031.00", "SIE",
  PCB, "a10_sci_pcb a12_bsc a12_pharm",
  "B.Sc Food & Nutrition or Dietetics → M.Sc", "₹2.5–6 LPA",
  "science communication", ["Nutrition science", "Diet planning", "Counselling", "Food safety"],
  ["dietitian", "nutritionist", "nutrition", "diet"], "Healthcare / Nursing")
c("hospital_admin", "Hospital / Healthcare Administrator", "Healthcare", "11-9111.00", "ECS",
  f"{PCB} {COM}", "a10_sci_pcb a12_bba a12_pharm",
  "BHA or BBA Hospital Management → MHA / MBA Healthcare", "₹4–9 LPA",
  "leadership communication numbers", ["Hospital operations", "Healthcare laws", "Budgeting", "Team management"],
  ["hospital administrator", "healthcare management", "hospital manager"], "Business Development")
c("medical_rep", "Medical Representative", "Business & Finance", "41-4011.00", "ECI",
  f"{PCB} {PCM}", "a10_sci_pcb a12_pharm a12_bsc",
  "B.Pharm or B.Sc, then joining a pharma company's sales team", "₹2.5–6 LPA + incentives",
  "communication leadership science", ["Product knowledge", "Doctor relations", "Negotiation", "Reporting"],
  ["medical representative", "mr", "pharma sales"], "Sales")

# ------------------------------------------------------------ science & research
c("research_scientist", "Research Scientist (Physics / Chemistry)", "Science & Research", "19-2012.00", "IRC",
  PCM, "a10_sci_pcm a12_bsc",
  "B.Sc or BS-MS (IISER Aptitude Test, NEST, CUET-UG) → M.Sc → PhD (CSIR-NET / GATE)", "₹6–12 LPA (ISRO, BARC, DRDO scientist posts)",
  "science maths problem_solving", ["Physics / Chemistry", "Lab methods", "Data analysis", "Scientific writing"],
  ["scientist", "research", "physics", "chemistry", "isro", "drdo", "barc"], None)
c("biotechnologist", "Biotechnologist / Life Scientist", "Science & Research", "19-1029.02", "ICR",
  f"{PCB} {PCM}", "a10_sci_pcb a12_bsc a12_btech",
  "B.Sc or B.Tech Biotechnology → M.Sc → research (CSIR-NET, GATE)", "₹3–7 LPA",
  "science problem_solving", ["Lab techniques", "PCR", "Bioinformatics", "Research methods"],
  ["biotech", "biotechnology", "genetics", "microbiology", "life science"], None)
c("forensic_scientist", "Forensic Scientist", "Science & Research", "19-4092.00", "IRC",
  f"{PCB} {PCM}", "a12_bsc",
  "B.Sc Forensic Science (e.g. National Forensic Sciences University) → M.Sc", "₹3–7 LPA",
  "science problem_solving", ["Crime-scene analysis", "Chemistry", "Lab methods", "Report writing"],
  ["forensic", "crime lab", "crime scene", "investigation"], None)
c("environmental_scientist", "Environmental Scientist", "Science & Research", "19-2041.00", "IRC",
  f"{PCM} {PCB}", "a12_bsc",
  "B.Sc Environmental Science → M.Sc", "₹3–6 LPA",
  "science problem_solving", ["Field sampling", "Environmental laws", "GIS", "Data analysis"],
  ["environment", "climate", "ecology", "pollution", "sustainability"], None)
c("agriculture_officer", "Agriculture Officer / Agronomist", "Science & Research", "19-1013.00", "IRC",
  f"{PCB} {PCM}", "a12_bsc",
  "B.Sc Agriculture (ICAR via CUET-UG or state CET) → state Agriculture Officer exams", "₹3–7 LPA",
  "science hands_on", ["Crop science", "Soil testing", "Farm management", "Field work"],
  ["agriculture", "farming", "agronomy", "horticulture", "krishi"], None)
c("actuary", "Actuary", "Business & Finance", "15-2011.00", "CIE",
  f"{PCM} {COM}", "a12_bsc a12_bcom",
  "Graduation in Maths / Statistics plus Institute of Actuaries of India exams (start with ACET)", "₹6–20 LPA",
  "maths numbers problem_solving", ["Probability", "Statistics", "Excel", "Risk modelling"],
  ["actuary", "actuarial", "insurance maths"], "Finance")

# ----------------------------------------------------------- business & finance
c("chartered_accountant", "Chartered Accountant (CA)", "Business & Finance", "13-2011.00", "CEI",
  f"{COM} {ARTS} {PCM}", "a10_commerce a12_ca a12_bcom",
  "CA Foundation → Intermediate → Articleship → Final (ICAI)", "₹7–15 LPA when newly qualified",
  "numbers maths problem_solving", ["Accounting", "Taxation & GST", "Auditing", "Tally"],
  ["ca", "chartered accountant", "audit", "auditor", "tax consultant"], "Finance / Accounting")
c("company_secretary", "Company Secretary (CS)", "Business & Finance", "13-1041.00", "CEI",
  f"{COM} {ARTS} {PCM}", "a10_commerce a12_cs a12_bcom",
  "CSEET → CS Executive → CS Professional (ICSI)", "₹4–10 LPA",
  "communication numbers", ["Company law", "Compliance", "Corporate governance", "Drafting"],
  ["company secretary", "icsi", "compliance", "corporate law"], "Legal Associate")
c("accountant", "Accountant / Tax Assistant", "Business & Finance", "43-3031.00", "CEI",
  f"{COM} vocational", "a10_commerce a12_bcom a10_vocational",
  "B.Com plus Tally and GST certification", "₹2.5–5 LPA",
  "numbers", ["Tally", "GST", "Excel", "Bookkeeping"],
  ["accountant", "accounts", "tally", "gst", "bookkeeping"], "Finance / Accounting")
c("financial_analyst", "Financial / Investment Analyst", "Business & Finance", "13-2051.00", "CEI",
  f"{COM} {PCM}", "a10_commerce a12_bcom a12_bba a12_mtech",
  "B.Com, BBA or B.Sc → CFA or MBA Finance", "₹4–10 LPA",
  "numbers maths problem_solving", ["Financial modelling", "Excel", "Valuation", "Accounting"],
  ["financial analyst", "investment", "stock market", "equity", "finance", "investment banker"], "Finance")
c("banker", "Bank Officer (PO / Clerk)", "Business & Finance", "13-2072.00", "CES",
  ANY12, "a12_bcom a12_arts_ba a12_bsc a12_bba",
  "Any graduation → IBPS PO / Clerk, SBI PO or RBI Grade B exams", "₹4.5–8 LPA (PO)",
  "numbers communication", ["Quantitative aptitude", "Reasoning", "Banking awareness", "English"],
  ["bank", "banking", "ibps", "sbi", "bank po", "clerk"], "Finance")
c("marketing_manager", "Marketing Manager", "Business & Finance", "11-2021.00", "ECI",
  f"{COM} {ARTS} {PCM}", "a10_commerce a12_bba a12_bcom a12_arts_ba a12_mtech",
  "BBA, BMS or B.Com → MBA Marketing (CAT, MAT, state CET)", "₹4–12 LPA",
  "communication leadership creativity", ["Market research", "Branding", "Digital marketing", "Presentation"],
  ["marketing", "brand manager", "advertising"], "Digital Marketing")
c("digital_marketer", "Digital Marketing Specialist", "Media & Communication", "13-1161.01", "ECI",
  f"{COM} {ARTS} {PCM} vocational", "a12_bba a12_arts_ba a12_bcom a10_vocational",
  "Any degree plus Google / Meta digital-marketing certifications and live projects", "₹3–7 LPA",
  "communication creativity numbers", ["SEO", "Social media", "Google Ads", "Analytics"],
  ["digital marketing", "seo", "social media", "influencer", "content creator", "youtuber"], "Digital Marketing")
c("hr_manager", "HR Manager", "Business & Finance", "13-1071.00", "ECS",
  f"{COM} {ARTS}", "a12_bba a12_arts_ba a12_mtech",
  "BBA or BA Psychology → MBA HR", "₹3.5–8 LPA",
  "communication leadership teamwork", ["Recruitment", "Payroll", "Labour laws", "Employee relations"],
  ["hr", "human resource", "recruiter", "talent acquisition"], "HR")
c("sales_executive", "Sales / Business Development Executive", "Business & Finance", "41-4012.00", "ECS",
  f"{COM} {ARTS} {PCM} vocational {DIP}", "a12_bba a12_bcom a10_vocational ad_industry",
  "Any degree or diploma; BBA / MBA helps you grow faster", "₹3–7 LPA + incentives",
  "communication leadership", ["Negotiation", "CRM", "Lead generation", "Presentation"],
  ["sales", "business development", "bde", "marketing executive"], "Sales")
c("entrepreneur", "Entrepreneur / Startup Founder", "Business & Finance", "11-1011.00", "ECS",
  f"{ANY12} {DIP} iti vocational", "a12_bba a12_bcom ad_industry a10_vocational",
  "Any degree or skill (BBA or B.Tech helps) plus Startup India support, incubators and college E-Cells", "Varies widely",
  "leadership communication creativity", ["Business planning", "Sales", "Finance basics", "Networking"],
  ["entrepreneur", "business", "startup", "founder", "own business", "businessman"], "Business Development")
c("supply_chain", "Logistics & Supply Chain Executive", "Business & Finance", "11-3071.04", "ECR",
  f"{COM} {PCM} dip_mech", "a12_bba a12_bcom ad_industry",
  "BBA / B.Com (Logistics) → MBA Operations", "₹3–7 LPA",
  "numbers problem_solving leadership", ["Inventory management", "SAP / ERP", "Logistics planning", "Excel"],
  ["logistics", "supply chain", "operations", "warehouse"], "Business Development")
c("economist", "Economist", "Science & Research", "19-3011.00", "ICE",
  f"{ARTS} {COM} {PCM}", "a10_arts a12_arts_ba a12_bsc",
  "BA / B.Sc Economics (via CUET-UG) → MA → Indian Economic Service (UPSC) or research", "₹5–12 LPA",
  "maths numbers problem_solving", ["Econometrics", "Statistics", "Policy analysis", "Excel"],
  ["economist", "economics", "economy"], "Data Analyst")
c("hotel_manager", "Hotel & Hospitality Manager", "Hospitality & Services", "11-9081.00", "ESC",
  f"{ANY12} vocational", "a12_bba a10_vocational",
  "B.Sc Hospitality & Hotel Administration via NCHM JEE (IHMs)", "₹2.5–6 LPA",
  "communication leadership teamwork", ["Guest service", "Front office", "Food & beverage", "Operations"],
  ["hotel", "hospitality", "hotel management", "resort"], None)
c("chef", "Chef", "Hospitality & Services", "35-1011.00", "ERC",
  f"vocational iti {ARTS} {COM}", "a10_vocational a12_bba",
  "Diploma / degree in Culinary Arts or Hotel Management (NCHM JEE)", "₹2–5 LPA",
  "creativity hands_on", ["Cooking techniques", "Food safety", "Menu planning", "Kitchen management"],
  ["chef", "cook", "culinary", "bakery", "baker"], None)
c("event_manager", "Event Manager", "Hospitality & Services", "13-1121.00", "ECS",
  f"{COM} {ARTS} vocational", "a12_bba a12_arts_ba a10_vocational",
  "BBA / BMS in Event Management or a diploma, plus hands-on event experience", "₹2.5–6 LPA",
  "leadership communication creativity", ["Planning", "Vendor management", "Budgeting", "Client handling"],
  ["event", "wedding planner", "event management"], None)

# ---------------------------------------------------------- law & government
c("lawyer", "Lawyer / Advocate", "Law & Government", "23-1011.00", "ECI",
  ANY12, "a10_arts a10_commerce a12_law",
  "5-year BA LLB / BBA LLB via CLAT (NLUs), AILET or state CET; or a 3-year LLB after graduation", "₹3–10 LPA (top firms pay much more)",
  "communication problem_solving leadership", ["Legal research", "Drafting", "Argumentation", "Case law"],
  ["lawyer", "advocate", "law", "legal", "llb", "judge", "clat"], "Legal Associate")
c("civil_servant", "Civil Services (IAS / IPS / IFS)", "Law & Government", "11-1031.00", "ESI",
  ANY12, "a10_arts a12_arts_ba a12_bsc a12_bcom a12_btech",
  "Any graduation → UPSC Civil Services Exam (Prelims, Mains, Interview)", "Pay Level 10 (₹56,100+ basic per month)",
  "leadership communication problem_solving", ["Current affairs", "Essay writing", "Polity & history", "Ethics"],
  ["ias", "ips", "ifs", "upsc", "civil services", "collector", "government officer"], None)
c("govt_officer", "Government Officer (SSC CGL / State PSC)", "Law & Government", "43-9061.00", "CES",
  ANY12, "a12_arts_ba a12_bcom a12_bsc",
  "Any graduation → SSC CGL, state PSC (e.g. MPSC) or other recruitment exams", "Pay Level 4–8",
  "numbers problem_solving", ["Quantitative aptitude", "Reasoning", "General awareness", "English"],
  ["ssc", "cgl", "government job", "govt job", "sarkari", "mpsc", "tax inspector"], None)
c("police_officer", "Police Officer", "Government & Defence", "33-3051.00", "RCE",
  ANY12, "a12_arts_ba a12_defence a12_bsc",
  "State police recruitment (constable / SI) after 12th or graduation; DSP via state PSC; IPS via UPSC", "₹3.5–8 LPA",
  "leadership hands_on teamwork", ["Physical fitness", "Law basics", "Reasoning", "Communication"],
  ["police", "inspector", "sub inspector", "constable", "cop"], None)
c("defence_officer", "Defence Officer (Army / Navy / Air Force)", "Government & Defence", None, "RES",
  f"{PCM} {ARTS} {COM}", "a10_sci_pcm a12_defence",
  "NDA after 12th (UPSC; PCM needed for Navy and Air Force) or CDS / AFCAT after graduation → SSB interview", "Lieutenant: Pay Level 10 (₹56,100+ basic per month)",
  "leadership teamwork hands_on", ["Physical fitness", "Leadership", "Mathematics", "General awareness"],
  ["army", "navy", "air force", "defence", "nda", "soldier", "military"], None)
c("policy_analyst", "Policy Analyst / Political Scientist", "Law & Government", "19-3094.00", "IAE",
  f"{ARTS} {COM}", "a10_arts a12_arts_ba",
  "BA Political Science (via CUET-UG) → MA (e.g. JNU, DU) → think tanks, research or civil services", "₹4–9 LPA",
  "communication problem_solving", ["Research", "Policy writing", "Data analysis", "Public speaking"],
  ["politics", "policy", "political science", "think tank", "politician"], "Content Writer / Journalist")

# --------------------------------------------------------------- design & arts
c("graphic_designer", "Graphic Designer", "Design & Arts", "27-1024.00", "ACE",
  f"{ARTS} {COM} {PCM} {PCB} vocational", "a10_arts a12_design a12_arts_ba a10_vocational",
  "B.Des / BFA Applied Art (NID DAT, UCEED, CUET-UG) or a design diploma, plus a portfolio", "₹2.5–7 LPA",
  "design creativity", ["Photoshop", "Illustrator", "Typography", "Branding"],
  ["graphic designer", "graphic design", "logo", "poster", "designer"], "Graphic / UI Designer")
c("fashion_designer", "Fashion Designer", "Design & Arts", "27-1022.00", "ARE",
  f"{ARTS} {COM} {PCM} {PCB} vocational", "a10_arts a12_design a10_vocational",
  "B.Des Fashion via NIFT, NID or Pearl Academy entrance tests", "₹3–8 LPA",
  "design creativity", ["Fashion illustration", "Pattern making", "Textiles", "CLO3D"],
  ["fashion", "clothing", "nift", "apparel", "stylist", "boutique"], "Graphic / UI Designer")
c("interior_designer", "Interior Designer", "Design & Arts", "27-1025.00", "ARC",
  f"{ARTS} {COM} {PCM} dip_civil iti vocational", "a10_arts a12_design a10_dip_civil a10_iti a10_vocational",
  "B.Des / B.Sc Interior Design, a diploma in interior design, or the ITI Interior Design & Decoration trade", "₹3–7 LPA",
  "design creativity hands_on", ["AutoCAD", "SketchUp", "3ds Max", "Space planning"],
  ["interior", "interior design", "home decor"], "Graphic / UI Designer")
c("animator", "Animator / VFX Artist", "Design & Arts", "27-1014.00", "ARC",
  f"{ARTS} {COM} {PCM} vocational", "a10_arts a12_design a12_arts_ba a10_vocational",
  "B.Des Animation (NID) or B.Sc Animation & VFX, plus a showreel", "₹3–7 LPA",
  "design creativity programming", ["Blender / Maya", "After Effects", "Storyboarding", "3D modelling"],
  ["animation", "animator", "vfx", "3d", "cartoon", "anime"], "Graphic / UI Designer")
c("fine_artist", "Fine Artist / Illustrator", "Design & Arts", "27-1013.00", "AIR",
  ARTS, "a10_arts a12_design",
  "BFA (Bachelor of Fine Arts), e.g. Sir JJ School of Art, MSU Baroda, College of Art Delhi", "₹2–6 LPA (freelance varies)",
  "creativity design", ["Drawing", "Painting", "Digital illustration", "Art history"],
  ["artist", "painting", "painter", "fine arts", "sculptor", "illustrator", "drawing"], "Graphic / UI Designer")
c("photographer", "Photographer", "Design & Arts", "27-4021.00", "RAC",
  f"{ARTS} {COM} vocational", "a10_vocational a12_arts_ba a12_design",
  "A diploma or degree in photography, or any degree plus a strong portfolio", "₹2–6 LPA (freelance varies)",
  "creativity hands_on", ["Camera handling", "Lighting", "Lightroom", "Editing"],
  ["photographer", "photography", "camera", "wedding photography"], None)
c("film_maker", "Film Maker / Director", "Media & Communication", "27-2012.00", "AEC",
  f"{ARTS} {COM} {PCM} {PCB}", "a10_arts a12_arts_ba a12_design",
  "BA Mass Media / Film Studies, FTII or SRFTI courses, and work as an assistant on sets", "₹3–10 LPA (varies widely)",
  "creativity leadership communication", ["Scriptwriting", "Direction", "Cinematography", "Editing"],
  ["film", "director", "cinema", "movie", "filmmaker", "bollywood"], "Content Writer / Journalist")
c("video_editor", "Video Editor", "Media & Communication", "27-4032.00", "ACR",
  f"{ARTS} {COM} {PCM} vocational", "a12_arts_ba a10_vocational a12_design",
  "Any degree plus a video-editing course (Premiere Pro, DaVinci Resolve)", "₹2.5–6 LPA",
  "creativity design", ["Premiere Pro", "DaVinci Resolve", "After Effects", "Storytelling"],
  ["video editor", "video editing", "youtube", "reels"], "Graphic / UI Designer")
c("musician", "Musician / Singer", "Design & Arts", "27-2042.00", "AES",
  f"{ARTS} vocational", "a10_arts a12_arts_ba",
  "BA / BPA Music and years of training (classical or contemporary)", "Varies widely",
  "creativity", ["Vocal / instrument skill", "Music theory", "Performance", "Recording software"],
  ["music", "singer", "musician", "composer", "band"], None)
c("actor", "Actor / Performing Artist", "Design & Arts", "27-2011.00", "AES",
  ARTS, "a10_arts a12_arts_ba",
  "BA Theatre / Performing Arts or National School of Drama, plus workshops and auditions", "Varies widely",
  "creativity communication", ["Acting", "Voice & diction", "Movement", "Improvisation"],
  ["actor", "acting", "theatre", "drama", "actress"], None)

# ------------------------------------------------------ media & communication
c("journalist", "Journalist / News Reporter", "Media & Communication", "27-3023.00", "AIE",
  ANY12, "a10_arts a12_arts_ba",
  "BA Journalism & Mass Communication (e.g. IIMC; CUET-UG or college tests)", "₹3–7 LPA",
  "communication creativity", ["Reporting", "Writing", "Editing", "Video storytelling"],
  ["journalist", "journalism", "news", "reporter", "news anchor", "mass media"], "Content Writer / Journalist")
c("content_writer", "Content Writer / Copywriter", "Media & Communication", "27-3043.00", "AEC",
  f"{ANY12} vocational", "a10_arts a12_arts_ba",
  "BA English / Mass Communication or any degree, plus a writing portfolio and SEO basics", "₹2.5–6 LPA",
  "communication creativity", ["Writing", "SEO", "Editing", "Research"],
  ["writer", "content", "blogger", "author", "copywriter", "writing"], "Content Writer / Journalist")
c("pr_specialist", "Public Relations Specialist", "Media & Communication", "27-3031.00", "EAS",
  f"{ARTS} {COM}", "a12_arts_ba a12_bba",
  "BA Mass Communication / PR → MBA Communications", "₹3–7 LPA",
  "communication leadership", ["Media relations", "Writing", "Event coordination", "Social media"],
  ["public relations", "pr", "corporate communication"], "Digital Marketing")
c("translator", "Translator / Interpreter", "Media & Communication", "27-3091.00", "CAS",
  ARTS, "a10_arts a12_arts_ba",
  "BA in a foreign language (e.g. JNU, DU, EFLU) plus language certification", "₹3–8 LPA",
  "communication", ["Foreign language", "Translation tools", "Writing", "Cultural knowledge"],
  ["translator", "interpreter", "foreign language", "german", "japanese", "french"], "Content Writer / Journalist")

# ------------------------------------------------------- education & social
c("teacher", "Teacher / Lecturer", "Education & Social", "25-2031.00", "SAE",
  ANY12, "a12_arts_ba a12_bsc a12_bcom",
  "Graduation → B.Ed (2 years) or 4-year ITEP → CTET / state TET; NET / SET for college lecturer", "₹3–7 LPA (government pay is higher)",
  "communication teamwork", ["Subject knowledge", "Lesson planning", "Classroom management", "Assessment"],
  ["teacher", "teaching", "professor", "lecturer", "tutor", "b.ed"], "Teacher / Trainer")
c("corporate_trainer", "Corporate / Technical Trainer", "Education & Social", "13-1151.00", "SIC",
  f"{COM} {ARTS} {PCM} {DIP}", "a12_bba ad_industry a12_arts_ba",
  "A degree or diploma in your field, work experience, then a training certification", "₹3–7 LPA",
  "communication teamwork leadership", ["Presentation", "Instructional design", "Subject expertise", "Coaching"],
  ["trainer", "corporate trainer", "technical trainer", "coach"], "Teacher / Trainer")
c("psychologist", "Psychologist / Counsellor", "Education & Social", "19-3033.00", "SIC",
  f"{ARTS} {PCB} {COM} {PCM}", "a10_arts a12_arts_ba a12_bsc",
  "BA / B.Sc Psychology → MA / M.Sc → M.Phil Clinical Psychology (RCI) for clinical practice", "₹3–8 LPA",
  "communication teamwork problem_solving", ["Counselling", "Psychological assessment", "Research methods", "Empathy"],
  ["psychologist", "psychology", "counsellor", "therapist", "mental health"], "Teacher / Trainer")
c("career_counsellor", "Career / School Counsellor", "Education & Social", "21-1012.00", "SCE",
  f"{ARTS} {COM} {PCB}", "a12_arts_ba",
  "BA Psychology → MA Counselling Psychology or a career-counselling certification", "₹3–6 LPA",
  "communication teamwork", ["Counselling", "Aptitude testing", "Career information", "Listening"],
  ["career counsellor", "school counsellor", "guidance"], "Teacher / Trainer")
c("social_worker", "Social Worker / NGO Professional", "Education & Social", "21-1021.00", "SCI",
  f"{ARTS} {COM} {PCB}", "a10_arts a12_arts_ba",
  "BSW → MSW (e.g. TISS, Delhi School of Social Work)", "₹2.5–6 LPA",
  "communication teamwork leadership", ["Community work", "Case management", "Programme planning", "Field research"],
  ["social work", "ngo", "social worker", "community", "social service"], None)
c("archaeologist", "Archaeologist / Historian", "Science & Research", "19-3091.00", "IAR",
  ARTS, "a10_arts a12_arts_ba",
  "BA History → MA Archaeology / Ancient History → ASI or museum roles", "₹3–7 LPA",
  "problem_solving communication", ["Research", "Field excavation", "Documentation", "History"],
  ["history", "archaeology", "archaeologist", "museum", "heritage"], None)

# ------------------------------------------------------ aviation & services
c("pilot", "Commercial Pilot", "Aviation & Marine", "53-2011.00", "RCE",
  PCM, "a10_sci_pcm a12_defence",
  "12th PCM → DGCA Class 1 medical → CPL training at a flying school (200 hours), or Air Force via NDA / AFCAT", "₹10–25 LPA after type rating",
  "science maths hands_on leadership", ["Navigation", "Meteorology", "Aviation rules", "Flight hours"],
  ["pilot", "aviation", "airline", "flying", "aeroplane"], None)
c("merchant_navy", "Merchant Navy Officer", "Aviation & Marine", "53-5021.00", "RCE",
  PCM, "a10_sci_pcm a12_btech",
  "12th PCM (60%+) → IMU-CET → B.Sc Nautical Science or B.Tech Marine Engineering", "₹6–15 LPA (higher at sea)",
  "hands_on science teamwork", ["Navigation", "Ship operations", "STCW safety", "Marine engineering"],
  ["merchant navy", "ship", "marine", "sailor", "seafarer"], None)
c("cabin_crew", "Cabin Crew / Flight Attendant", "Aviation & Marine", "53-2031.00", "SEC",
  f"{ANY12} vocational", "a10_vocational a12_bba",
  "12th any stream plus a cabin-crew course and airline recruitment drives", "₹3–7 LPA",
  "communication teamwork", ["Customer service", "Safety procedures", "Grooming", "Languages"],
  ["cabin crew", "air hostess", "flight attendant", "steward"], None)
c("fitness_trainer", "Fitness Trainer / Sports Coach", "Hospitality & Services", "39-9031.00", "SRE",
  f"{ANY12} vocational iti", "a10_vocational a12_arts_ba",
  "B.P.Ed / BPES, or a certified fitness-trainer course (NSQF, Skill India)", "₹2–5 LPA (more as a personal trainer)",
  "hands_on leadership teamwork", ["Exercise science", "Coaching", "Nutrition basics", "First aid"],
  ["fitness", "gym trainer", "sports", "coach", "athlete", "cricket", "yoga"], "Teacher / Trainer")
c("beautician", "Beauty & Makeup Artist", "Hospitality & Services", "39-5091.00", "AES",
  f"vocational iti {ARTS} {COM}", "a10_vocational a10_iti",
  "NSQF beauty & wellness course (Skill India), the ITI Cosmetology trade or a cosmetology diploma", "₹1.5–4 LPA (more freelance)",
  "creativity hands_on communication", ["Makeup", "Hair styling", "Skin care", "Client service"],
  ["beautician", "makeup", "salon", "hair stylist", "cosmetology"], None)
c("customer_service", "Customer Service / BPO Executive", "Hospitality & Services", "43-4051.00", "CES",
  f"{ANY12} vocational", "a10_vocational ad_industry",
  "12th or graduation plus good communication; NSQF retail / BFSI courses help", "₹1.8–3.5 LPA",
  "communication teamwork", ["Communication", "CRM tools", "Problem solving", "English"],
  ["customer service", "bpo", "call centre", "call center", "retail"], None)
c("travel_executive", "Travel & Tourism Executive", "Hospitality & Services", "41-3041.00", "ECS",
  f"{ARTS} {COM} vocational", "a10_vocational a12_bba a12_arts_ba",
  "BBA / BA Travel & Tourism or an NSQF tourism course", "₹2–5 LPA",
  "communication leadership", ["Itinerary planning", "Booking systems", "Customer service", "Geography"],
  ["travel", "tourism", "tour guide", "travel agent"], None)


VALID_STREAMS = {PCM, PCB, COM, ARTS, "iti", "vocational", *DIP.split()}


def build() -> dict:
    ids = [x["id"] for x in CAREERS]
    assert len(ids) == len(set(ids)), "duplicate career ids"
    for x in CAREERS:
        bad = set(x["streams"]) - VALID_STREAMS
        assert not bad, f"{x['id']}: unknown streams {bad}"
        assert len(x["code"]) == 3 and set(x["code"]) <= set("RIASEC"), f"{x['id']}: bad code"
    return {"schema_version": "1.0", "generated": date.today().isoformat(),
            "note": "Curated for Indian students. Routes and salaries are indicative; verify on official portals.",
            "count": len(CAREERS), "careers": CAREERS}


def main() -> Path:
    OUT.write_text(json.dumps(build(), indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"[ok] wrote {OUT} ({len(CAREERS)} careers)")
    return OUT


if __name__ == "__main__":
    main()
    sys.exit(0)
