"""Opt-in local integration test. Run from backend with its virtualenv.
Creates synthetic records; cleans up by default. HIREFLOW_QA_FILE retains them
for browser verification and records the unique identity for later cleanup.
"""
import json
import os
import sys
from datetime import UTC, datetime, timedelta
from importlib import import_module
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from uuid import UUID, uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
for feature in ("auth", "workspace", "resume", "analysis", "job_description", "roadmap", "ai_coach"):
    import_module(f"app.features.{feature}.models")
from app.db.database import SessionLocal, engine
from app.features.resume.models import Resume
from app.features.analysis.models import Analysis
from app.features.job_description.models import JobDescription
from app.features.roadmap.models import Roadmap, RoadmapItem
from sqlalchemy import text

base = os.environ["HIREFLOW_TEST_URL"]
assert urlparse(base).hostname in {"127.0.0.1", "localhost"}
assert engine.url.host in {"127.0.0.1", "localhost", "::1"}
engine.echo = False
fixture = {"full_name": "Dashboard QA", "email": f"hireflow-dashboard-{uuid4()}@example.com", "password": f"QA-{uuid4()}"}
cookie = ""
user_id = None

def call(path, method="GET", body=None):
    headers = {"Origin": base, "Content-Type": "application/json", "Cookie": cookie}
    request = Request(base + path, data=json.dumps(body).encode() if body is not None else None, headers=headers, method=method)
    try:
        response = urlopen(request)
    except HTTPError as error:
        response = error
    return response.status, json.load(response), response.headers

try:
    assert call("/api/dashboard")[0] == 401
    print("PASS anonymous dashboard API rejected")
    assert call("/api/auth/register", "POST", fixture)[0] == 201
    status, _, headers = call("/api/auth/login", "POST", fixture)
    assert status == 200
    cookie = headers["Set-Cookie"].split(";")[0]
    _, session, _ = call("/api/session")
    user_id = session["user"]["id"]
    workspace_id = UUID(session["workspace"]["id"])
    status, summary, headers = call("/api/dashboard")
    assert status == 200 and summary["profile_completion_percentage"] == 0
    assert summary["onboarding_completed"] is False and len(summary["missing_profile_fields"]) == 4
    print("PASS real incomplete profile and missing fields")
    profile = {"interested_field": "Machine learning", "experience_level": "Final-year student", "career_goal": "Become an ML engineer", "dream_companies": [], "daily_learning_minutes": 45}
    assert call("/api/onboarding", "PATCH", profile)[0] == 200
    status, summary, headers = call("/api/dashboard")
    assert status == 200 and summary["profile_completion_percentage"] == 100 and summary["onboarding_completed"]
    assert summary["resume_count"] == summary["analysis_count"] == summary["roadmap_count"] == 0
    assert summary["latest_analysis"] is None and summary["active_roadmap"] is None
    assert summary["score_trend"] == summary["recent_activity"] == []
    assert headers["Cache-Control"] == "no-store"
    print("PASS empty dashboard and uncached response")
    now = datetime.now(UTC)
    with SessionLocal() as db:
        resume = Resume(workspace_id=workspace_id, original_filename="qa.pdf", stored_filename=f"qa-{uuid4()}.pdf", file_path="/synthetic/qa.pdf", content_type="application/pdf", file_size_bytes=1, version=1, created_at=now-timedelta(days=6))
        jd = JobDescription(workspace_id=workspace_id, source_type="text", raw_text="Synthetic dashboard test")
        db.add_all([resume, jd]); db.flush()
        for index, score in enumerate([0, None, 63, 77, 84]):
            analysis = Analysis(workspace_id=workspace_id, resume_id=resume.id, job_description_id=jd.id, status="completed", match_score=score, top_skill_gaps=[{"skill":"System design", "priority":"high", "requirement_level":"required"}, {"skill":"SQL", "priority":"medium"}], created_at=now-timedelta(days=5-index))
            db.add(analysis); db.flush()
        roadmap = Roadmap(workspace_id=workspace_id, analysis_id=analysis.id, title="ML engineering foundations", status="active", created_at=now)
        db.add(roadmap); db.flush()
        for index in range(4):
            db.add(RoadmapItem(roadmap_id=roadmap.id, skill="SQL", title=f"Learning item {index+1}", priority="high", estimated_days=2, position=index, status="completed" if index < 2 else "not_started"))
        db.commit()
    status, summary, _ = call("/api/dashboard")
    assert status == 200, summary
    assert [summary[k] for k in ("resume_count", "analysis_count", "roadmap_count")] == [1, 5, 1]
    assert summary["latest_analysis"]["match_score"] == 84
    assert [p["match_score"] for p in summary["score_trend"]] == [0, None, 63, 77, 84]
    assert summary["active_roadmap"]["progress_percentage"] == summary["roadmap_progress"] == 50
    assert summary["top_skill_gaps"][0]["skill"] == "System design"
    assert len(summary["recent_activity"]) == 5
    dates = [p["created_at"] for p in summary["recent_activity"]]
    assert dates == sorted(dates, reverse=True)
    print("PASS populated counts, latest score, null/zero trend, skill gaps, 50% roadmap, ordered activity")
    cookie = "hireflow_session=invalid.token.value"
    status, _, headers = call("/api/dashboard")
    assert status == 401 and "Max-Age=0" in headers["Set-Cookie"]
    print("PASS invalid JWT rejected and cleared")
    if os.environ.get("HIREFLOW_QA_FILE"):
        fixture["user_id"] = user_id
        path = Path(os.environ["HIREFLOW_QA_FILE"])
        path.write_text(json.dumps(fixture)); path.chmod(0o600)
        print("Synthetic fixture retained for browser verification.")
finally:
    if user_id and not os.environ.get("HIREFLOW_QA_FILE"):
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM workspaces WHERE user_id=:id"), {"id": user_id})
            conn.execute(text("DELETE FROM users WHERE id=:id AND email=:email"), {"id": user_id, "email": fixture["email"]})
