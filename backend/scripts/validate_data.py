"""Validate the knowledge-base files. Exit code 1 on any problem (used by CI).

Usage: python -m backend.scripts.validate_data
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def validate_roadmap(doc: dict) -> list[str]:
    """Return a list of problems (empty when valid). Checks JSON schema and graph integrity."""
    import jsonschema

    schema = json.loads((DATA / "schemas" / "roadmaps.schema.json").read_text(encoding="utf-8"))
    errors = [f"schema: {e.message} at {'/'.join(map(str, e.path))}" for e in jsonschema.Draft7Validator(schema).iter_errors(doc)]
    if errors:
        return errors[:20]
    ids = [n["id"] for n in doc["nodes"]]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        errors.append(f"duplicate node ids: {sorted(dupes)}")
    known = set(ids)
    for n in doc["nodes"]:
        errors += [f"{n['id']}: next_node '{t}' does not exist" for t in n["next_nodes"] if t not in known]
    for stage, meta in doc["stages"].items():
        root = next((n for n in doc["nodes"] if n["id"] == meta["root"]), None)
        if not root or root["stage"] != stage:
            errors.append(f"stage {stage}: root '{meta['root']}' missing or in wrong stage")
    return errors


CAREER_FIELDS = {"id", "title", "domain", "code", "level", "streams", "nodes", "route", "salary", "strengths", "skills",
                 "keywords", "resume_role"}
QUIZ_STREAMS = {"science_pcm", "science_pcb", "commerce", "arts", "iti", "vocational",
                "dip_cs", "dip_it", "dip_aiml", "dip_mech", "dip_civil", "dip_ece", "dip_elec"}
QUIZ_STRENGTHS = {"maths", "programming", "problem_solving", "communication", "creativity", "leadership", "science",
                  "design", "hands_on", "numbers", "teamwork"}


def validate_careers(doc: dict, node_ids: set[str], roles: set[str]) -> list[str]:
    """Every career needs its fields, known streams and strengths, existing roadmap steps and a real resume role."""
    errors = []
    careers = doc.get("careers", [])
    if not careers:
        return ["no careers"]
    ids = [c.get("id") for c in careers]
    errors += [f"duplicate id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for c in careers:
        cid = c.get("id", "?")
        missing = CAREER_FIELDS - c.keys()
        if missing:
            errors.append(f"{cid}: missing {sorted(missing)}")
            continue
        if len(c["code"]) != 3 or not set(c["code"]) <= set("RIASEC"):
            errors.append(f"{cid}: bad RIASEC code {c['code']}")
        errors += [f"{cid}: unknown stream {s}" for s in c["streams"] if s not in QUIZ_STREAMS]
        errors += [f"{cid}: unknown strength {s}" for s in c["strengths"] if s not in QUIZ_STRENGTHS]
        if node_ids:
            errors += [f"{cid}: roadmap step {n} does not exist" for n in c["nodes"] if n not in node_ids]
        if c["resume_role"] and roles and c["resume_role"] not in roles:
            errors.append(f"{cid}: resume role '{c['resume_role']}' not in job_skills_ats.csv")
        if not c["streams"] or not c["nodes"]:
            errors.append(f"{cid}: needs at least one stream and one roadmap step")
    return errors[:30]


def main() -> int:
    problems: list[str] = []
    rm = DATA / "roadmaps_india.json"
    if not rm.exists():
        problems.append("roadmaps_india.json missing")
    else:
        problems += [f"roadmaps_india.json: {p}" for p in validate_roadmap(json.loads(rm.read_text(encoding="utf-8")))]

    col = DATA / "aicte_colleges.json"
    if not col.exists():
        problems.append("aicte_colleges.json missing")
    else:
        rows = json.loads(col.read_text(encoding="utf-8")).get("colleges", [])
        if not rows or not all({"name", "state", "kinds"} <= r.keys() for r in rows[:500]):
            problems.append("aicte_colleges.json: empty or malformed")

    on = DATA / "onet_skills.json"
    if not on.exists():
        problems.append("onet_skills.json missing")
    else:
        careers = json.loads(on.read_text(encoding="utf-8")).get("careers", [])
        if not careers or not all("riasec" in c and "title" in c for c in careers[:500]):
            problems.append("onet_skills.json: empty or malformed")

    sk = DATA / "job_skills_ats.csv"
    roles: set[str] = set()
    if not sk.exists():
        problems.append("job_skills_ats.csv missing")
    else:
        with sk.open(encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        if not rows or set(rows[0]) != {"role", "skill", "weight", "source"}:
            problems.append("job_skills_ats.csv: empty or wrong header")
        roles = {r["role"] for r in rows}

    ic = DATA / "india_careers.json"
    if not ic.exists():
        problems.append("india_careers.json missing")
    else:
        node_ids = set()
        if rm.exists():
            node_ids = {n["id"] for n in json.loads(rm.read_text(encoding="utf-8"))["nodes"]}
        problems += [f"india_careers.json: {p}" for p in validate_careers(json.loads(ic.read_text(encoding="utf-8")), node_ids, roles)]

    if problems:
        print("VALIDATION FAILED")
        for p in problems:
            print(" -", p)
        return 1
    print("All datasets valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
