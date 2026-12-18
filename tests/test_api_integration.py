from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.main import app


def test_health_endpoint():
    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "ok"
        assert data["database"] == "connected"
        assert data["ml_model_mode"] == "ml"


def test_full_citizen_and_clerk_e2e_journey():
    with TestClient(app) as client:
        # 1. Citizen submits an English grievance
        submit_res = client.post(
            "/api/petitions",
            json={
                "text": "Sewage water is mixing with the drinking water pipeline in T. Nagar, Ward 136, Chennai. Families are falling sick.",
                "language_hint": "en",
                "location": "T. Nagar, Ward 136, Chennai",
                "citizen_name": "E2E Tester",
                "citizen_contact": "e2e@example.com",
            },
        )
        assert submit_res.status_code == 201
        created = submit_res.json()
        pid = created["petition_id"]
        assert pid.startswith("PTN-2026-")
        assert created["detected_language"] == "en"
        assert created["predicted_department"] == "Water"
        assert created["predicted_urgency"] in {"Critical", "High"}
        assert len(created["urgency_reason"]) > 10
        assert len(created["summary"]) > 10

        # 2. Submit a paraphrased duplicate & verify duplicate detection
        dup_res = client.post(
            "/api/petitions",
            json={
                "text": "Foul-smelling sewage-contaminated tap water is coming into homes in T. Nagar Ward 136.",
                "location": "T. Nagar, Ward 136, Chennai",
            },
        )
        assert dup_res.status_code == 201
        dup_data = dup_res.json()
        assert any(d["petition_id"] == pid for d in dup_data["duplicates"])

        # 3. Citizen tracks petition
        track_res = client.get(f"/api/petitions/{pid}")
        assert track_res.status_code == 200
        assert track_res.json()["status"] == "Submitted"

        # 4. Clerk logs in
        login_res = client.post(
            "/api/auth/login",
            json={"email": "clerk@civic.gov.in", "password": "Clerk@2026"},
        )
        assert login_res.status_code == 200
        clerk_token = login_res.json()["access_token"]
        headers = {"Authorization": f"Bearer {clerk_token}"}

        # 5. Clerk lists and filters petitions
        list_res = client.get("/api/petitions?department=Water&page=1&page_size=10", headers=headers)
        assert list_res.status_code == 200
        assert list_res.json()["total"] >= 1

        # 6. Clerk inspects petition detail
        detail_res = client.get(f"/api/petitions/{pid}/detail", headers=headers)
        assert detail_res.status_code == 200
        assert "department_probabilities" in detail_res.json()

        # 7. Clerk assigns officer & overrides/confirms triage
        triage_res = client.patch(
            f"/api/petitions/{pid}/triage",
            headers=headers,
            json={
                "assigned_department": "Water",
                "final_urgency": "Critical",
                "assigned_officer": "Er. K. Ramesh",
                "mark_reviewed": True,
                "note": "Dispatched emergency water quality team.",
            },
        )
        assert triage_res.status_code == 200
        assert triage_res.json()["assigned_officer"] == "Er. K. Ramesh"
        assert triage_res.json()["needs_human_review"] is False

        # 8. Clerk updates status to In Progress
        status_res = client.patch(
            f"/api/petitions/{pid}/status",
            headers=headers,
            json={"status": "In Progress", "note": "Pipeline valve isolated for repair."},
        )
        assert status_res.status_code == 200
        assert status_res.json()["status"] == "In Progress"

        # 9. Citizen verifies updated status & notifications
        track_updated = client.get(f"/api/petitions/{pid}")
        assert track_updated.status_code == 200
        assert track_updated.json()["status"] == "In Progress"
        assert len(track_updated.json()["notifications"]) >= 2


def test_multilingual_and_validation_edge_cases():
    with TestClient(app) as client:
        # Tamil, Hindi, Telugu
        for text, expected_lang in [
            ("எங்கள் பகுதியில் குடிநீர் குழாயில் கழிவுநீர் கலந்து வருகிறது.", "ta"),
            ("बिजली का तार टूटकर सड़क पर गिर गया है और चिंगारियां निकल रही हैं।", "hi"),
            ("మా వీధిలో తాగునీటి పైపులో మురుగునీరు కలుస్తోంది.", "te"),
        ]:
            r = client.post("/api/petitions", json={"text": text, "location": "T. Nagar, Chennai"})
            assert r.status_code == 201
            assert r.json()["detected_language"] == expected_lang

        # Empty / too short complaint -> 422
        assert client.post("/api/petitions", json={"text": "   ", "location": "Adyar"}).status_code == 422
        assert client.post("/api/petitions", json={"text": "bad road", "location": "Adyar"}).status_code == 422

        # Too long complaint (>5000 chars) -> 422
        assert client.post("/api/petitions", json={"text": "A" * 5005, "location": "Adyar"}).status_code == 422

        # Missing location -> handled gracefully
        no_loc = client.post(
            "/api/petitions",
            json={"text": "Streetlights are not working for four days on our main avenue."},
        )
        assert no_loc.status_code == 201
        assert no_loc.json()["location"] == "Unspecified Location"

        # Non-existent petition -> 404
        assert client.get("/api/petitions/PTN-9999-99999").status_code == 404

        # Auth & RBAC checks
        assert client.get("/api/petitions").status_code == 401
        cit_login = client.post(
            "/api/auth/login",
            json={"email": "citizen@example.com", "password": "Citizen@2026"},
        )
        assert cit_login.status_code == 200
        cit_token = cit_login.json()["access_token"]
        assert client.get("/api/petitions", headers={"Authorization": f"Bearer {cit_token}"}).status_code == 403
