import io
from docx import Document
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _signup_and_headers(email="phase1@example.com"):
    res = client.post(
        "/api/auth/signup",
        json={"email": email, "full_name": "Phase One User", "password": "StrongPassword123!"},
    )
    assert res.status_code == 201, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_discovery_import_link_and_duplicate_detection():
    headers = _signup_and_headers("import@example.com")

    imp = client.post(
        "/api/discover/import-link",
        params={"url": "https://careers.acme.com/jobs/backend-intern"},
        headers=headers,
    )
    assert imp.status_code == 200
    data = imp.json()
    assert data["is_duplicate"] is False
    assert data["inferred_title"] == "Backend Intern"

    # Save posting with that URL
    save = client.post(
        "/api/discover/postings",
        json={
            "company_name": "Acme",
            "title": "Backend Intern",
            "location": "Remote",
            "work_mode": "remote",
            "employment_type": "internship",
            "description": "Python FastAPI SQLAlchemy",
            "application_url": "https://careers.acme.com/jobs/backend-intern",
            "source_name": "company_site",
        },
        headers=headers,
    )
    assert save.status_code == 201
    posting_id = save.json()["id"]

    # Re-importing same URL should flag duplicate
    imp2 = client.post(
        "/api/discover/import-link",
        params={"url": "https://careers.acme.com/jobs/backend-intern"},
        headers=headers,
    )
    assert imp2.status_code == 200
    assert imp2.json()["is_duplicate"] is True
    assert imp2.json()["duplicate_posting_id"] == posting_id

    # Toggle bookmark
    bm = client.patch(
        f"/api/discover/postings/{posting_id}/bookmark",
        params={"is_saved": False},
        headers=headers,
    )
    assert bm.status_code == 200
    assert bm.json()["is_saved"] is False


def test_jobs_csv_export_and_duplicate_check():
    headers = _signup_and_headers("csv@example.com")
    create = client.post(
        "/api/jobs",
        json={"company": "Stripe", "role": "SWE Intern", "status": "Applied"},
        headers=headers,
    )
    assert create.status_code == 201

    dup = client.post(
        "/api/jobs/check-duplicate",
        params={"company": "Stripe", "role": "SWE Intern"},
        headers=headers,
    )
    assert dup.status_code == 200
    assert dup.json()["is_duplicate"] is True

    csv_res = client.get("/api/jobs/export/csv", headers=headers)
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]
    assert "Stripe" in csv_res.text


def test_docx_resume_upload_with_version_label():
    headers = _signup_and_headers("docx@example.com")
    doc = Document()
    doc.add_paragraph("Jane Doe - Python FastAPI PostgreSQL Docker")
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)

    res = client.post(
        "/api/resumes/upload",
        data={"title": "Backend Resume", "version_label": "v2-tailored"},
        files={"file": ("resume.docx", buf.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        headers=headers,
    )
    assert res.status_code == 201, res.text
    body = res.json()
    assert "v2-tailored" in body["title"]
    assert "python" in [s.lower() for s in body["extracted_skills"]]
