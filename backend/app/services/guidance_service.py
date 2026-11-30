"""Onboarding quiz scoring and personalised dashboard payload.

Careers come from the curated Indian catalogue (india_careers.json). A career is
only suggested when the student's stream can lead to it. Interest profiles
(RIASEC) are taken from O*NET through each career's SOC code.
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from backend.app.config import DATA_DIR
from backend.app.services.resume_service import skill_bank
from backend.app.services.roadmap_service import normalize_stream, roadmap_service

CAREERS_FILE = DATA_DIR / "india_careers.json"
ONET_FILE = DATA_DIR / "onet_skills.json"

QUIZ = {
    "stages": [
        {"id": "after_10th", "label": "I have passed (or am in) Class 10"},
        {"id": "after_12th", "label": "I have passed (or am in) Class 12"},
        {"id": "after_diploma", "label": "I have a Diploma / am in Diploma"},
    ],
    "streams": {
        "after_10th": [
            {"id": "science_pcm", "label": "Science (PCM)"}, {"id": "science_pcb", "label": "Science (PCB)"},
            {"id": "commerce", "label": "Commerce"}, {"id": "arts", "label": "Arts"},
            {"id": "diploma", "label": "Diploma / Polytechnic"}, {"id": "iti", "label": "ITI"},
            {"id": "vocational", "label": "Vocational / Skills"},
        ],
        "after_12th": [
            {"id": "science_pcm", "label": "Science (PCM)"}, {"id": "science_pcb", "label": "Science (PCB)"},
            {"id": "commerce", "label": "Commerce"}, {"id": "arts", "label": "Arts"},
        ],
        "after_diploma": [
            {"id": "dip_cs", "label": "Computer Engg."}, {"id": "dip_it", "label": "Information Technology"},
            {"id": "dip_aiml", "label": "AI & ML / Data Science"}, {"id": "dip_mech", "label": "Mechanical"},
            {"id": "dip_civil", "label": "Civil"}, {"id": "dip_ece", "label": "Electronics & Telecom"},
            {"id": "dip_elec", "label": "Electrical"},
        ],
    },
    "interests": [
        {"id": "R", "label": "Hands-on", "hint": "Build, repair, operate machines or tools"},
        {"id": "I", "label": "Investigative", "hint": "Analyse, research, solve puzzles"},
        {"id": "A", "label": "Creative", "hint": "Design, write, create new things"},
        {"id": "S", "label": "Social", "hint": "Teach, help and care for people"},
        {"id": "E", "label": "Enterprising", "hint": "Lead, persuade, start ventures"},
        {"id": "C", "label": "Organised", "hint": "Work with data, records and processes"},
    ],
    "strengths": [
        {"id": "maths", "label": "Maths", "onet": ["Mathematics"]},
        {"id": "programming", "label": "Programming", "onet": ["Programming", "Systems Analysis"]},
        {"id": "problem_solving", "label": "Problem solving", "onet": ["Complex Problem Solving", "Critical Thinking"]},
        {"id": "communication", "label": "Communication", "onet": ["Speaking", "Active Listening", "Writing"]},
        {"id": "creativity", "label": "Creativity", "onet": ["Active Learning", "Critical Thinking"]},
        {"id": "leadership", "label": "Leadership", "onet": ["Coordination", "Persuasion", "Negotiation"]},
        {"id": "science", "label": "Science / Biology", "onet": ["Science"]},
        {"id": "design", "label": "Drawing & Design", "onet": ["Operations Analysis", "Critical Thinking"]},
        {"id": "hands_on", "label": "Hands-on building", "onet": ["Repairing", "Troubleshooting", "Equipment Maintenance"]},
        {"id": "numbers", "label": "Numbers & accounting", "onet": ["Mathematics", "Reading Comprehension"]},
        {"id": "teamwork", "label": "Teamwork", "onet": ["Social Perceptiveness", "Coordination"]},
    ],
}

INTEREST_LABELS = {i["id"]: i["label"] for i in QUIZ["interests"]}
STRENGTH_LABELS = {s["id"]: s["label"] for s in QUIZ["strengths"]}
STREAM_LABELS = {s["id"]: s["label"] for streams in QUIZ["streams"].values() for s in streams}
DIPLOMA_BRANCHES = {s["id"] for s in QUIZ["streams"]["after_diploma"]}

# Score weights. Weights of inputs the student left empty are spread over the others.
W_INTEREST, W_STRENGTH, W_GOAL = 0.5, 0.25, 0.25
MIN_EVIDENCE = 0.75        # interests alone can reach at most about 67%
SKILL_LEVEL_FACTOR = 0.85  # skill-course careers for students who already have 12th / a diploma
MAX_PER_DOMAIN = 3
TOP_N, MIN_SHOWN = 6, 3
MIN_SCORE, RELATIVE_CUTOFF = 0.30, 0.6  # hide weak matches below 30% or under 60% of the best one

# Stream-specific first steps; the first and last next actions come from the top careers.
STREAM_ACTIONS = {
    ("after_10th", "science_pcm"): "Shortlist junior colleges for 11th Science (PCM) and start JEE / MHT-CET basics in Class 11.",
    ("after_10th", "science_pcb"): "Shortlist junior colleges for 11th Science (PCB) and start NEET foundation in Class 11.",
    ("after_10th", "commerce"): "Pick 11th Commerce with Maths if you can; it keeps CA, economics and analytics careers open.",
    ("after_10th", "arts"): "Choose 11th Arts subjects that fit your goal (for example Psychology, Economics or Fine Arts) and start a portfolio if you like design.",
    ("after_10th", "diploma"): "Check which polytechnics near you offer your preferred branch and note the diploma CAP admission dates.",
    ("after_10th", "iti"): "Find a government ITI near you and compare trades (Electrician, Fitter, COPA) on the NCVT MIS portal.",
    ("after_10th", "vocational"): "Look up short NSQF courses in your chosen field on the Skill India Digital portal.",
    ("after_12th", "science_pcm"): "Note the JEE Main, MHT-CET and other entrance dates for your chosen courses and start weekly mock tests.",
    ("after_12th", "science_pcb"): "Register for NEET-UG and keep backup options such as B.Pharm, B.Sc Nursing and Biotech ready.",
    ("after_12th", "commerce"): "Decide between CA / CS registration and a B.Com or BBA via CUET-UG, and register before the deadlines.",
    ("after_12th", "arts"): "Check CUET-UG, CLAT and design entrance (NID, NIFT, UCEED) dates for the careers you like.",
}
STAGE_ACTIONS = {
    "after_10th": "Compare the 11th-12th streams and diploma options on the Roadmap Explorer.",
    "after_12th": "Shortlist 5 colleges for your course using the college finder.",
    "after_diploma": "Compare Direct Second Year (DSE) with SSC JE / RRB JE for your branch on the Roadmap Explorer.",
}

# Goal text -> Resume Studio role. Checked in order, so specific patterns come first.
ROLE_KEYWORDS = [
    (r"full.?stack|web dev|frontend|front-end|backend|website", "Full Stack Developer"),
    (r"\bai\b|artificial intelligence|machine learning|\bml\b|deep learning", "AI/ML Engineer"),
    (r"data scien", "Data Scientist"), (r"data analy|analytics|business analy", "Data Analyst"),
    (r"\bui\b|\bux\b|graphic|designer|design|animat|illustrat", "Graphic / UI Designer"),
    (r"journalis|writer|writing|content|author|reporter|news", "Content Writer / Journalist"),
    (r"digital market|marketing|\bseo\b|social media|influencer", "Digital Marketing"),
    (r"teach|professor|lecturer|tutor|trainer|coach", "Teacher / Trainer"),
    (r"nurs|doctor|medical|health|pharma|physio|hospital", "Healthcare / Nursing"),
    (r"\blaw\b|lawyer|advocate|legal|llb|judge", "Legal Associate"),
    (r"\bhr\b|human resource|recruit", "HR"),
    (r"\bsales\b|business development", "Sales"),
    (r"software|developer|programmer|coder|coding|computer|cyber|\bit\b", "Software Developer"),
    (r"mechanical|automobile|automotive|manufactur", "Mechanical Engineer"),
    (r"civil|construction|architect", "Civil Engineer"),
    (r"electrical|power", "Electrical Engineer"), (r"electronic|embedded|telecom|iot|robot", "Electronics Engineer"),
    (r"account|finance|\bca\b|bank|audit|tax", "Finance / Accounting"),
]
STREAM_DEFAULT_ROLE = {"dip_cs": "Software Developer", "dip_it": "Software Developer", "dip_aiml": "AI/ML Engineer",
                       "dip_mech": "Mechanical Engineer", "dip_civil": "Civil Engineer", "dip_ece": "Electronics Engineer",
                       "dip_elec": "Electrical Engineer", "science_pcm": "Software Developer", "commerce": "Finance / Accounting",
                       "science_pcb": "Healthcare / Nursing", "arts": "Content Writer / Journalist"}

STOPWORDS = {"i", "want", "to", "be", "a", "an", "the", "and", "or", "in", "of", "for", "become", "job", "career",
             "work", "my", "as", "good", "best", "field", "like", "get"}
GENERIC = {"engineer", "manager", "officer", "specialist", "executive", "technician", "designer", "analyst",
           "developer", "assistant", "professional", "expert", "worker"}


def _tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9+#.]+", text.lower()) if t not in STOPWORDS and len(t) > 1]


ACRONYMS = {"sql", "gst", "seo", "html", "css", "ui", "ux", "cad", "plc", "iot", "crm", "erp", "sap", "cpr", "oop",
            "api", "ci/cd", "vhdl", "pcb", "hr", "ms", "b.ed", "scc"}


SPECIAL_CASE = {"autocad": "AutoCAD", "solidworks": "SolidWorks", "javascript": "JavaScript", "typescript": "TypeScript",
                "node.js": "Node.js", "mongodb": "MongoDB", "numpy": "NumPy", "pandas": "pandas", "matlab": "MATLAB",
                "staad.pro": "STAAD.Pro", "pytorch": "PyTorch", "tensorflow": "TensorFlow", "scikit-learn": "scikit-learn",
                "github": "GitHub", "linkedin": "LinkedIn", "wordpress": "WordPress", "catia": "CATIA", "ansys": "ANSYS",
                "arduino": "Arduino", "figma": "Figma", "tally": "Tally", "power": "Power", "ms": "MS"}
SMALL_WORDS = {"and", "of", "for", "in", "to", "&", "or"}


def _pretty(skill: str) -> str:
    """Display form for lowercase skill-bank entries: 'rest api' -> 'REST API', 'estimation and costing' -> 'Estimation and costing'."""
    out = []
    for i, w in enumerate(skill.split()):
        low = w.lower()
        if low in SPECIAL_CASE:
            out.append(SPECIAL_CASE[low])
        elif low in ACRONYMS or low in {"rest", "bi", "ml", "ai"}:
            out.append(low.upper())
        elif i and low in SMALL_WORDS:
            out.append(low)
        else:
            out.append(w[:1].upper() + w[1:] if i == 0 else w)
    return " ".join(out)


def _vector_from_code(code: str) -> dict[str, float]:
    base = {k: 0.25 for k in "RIASEC"}
    for letter, value in zip(code, (0.9, 0.7, 0.55)):
        base[letter] = value
    return base


class GuidanceService:
    def __init__(self, path: Path = CAREERS_FILE, onet_path: Path = ONET_FILE):
        self.path, self.onet_path = path, onet_path
        self._stamp: tuple[float, float] = (0.0, 0.0)
        self._careers: list[dict] = []

    def careers(self) -> list[dict]:
        """Curated careers enriched with O*NET interest vectors (values between 0 and 1)."""
        stamp = tuple(p.stat().st_mtime if p.exists() else 0.0 for p in (self.path, self.onet_path))
        if stamp != self._stamp:
            raw = json.loads(self.path.read_text(encoding="utf-8")).get("careers", []) if self.path.exists() else []
            onet = {}
            if self.onet_path.exists():
                onet = {c["soc"]: c for c in json.loads(self.onet_path.read_text(encoding="utf-8")).get("careers", [])}
            careers = []
            for c in raw:
                o = onet.get(c.get("soc") or "")
                vec = {k: min(max(float(v), 0.0), 1.0) for k, v in (o["riasec"] if o else _vector_from_code(c["code"])).items()}
                top2 = "".join(k for k, _ in sorted(vec.items(), key=lambda kv: -kv[1])[:2])
                careers.append({**c, "riasec": vec, "top2": top2,
                                "hot_technologies": (o or {}).get("hot_technologies", [])[:4]})
            self._careers = careers
            self._stamp = stamp
        return self._careers

    @staticmethod
    def quiz() -> dict:
        return QUIZ

    # ---------------------------------------------------------------- scoring
    @staticmethod
    def eligible(career: dict, stream_key: str | None) -> bool:
        if not stream_key:
            return True
        if stream_key == "diploma":  # Class 10 student choosing "a diploma" in general
            return any(s in DIPLOMA_BRANCHES for s in career["streams"])
        return stream_key in career["streams"]

    @staticmethod
    def interest_fit(career: dict, letters: list[str]) -> float:
        if not letters:
            return 0.0
        weights = dict(zip(letters, (1.0, 0.8, 0.6)))
        mean = sum(career["riasec"].get(l, 0) * w for l, w in weights.items()) / sum(weights.values())
        overlap = len(set(career["top2"]) & set(letters)) / min(2, len(letters))
        return 0.6 * mean + 0.4 * overlap

    @staticmethod
    def goal_fit(career: dict, goal: str) -> float:
        goal_l = goal.lower().strip()
        if not goal_l:
            return 0.0
        phrases = [career["title"].lower()] + [k.lower() for k in career["keywords"]]
        # Whole-word match of the title or a specific keyword ("ca", "full stack"); generic words like
        # "developer" or "engineer" alone are not enough to call it the student's goal.
        if any(re.search(r"(?<![a-z])" + re.escape(p) + r"(?![a-z])", goal_l)
               for p in phrases if len(p) >= 2 and p not in GENERIC):
            return 1.0
        career_tokens = set(_tokens(" ".join(phrases)))
        hits = [t for t in _tokens(goal_l) if t in career_tokens]
        if any(t not in GENERIC for t in hits):
            return 0.7
        return 0.35 if hits else 0.0

    def _why(self, career: dict, letters: list[str], strengths: list[str], goal_score: float, stream_key: str | None) -> str:
        parts = []
        liked = [INTEREST_LABELS[l] for l in letters if l in career["top2"]]
        if liked:
            parts.append(f"Fits your {' and '.join(liked)} interest{'s' if len(liked) > 1 else ''}")
        used = [STRENGTH_LABELS[s] for s in strengths if s in career["strengths"]]
        if used:
            parts.append(f"uses your {', '.join(used[:2])} strength{'s' if len(used) > 1 else ''}")
        if goal_score >= 0.7:
            parts.append("matches your goal")
        if stream_key and stream_key in STREAM_LABELS:
            parts.append(f"open to {STREAM_LABELS[stream_key]} students")
        text = ", ".join(parts) if parts else "A route open to your stream"
        return text[0].upper() + text[1:] + "."

    def rank(self, stage: str, stream_key: str | None, letters: list[str], strengths: list[str],
             goal: str) -> list[tuple[float, dict, float]]:
        weights = {"i": W_INTEREST if letters else 0.0, "s": W_STRENGTH if strengths else 0.0, "g": W_GOAL if goal.strip() else 0.0}
        # With very little input, do not claim a perfect match: divide by at least 0.75.
        total = max(sum(weights.values()), MIN_EVIDENCE) if any(weights.values()) else 0.0
        scored = []
        for order, c in enumerate(self.careers()):
            if not self.eligible(c, stream_key):
                continue
            i_fit = self.interest_fit(c, letters)
            s_fit = len(set(strengths) & set(c["strengths"])) / len(strengths) if strengths else 0.0
            g_fit = self.goal_fit(c, goal)
            score = (weights["i"] * i_fit + weights["s"] * s_fit + weights["g"] * g_fit) / total if total else 0.5
            if stage in ("after_12th", "after_diploma") and c.get("level") == "skill" and g_fit < 0.7:
                score *= SKILL_LEVEL_FACTOR  # short courses rank lower once a student has 12th / a diploma
            scored.append((round(min(max(score, 0.0), 1.0), 4), i_fit, g_fit, -order, c))
        # A career the student named as their goal always comes first; then by score.
        scored.sort(key=lambda x: (x[2] >= 1.0, x[0], x[1], x[3]), reverse=True)
        return [(s, c, g) for s, _, g, _, c in scored]

    @staticmethod
    def diversify(ranked: list[tuple[float, dict, float]], n: int = TOP_N) -> list[tuple[float, dict, float]]:
        """Best matches, without weak ones, and without one field taking every slot."""
        if not ranked:
            return []
        # 1. Drop weak matches rather than padding the list, but always keep a few options.
        cutoff = max(MIN_SCORE, RELATIVE_CUTOFF * max(x[0] for x in ranked))
        pool = [x for x in ranked if x[0] >= cutoff or x[2] >= 0.7]
        if len(pool) < MIN_SHOWN:
            pool = ranked[:MIN_SHOWN]
        # 2. At most MAX_PER_DOMAIN per field first (goal matches always stay), then fill with the rest.
        picked, per_domain, rest = [], Counter(), []
        for item in pool:
            _, c, g = item
            if len(picked) < n and (g >= 0.7 or per_domain[c["domain"]] < MAX_PER_DOMAIN):
                picked.append(item)
                per_domain[c["domain"]] += 1
            else:
                rest.append(item)
        picked += rest[: max(0, n - len(picked))]
        picked.sort(key=lambda x: (x[2] >= 1.0, x[0]), reverse=True)
        return picked[:n]

    # ---------------------------------------------------------------- roadmap
    @staticmethod
    def _path(stage: str, stream_key: str | None, ranked: list[tuple[float, dict, float]]) -> list[dict]:
        graph = roadmap_service.graph(stage, stream_key)
        stage_nodes = [n for n in graph["nodes"] if n["kind"] != "root" and not n.get("external")]
        order = {n["id"]: i for i, n in enumerate(stage_nodes)}

        def fit(nid: str) -> int:
            """How directly a step serves this stream: its position in the step's stream tags (0 = primary)."""
            node = roadmap_service.get_node(nid)
            tags = node["streams"] if node else []
            return tags.index(stream_key) if stream_key in tags else len(tags) + 1

        # Each shown career backs, per stage, the step that best fits the student's stream (full weight)
        # and its other steps lightly. The goal career's own steps come first, in its listed order.
        support: dict[str, float] = defaultdict(float)
        primary: set[str] = set()  # steps that are some shown career's main route for this stream
        goal_rank: dict[str, int] = {}
        for s, c, g in ranked:
            by_stage: dict[str, list[str]] = defaultdict(list)
            for nid in c["nodes"]:
                node = roadmap_service.get_node(nid)
                if node:
                    by_stage[node["stage"]].append(nid)
            for ids in by_stage.values():
                best = min(ids, key=lambda nid: (fit(nid), ids.index(nid)))
                primary.add(best)
                for nid in ids:
                    support[nid] += s * (1.0 if nid == best else 0.25)
            if g >= 1.0:
                for i, nid in enumerate(c["nodes"]):
                    goal_rank.setdefault(nid, i)

        def key(n: dict) -> tuple:
            return (goal_rank.get(n["id"], 99), -support[n["id"]], order.get(n["id"], 99))

        backed = lambda n: n["id"] in primary or n["id"] in goal_rank  # noqa: E731
        # Padding prefers steps whose primary stream is the student's (e.g. Law for Arts, not B.Com).
        pad = sorted(stage_nodes, key=lambda n: (fit(n["id"]), -support[n["id"]], order[n["id"]]))
        ranked_nodes = sorted(stage_nodes, key=key)
        if stage == "after_10th" and ranked_nodes:
            first = ranked_nodes[0]
            nxt = [n for n in (roadmap_service.get_node(i) for i in first["next_nodes"]) if n]
            chosen = [first] + sorted([n for n in nxt if backed(n)], key=key)[:2]
            if len(chosen) < 3:  # pad with the next best Class 10 options
                chosen += [n for n in ranked_nodes[1:] if n not in chosen][: 3 - len(chosen)]
        else:
            chosen = [n for n in ranked_nodes if backed(n)][:3]
            chosen += [n for n in pad if n not in chosen][: 3 - len(chosen)]
        return [{"id": n["id"], "title": n["title"], "duration": n["duration"], "entrance_exams": n["entrance_exams"][:4]}
                for n in chosen]

    # ------------------------------------------------------------------- role
    @staticmethod
    def map_role(goal: str, stream: str | None, top_careers: list[dict]) -> str | None:
        """Goal text first; then the diploma branch; then the top three careers; then the stream."""
        goal_l = goal.lower()
        for pat, role in ROLE_KEYWORDS:
            if re.search(pat, goal_l):
                resolved = skill_bank.resolve_role(role)
                if resolved:
                    return resolved
        default = STREAM_DEFAULT_ROLE.get(stream or "")
        if stream in DIPLOMA_BRANCHES and default:
            return skill_bank.resolve_role(default)
        for c in top_careers[:3]:
            if c.get("resume_role"):
                resolved = skill_bank.resolve_role(c["resume_role"])
                if resolved:
                    return resolved
        return skill_bank.resolve_role(default) if default else None

    @staticmethod
    def skills_to_build(top_careers: list[dict], role_skills: list[str], limit: int = 8) -> list[str]:
        """Top career's skills, then the resume role's, then the next careers'; no near-duplicates."""
        build: list[str] = []
        candidates = [*(top_careers[0]["skills"][:3] if top_careers else []), *(_pretty(s) for s in role_skills),
                      *(sk for c in top_careers[1:3] for sk in c["skills"][:2])]
        for s in candidates:
            low = s.lower()
            if any(low in b.lower() or b.lower() in low for b in build):
                continue
            build.append(s)
        return build[:limit]

    # -------------------------------------------------------------- dashboard
    def recommend(self, stage: str, stream: str | None, interests: list[str], strengths: list[str], goal: str = "",
                  name: str = "") -> dict:
        stream_key = normalize_stream(stream)
        letters = list(dict.fromkeys(i.upper() for i in interests if i and i.upper() in "RIASEC"))[:3]
        strengths = [s for s in dict.fromkeys(strengths) if s in STRENGTH_LABELS]
        goal = goal or ""

        ranked = self.rank(stage, stream_key, letters, strengths, goal)
        top = self.diversify(ranked)
        top_careers = [c for _, c, _ in top]

        role = self.map_role(goal, stream_key, top_careers)
        role_skills = [s for s, _ in skill_bank.skills_for(role, 8)] if role else []
        build = self.skills_to_build(top_careers, role_skills)

        path = self._path(stage, stream_key, top) if stage in ("after_10th", "after_12th", "after_diploma") else []

        actions = []
        if top_careers:
            first = top_careers[0]
            actions.append(f"Your route to {first['title']}: {first['route'].rstrip('.')}.")
        actions.append(STREAM_ACTIONS.get((stage, stream_key or ""), STAGE_ACTIONS.get(stage, "")))
        if role:
            actions.append(f"Upload your resume in Resume Studio for the {role} role and complete the learning checklist.")
        elif len(top_careers) >= 2:
            actions.append(f"Ask the AI Mentor to compare {top_careers[0]['title']} and {top_careers[1]['title']} for your profile.")

        return {
            "profile": {"name": name, "stage": stage, "stream": stream_key, "interests": letters, "strengths": strengths,
                        "career_goal": goal},
            "recommended_roadmap": {"stage": stage, "stream": stream_key, "primary_node": path[0]["id"] if path else None,
                                    "paths": path},
            "top_careers": [{
                "id": c["id"], "title": c["title"], "soc": c.get("soc") or c["id"], "riasec_code": c["code"],
                "domain": c["domain"], "match": round(s * 100), "is_goal": g >= 1.0,
                "why": self._why(c, letters, strengths, g, stream_key),
                "why_parts": {"interests": [l for l in letters if l in c["top2"]],
                              "strengths": [x for x in strengths if x in c["strengths"]],
                              "goal": g >= 0.7, "stream": stream_key},
                "route": c["route"], "salary": c["salary"], "skills": c["skills"][:5],
                "hot_technologies": c["hot_technologies"],
            } for s, c, g in top],
            "skill_gap_summary": {"target_resume_role": role, "skills_to_build": build[:8], "role_skills": role_skills},
            "next_actions": [a for a in actions if a],
            "suggested_resume_role": role,
        }


    # ------------------------------------------------------------ explanation
    def explain(self, rec: dict, lang: str = "en") -> dict:
        """A short, personal explanation of the dashboard. Grounded in the computed scores; never invents data."""
        from backend.app.services.llm_service import LLMError, Message, llm_service

        careers = rec["top_careers"]
        if not careers:
            return {"explanation": "", "llm_used": False, "provider": None, "lang": lang}
        fallback = self._explain_template(rec, lang)
        if not llm_service.available:
            return {"explanation": fallback, "llm_used": False, "provider": None, "lang": lang}
        p = rec["profile"]
        facts = "\n".join(f"- {c['title']}: match {c['match']}%{' (the student named this as their goal)' if c['is_goal'] else ''}; "
                          f"{c['why']} Route: {c['route']}. Typical pay: {c['salary']}." for c in careers)
        steps = ", ".join(x["title"] for x in rec["recommended_roadmap"]["paths"])
        language = ("simple Hindi in Devanagari script; keep career titles, exam and course names in English"
                    if lang == "hi" else "simple English")
        prompt = (
            f"Student: {p.get('name') or 'the student'}. Stage: {p['stage']}. Stream: {STREAM_LABELS.get(p['stream'] or '', p['stream'])}. "
            f"Interests: {', '.join(INTEREST_LABELS[l] for l in p['interests']) or 'not given'}. "
            f"Strengths: {', '.join(STRENGTH_LABELS[s] for s in p['strengths']) or 'not given'}. Goal: {p['career_goal'] or 'not given'}.\n"
            f"Matched careers (from our scoring engine):\n{facts}\nSuggested next steps on the roadmap: {steps}.\n\n"
            "Write 4 to 6 short sentences, speaking directly to the student, that explain why the top careers suit them "
            "and how the top two differ. Use only the facts above. Do not invent exams, dates, salaries or colleges. "
            f"No headings, no lists. Write in {language}."
        )
        try:
            text = llm_service.chat([Message("user", prompt)], system="You are a careful, encouraging Indian career counsellor.",
                                    temperature=0.3).strip()
            return {"explanation": text or fallback, "llm_used": bool(text), "provider": llm_service.used_provider, "lang": lang}
        except LLMError:
            return {"explanation": fallback, "llm_used": False, "provider": None, "lang": lang}

    @staticmethod
    def _explain_template(rec: dict, lang: str) -> str:
        careers, p = rec["top_careers"], rec["profile"]
        first = careers[0]
        second = careers[1] if len(careers) > 1 else None
        interests = [INTEREST_LABELS[l] for l in p["interests"]]
        if lang == "hi":
            hi_interest = {"Hands-on": "हाथ से काम", "Investigative": "खोज और विश्लेषण", "Creative": "रचनात्मक काम",
                           "Social": "लोगों की मदद", "Enterprising": "नेतृत्व और व्यापार", "Organised": "व्यवस्थित काम"}
            liked = ", ".join(hi_interest.get(i, i) for i in interests) or "आपकी रुचियों"
            text = (f"आपकी रुचि ({liked}) और आपकी ताकतों के आधार पर {first['title']} आपके लिए सबसे अच्छा मेल है "
                    f"({first['match']}%)। इसका रास्ता: {first['route']}।")
            if second:
                text += f" दूसरा अच्छा विकल्प {second['title']} ({second['match']}%) है।"
            return text + " दोनों की तुलना करें और AI Mentor से अपने सवाल पूछें।"
        liked = " and ".join(interests) or "your interests"
        text = (f"Based on your {liked} interests and your strengths, {first['title']} is your strongest match "
                f"({first['match']}%). The usual route is: {first['route'].rstrip('.')}.")
        if second:
            text += f" {second['title']} ({second['match']}%) is a close alternative worth comparing."
        return text + " Use Compare to see them side by side, and ask the AI Mentor anything you are unsure about."


guidance_service = GuidanceService()
