"""Regression tests for POST /api/v1/recommend and RecommendationService."""

import pytest

from backend.app.routes.recommendation import recommendation_service
from backend.app.services.recommendation_service import RecommendationService


def _post_recommend(client, name, subjects, skills, interests):
    r = client.post(
        "/api/v1/recommend",
        json={
            "name": name,
            "subjects": subjects,
            "skills": skills,
            "interests": interests,
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert {"student_profile", "recommendation_metadata", "recommendations"} <= body.keys()
    assert len(body["recommendations"]) == 3
    return body


def test_profile_a_finance_with_math_ranks_commerce_with_math_first(client):
    body = _post_recommend(
        client,
        "Finance Student",
        subjects=["Mathematics"],
        skills=["Financial Analysis"],
        interests=["Finance"],
    )

    profile = body["student_profile"]
    assert profile["subjects"] == ["Mathematics"]
    assert profile["skills"] == ["Financial Analysis"]
    assert profile["interests"] == ["Finance & Accounting"]
    assert profile["unrecognized_inputs"] == {"subjects": [], "skills": [], "interests": []}

    recs = body["recommendations"]
    assert recs[0]["stream_id"] == "S04"
    assert recs[0]["stream_name"] == "Commerce with Mathematics"
    assert recs[1]["stream_id"] == "S05"  # Commerce without Mathematics
    assert recs[0]["score"] > recs[1]["score"] > recs[2]["score"]

    # Commerce courses & finance careers under Rank #1
    courses = recs[0]["recommended_courses"]
    assert len(courses) >= 3
    assert any("Commerce" in c["course_name"] for c in courses)
    career_domains = {car["domain"] for c in courses for car in c["related_careers"]}
    career_names = {car["career_name"] for c in courses for car in c["related_careers"]}
    assert "Finance" in career_domains
    assert {"Financial Analyst", "Chartered Accountant"} & career_names

    meta = body["recommendation_metadata"]
    assert meta["recommendation_status"] == "moderate_confidence"
    assert 0.30 <= meta["uncertainty_score"] <= 0.65
    assert any("finance" in q.lower() and "engineering" in q.lower() for q in meta["follow_up_questions"])


def test_profile_a_finance_also_passes_without_ml_model():
    service = RecommendationService()
    service.ml_model = None
    body = service.recommend(
        {
            "name": "Render Parity",
            "subjects": ["Mathematics"],
            "skills": ["Financial Analysis"],
            "interests": ["Finance"],
        }
    )
    recs = body["recommendations"]
    assert recs[0]["stream_id"] == "S04"
    assert recs[1]["stream_id"] == "S05"
    assert recs[0]["score"] > recs[2]["score"]
    assert body["recommendation_metadata"]["recommendation_status"] == "moderate_confidence"
    assert body["recommendation_metadata"]["uncertainty_score"] < 0.70


def test_profile_b_engineering_ranks_pcm_first_and_courses_are_stem(client):
    body = _post_recommend(
        client,
        "Engineering Student",
        subjects=["Mathematics", "Physics"],
        skills=["Problem Solving"],
        interests=["Engineering"],
    )

    recs = body["recommendations"]
    assert recs[0]["stream_id"] == "S01"
    assert recs[0]["stream_name"] == "Science (PCM)"
    assert recs[0]["score"] > recs[1]["score"]

    courses = recs[0]["recommended_courses"]
    assert len(courses) >= 3
    c003 = next((c for c in courses if c["course_id"] == "C003"), None)
    assert c003 is not None
    c003_careers = {car["career_name"] for car in c003["related_careers"]}
    assert "Financial Analyst" not in c003_careers
    assert c003_careers & {"Data Scientist", "Electrical Engineer", "Mechanical Engineer"}


def test_profile_c_medical_ranks_pcb_first(client):
    body = _post_recommend(
        client,
        "Medical Student",
        subjects=["Biology", "Chemistry"],
        skills=[],
        interests=["Healthcare"],
    )

    assert body["student_profile"]["unrecognized_inputs"]["interests"] == []
    recs = body["recommendations"]
    assert recs[0]["stream_id"] == "S02"
    assert recs[0]["stream_name"] == "Science (PCB)"

    courses = recs[0]["recommended_courses"]
    assert len(courses) >= 3
    domains = {car["domain"] for c in courses for car in c["related_careers"]}
    assert "Healthcare" in domains or "Science" in domains

    meta = body["recommendation_metadata"]
    assert meta["recommendation_status"] == "needs_more_information"
    assert meta["uncertainty_score"] >= 0.60
    assert "skills" in meta["missing_information"]


def test_profile_d_commerce_ranks_commerce_first(client):
    body = _post_recommend(
        client,
        "Commerce Student",
        subjects=["Accountancy", "Business Studies"],
        skills=["Accounting"],
        interests=["Business"],
    )

    assert body["student_profile"]["unrecognized_inputs"] == {"subjects": [], "skills": [], "interests": []}
    recs = body["recommendations"]
    assert recs[0]["stream_id"] in {"S04", "S05"}
    assert "Commerce" in recs[0]["stream_name"]
    assert recs[1]["stream_id"] in {"S04", "S05"}

    courses = recs[0]["recommended_courses"]
    assert len(courses) >= 3
    domains = {car["domain"] for c in courses for car in c["related_careers"]}
    assert domains & {"Business", "Finance"}


def test_profile_e_mixed_finance_and_technology_reflects_conflict(client):
    body = _post_recommend(
        client,
        "Mixed Student",
        subjects=["Mathematics"],
        skills=["Logical Thinking"],
        interests=["Finance", "Technology"],
    )

    recs = body["recommendations"]
    top_ids = {r["stream_id"] for r in recs[:2]}
    assert top_ids == {"S04", "S01"}

    meta = body["recommendation_metadata"]
    assert meta["recommendation_status"] == "conflicting_evidence"
    assert meta["uncertainty_score"] >= 0.50
    assert any("finance" in q.lower() and "engineering" in q.lower() for q in meta["follow_up_questions"])


def test_profile_f_minimal_mathematics_only_requests_more_info(client):
    body = _post_recommend(
        client,
        "Minimal Student",
        subjects=["Mathematics"],
        skills=[],
        interests=[],
    )

    meta = body["recommendation_metadata"]
    assert meta["recommendation_status"] == "needs_more_information"
    assert meta["uncertainty_score"] >= 0.80
    assert set(meta["missing_information"]) == {"skills", "interests"}
    assert len(meta["follow_up_questions"]) >= 2
    assert any("engineering" in q.lower() and "finance" in q.lower() for q in meta["follow_up_questions"])


def test_profile_g_finance_math_technology_evaluates_both_domains(client):
    body = _post_recommend(
        client,
        "FinTech Student",
        subjects=["Mathematics"],
        skills=[],
        interests=["Finance", "Technology"],
    )

    recs = body["recommendations"]
    top_ids = {r["stream_id"] for r in recs[:2]}
    assert top_ids == {"S04", "S01"}

    meta = body["recommendation_metadata"]
    assert meta["recommendation_status"] == "needs_more_information"
    assert meta["uncertainty_score"] >= 0.60
    assert "skills" in meta["missing_information"]
    assert any("finance" in q.lower() and "engineering" in q.lower() for q in meta["follow_up_questions"])


def test_uncertainty_and_status_are_mathematically_consistent():
    full_commerce = recommendation_service.recommend(
        {
            "name": "Strong Commerce",
            "subjects": ["Mathematics", "Accountancy", "Economics", "Business Studies"],
            "skills": ["Financial Analysis", "Numerical Ability", "Budgeting"],
            "interests": ["Finance & Accounting", "Economics", "Investments & Banking"],
        }
    )
    minimal = recommendation_service.recommend(
        {
            "name": "Sparse",
            "subjects": ["Mathematics"],
            "skills": [],
            "interests": [],
        }
    )
    full_meta = full_commerce["recommendation_metadata"]
    assert full_commerce["recommendations"][0]["stream_id"] == "S04"
    # With the ML model loaded this profile is high confidence; with rules only (Python 3.11 on
    # CI and Render cannot unpickle the model) it is moderate. Both must stay confident and clear.
    assert full_meta["recommendation_status"] in {"high_confidence", "moderate_confidence"}
    if full_meta["recommendation_status"] == "high_confidence":
        assert full_meta["uncertainty_score"] < 0.30
    else:
        assert full_meta["uncertainty_score"] < 0.40
    assert minimal["recommendation_metadata"]["uncertainty_score"] > full_meta["uncertainty_score"]
