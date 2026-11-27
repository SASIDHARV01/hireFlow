"""Real local Phase 7 API checks using synthetic workspace content only."""
import io
import json
import os
import sys
from importlib import import_module
from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4

import httpx
from docx import Document
from sqlalchemy import text

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
for name in ("auth", "workspace", "resume", "analysis", "job_description", "roadmap", "ai_coach"):
    import_module(f"app.features.{name}.models")
from app.db.database import SessionLocal, engine
from app.features.ai_coach.models import ChatSession

engine.echo = False
base = os.environ["HIREFLOW_TEST_URL"]
assert urlparse(base).hostname in {"127.0.0.1", "localhost"}
assert engine.url.host in {"localhost", "127.0.0.1", "::1"}

fixture = {
    "full_name": "Career Coach QA",
    "email": f"hireflow-coach-{uuid4()}@example.com",
    "password": f"QA-{uuid4()}",
}
client = httpx.Client(base_url=base, headers={"Origin": base}, timeout=180)
checks = 0
user_id = None
other_id = None
resume_id = None
job_id = None


def expect(response, status, label):
    global checks
    assert response.status_code == status, f"{label}: {response.status_code} {response.text[:500]}"
    checks += 1
    print("PASS " + label, flush=True)
    return response.json() if response.content else None


def login(target, credentials):
    response = target.post("/api/auth/login", json=credentials)
    expect(response, 200, "sign in")
    target.headers["Cookie"] = response.headers["set-cookie"].split(";")[0]


try:
    expect(client.get("/api/ai-coach/sessions"), 401, "anonymous sessions denied")
    expect(client.post("/api/auth/register", json=fixture), 201, "register QA")
    login(client, fixture)
    account = expect(client.get("/api/session"), 200, "QA session")
    user_id = account["user"]["id"]
    workspace_id = account["workspace"]["id"]
    expect(
        client.patch(
            "/api/onboarding",
            json={
                "interested_field": "Backend engineering",
                "experience_level": "Student",
                "career_goal": "Become a backend engineer",
                "dream_companies": ["Synthetic QA Company"],
                "daily_learning_minutes": 45,
            },
        ),
        200,
        "onboarding",
    )
    assert expect(client.get("/api/ai-coach/sessions"), 200, "empty conversation list") == []

    document = Document()
    document.add_paragraph("Synthetic Career Coach Resume")
    document.add_paragraph("Built Python REST APIs and tested services with pytest. Used PostgreSQL in coursework.")
    buffer = io.BytesIO()
    document.save(buffer)
    resume = expect(
        client.post(
            "/api/resumes",
            files={
                "file": (
                    "coach-qa.docx",
                    buffer.getvalue(),
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        ),
        201,
        "resume context",
    )
    resume_id = resume["id"]
    job = expect(
        client.post(
            "/api/job-descriptions/text",
            json={
                "role_title": "Backend Engineer",
                "company_name": "Synthetic QA Company",
                "job_description": "Build Python APIs with PostgreSQL, Docker, Redis, observability, and automated testing.",
            },
        ),
        201,
        "job context",
    )
    job_id = job["id"]

    question = "Based only on my saved workspace, which target-role skills have resume evidence and which are missing?"
    first = expect(
        client.post("/api/ai-coach/chat", json={"message": question, "session_id": None}),
        200,
        "grounded first reply",
    )
    session_id = first["session_id"]
    assert first["response"].strip()
    assert first["sources"], "expected indexed synthetic workspace sources"
    assert {source["document_id"] for source in first["sources"]} <= {resume_id, job_id}
    assert {source["document_type"] for source in first["sources"]} <= {"resume", "job_description"}

    follow_up = "Which missing skill should I prioritize first, and what limitation should I keep in mind?"
    second = expect(
        client.post("/api/ai-coach/chat", json={"message": follow_up, "session_id": session_id}),
        200,
        "same-session follow-up",
    )
    assert second["session_id"] == session_id and second["response"].strip()

    detail = expect(client.get(f"/api/ai-coach/sessions/{session_id}"), 200, "conversation history")
    assert [message["role"] for message in detail["messages"]] == ["user", "assistant", "user", "assistant"]
    assert detail["messages"][0]["content"] == question
    assert detail["messages"][2]["content"] == follow_up
    assert [message["created_at"] for message in detail["messages"]] == sorted(message["created_at"] for message in detail["messages"])
    sessions = expect(client.get("/api/ai-coach/sessions"), 200, "conversation list")
    assert len(sessions) == 1 and sessions[0]["id"] == session_id
    assert sessions[0]["title"] == question[:80]
    assert sessions[0]["updated_at"] >= sessions[0]["created_at"]

    unknown = str(uuid4())
    expect(client.get(f"/api/ai-coach/sessions/{unknown}"), 404, "unknown conversation hidden")
    expect(client.delete(f"/api/ai-coach/sessions/{unknown}"), 404, "unknown delete hidden")
    expect(client.post("/api/ai-coach/chat", json={"message": "Help me", "session_id": unknown}), 404, "unknown continuation hidden")
    expect(client.post("/api/ai-coach/chat", json={"message": "   ", "session_id": None}), 422, "whitespace question rejected")
    expect(client.post("/api/ai-coach/chat", json={"message": "a" * 5001, "session_id": None}), 422, "oversized question rejected")
    expect(
        client.post(
            "/api/ai-coach/chat",
            json={"message": "Help me", "session_id": None},
            headers={"Origin": "https://untrusted.example"},
        ),
        403,
        "chat origin denied",
    )

    other = {
        "full_name": "Coach Isolation QA",
        "email": f"hireflow-coach-other-{uuid4()}@example.com",
        "password": f"QA-{uuid4()}",
    }
    with httpx.Client(base_url=base, headers={"Origin": base}, timeout=90) as second_client:
        expect(second_client.post("/api/auth/register", json=other), 201, "second QA account")
        login(second_client, other)
        other_id = second_client.get("/api/session").json()["user"]["id"]
        assert expect(second_client.get("/api/ai-coach/sessions"), 200, "other workspace empty") == []
        expect(second_client.get(f"/api/ai-coach/sessions/{session_id}"), 404, "cross-account history denied")
        expect(second_client.delete(f"/api/ai-coach/sessions/{session_id}"), 404, "cross-account deletion denied")
        expect(
            second_client.post("/api/ai-coach/chat", json={"message": "Continue", "session_id": session_id}),
            404,
            "cross-account continuation denied",
        )

    with SessionLocal() as database:
        disposable = ChatSession(workspace_id=workspace_id, title="Disposable deletion check")
        database.add(disposable)
        database.commit()
        disposable_id = str(disposable.id)
    expect(client.delete(f"/api/ai-coach/sessions/{disposable_id}"), 204, "conversation deletion")
    expect(client.get(f"/api/ai-coach/sessions/{disposable_id}"), 404, "deleted conversation absent")

    if os.environ.get("HIREFLOW_QA_FILE"):
        fixture.update(
            user_id=user_id,
            workspace_id=workspace_id,
            session_id=session_id,
            resume_id=resume_id,
            job_id=job_id,
        )
        target = Path(os.environ["HIREFLOW_QA_FILE"])
        target.write_text(json.dumps(fixture))
        target.chmod(0o600)
    print(f"{checks} real API checks passed.", flush=True)
finally:
    if other_id:
        with engine.begin() as connection:
            connection.execute(text("DELETE FROM workspaces WHERE user_id=:id"), {"id": other_id})
            connection.execute(text("DELETE FROM users WHERE id=:id"), {"id": other_id})
    if user_id and not os.environ.get("HIREFLOW_QA_FILE"):
        auth = httpx.post(
            "http://127.0.0.1:8000/api/v1/auth/login",
            json={"email": fixture["email"], "password": fixture["password"]},
            timeout=30,
        )
        auth.raise_for_status()
        with httpx.Client(
            base_url="http://127.0.0.1:8000",
            headers={"Authorization": "Bearer " + auth.json()["access_token"]},
            timeout=90,
        ) as backend:
            for path in ("/api/v1/resumes", "/api/v1/job-descriptions"):
                for item in backend.get(path).json():
                    backend.delete(path + "/" + item["id"]).raise_for_status()
        with engine.begin() as connection:
            connection.execute(text("DELETE FROM workspaces WHERE user_id=:id"), {"id": user_id})
            connection.execute(
                text("DELETE FROM users WHERE id=:id AND email=:email"),
                {"id": user_id, "email": fixture["email"]},
            )
    client.close()
