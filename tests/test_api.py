"""
End-to-end API integration tests - auth, question CRUD, evaluation,
and the endpoints built on top of evaluation history.
"""
import time

class TestAuth:
    def test_register_new_user(self, client):
        response = client.post("/auth/register", json={
            "email": "newuser@example.com",
            "password": "somePassword123",
        })
        assert response.status_code == 200
        assert response.json()["email"] == "newuser@example.com"
        assert "hashed_password" not in response.json()

    def test_duplicate_email_rejected(self, client):
        client.post("/auth/register", json={"email": "dup@example.com", "password": "pw12345678"})
        response = client.post("/auth/register", json={"email": "dup@example.com", "password": "pw12345678"})
        assert response.status_code == 400

    def test_login_returns_token(self, client):
        client.post("/auth/register", json={"email": "login@example.com", "password": "pw12345678"})
        response = client.post("/auth/login", json={"email": "login@example.com", "password": "pw12345678"})
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_wrong_password_rejected(self, client):
        client.post("/auth/register", json={"email": "wrongpw@example.com", "password": "correctPassword"})
        response = client.post("/auth/login", json={"email": "wrongpw@example.com", "password": "wrongPassword"})
        assert response.status_code == 401

    def test_protected_route_requires_token(self, client):
        response = client.get("/auth/me")
        assert response.status_code in (401, 403)

    def test_protected_route_works_with_valid_token(self, client, registered_user):
        response = client.get("/auth/me", headers=registered_user)
        assert response.status_code == 200


class TestQuestionsAndEvaluate:
    def _create_definition_question(self, client, registered_user):
        response = client.post("/questions/", json={
            "title": "What is a hash table?",
            "question_type": "definition",
            "prompt_text": "Explain what a hash table is.",
            "domain": "DSA",
            "rubric": [
                {"concept": "collision handling", "claim": "Hash collisions are handled using chaining or open addressing.", "weight": 1.0},
            ],
            "test_cases": None,
        })
        return response.json()["id"]

    def test_evaluate_requires_auth(self, client):
        response = client.post("/evaluate/", json={"question_id": 1, "answer_text": "test"})
        assert response.status_code in (401, 403)

    def test_evaluate_correct_answer_scores_high(self, client, registered_user):
        qid = self._create_definition_question(client, registered_user)
        response = client.post("/evaluate/", json={
            "question_id": qid,
            "answer_text": "Collisions are handled using chaining or open addressing.",
        }, headers=registered_user)
        assert response.status_code == 200
        assert response.json()["score"] == 1.0

    def test_evaluate_nonexistent_question_returns_404(self, client, registered_user):
        response = client.post("/evaluate/", json={
            "question_id": 999999, "answer_text": "test",
        }, headers=registered_user)
        assert response.status_code == 404

    def test_submit_code_passes_correct_solution(self, client, registered_user):
        q = client.post("/questions/", json={
            "title": "Add two numbers",
            "question_type": "coding",
            "prompt_text": "Sum two integers.",
            "domain": "DSA",
            "rubric": None,
            "test_cases": [{"input": "2 3", "expected_output": "5"}],
        })
        qid = q.json()["id"]
        response = client.post("/submit-code/", json={
            "question_id": qid,
            "code": "a, b = map(int, input().split())\nprint(a + b)",
        }, headers=registered_user)
        assert response.status_code == 200
        assert response.json()["score"] == 1.0


class TestHistoryAndSkillGraph:
    def test_history_reflects_submitted_evaluations(self, client, registered_user):
        q = client.post("/questions/", json={
            "title": "History test question",
            "question_type": "definition",
            "prompt_text": "Test.",
            "domain": "DSA",
            "rubric": [{"concept": "x", "claim": "x is true.", "weight": 1.0}],
            "test_cases": None,
        })
        qid = q.json()["id"]
        client.post("/evaluate/", json={"question_id": qid, "answer_text": "x is true."}, headers=registered_user)

        response = client.get("/history/", headers=registered_user)
        assert response.status_code == 200
        titles = [item["question_title"] for item in response.json()]
        assert "History test question" in titles

    def test_skill_graph_reflects_domain_scores(self, client, registered_user):
        q = client.post("/questions/", json={
            "title": "Skill graph test question",
            "question_type": "definition",
            "prompt_text": "Test.",
            "domain": "TestDomain",
            "rubric": [{"concept": "x", "claim": "x is true.", "weight": 1.0}],
            "test_cases": None,
        })
        qid = q.json()["id"]
        client.post("/evaluate/", json={"question_id": qid, "answer_text": "x is true."}, headers=registered_user)

        response = client.get("/skill-graph/", headers=registered_user)
        domains = {d["domain"]: d["mastery_percent"] for d in response.json()["skill_graph"]}
        assert domains.get("TestDomain") == 100.0

class TestEdgeCases:
    def test_empty_answer_text_rejected(self, client, registered_user):
        q = client.post("/questions/", json={
            "title": "Edge case question",
            "question_type": "definition",
            "prompt_text": "Test.",
            "domain": "DSA",
            "rubric": [{"concept": "x", "claim": "x is true.", "weight": 1.0}],
            "test_cases": None,
        })
        qid = q.json()["id"]
        response = client.post("/evaluate/", json={
            "question_id": qid, "answer_text": "",
        }, headers=registered_user)
        assert response.status_code == 422

    def test_whitespace_only_answer_rejected(self, client, registered_user):
        q = client.post("/questions/", json={
            "title": "Edge case question 2",
            "question_type": "definition",
            "prompt_text": "Test.",
            "domain": "DSA",
            "rubric": [{"concept": "x", "claim": "x is true.", "weight": 1.0}],
            "test_cases": None,
        })
        qid = q.json()["id"]
        response = client.post("/evaluate/", json={
            "question_id": qid, "answer_text": "   ",
        }, headers=registered_user)
        assert response.status_code == 422

    def test_empty_code_rejected(self, client, registered_user):
        q = client.post("/questions/", json={
            "title": "Edge case coding question",
            "question_type": "coding",
            "prompt_text": "Test.",
            "domain": "DSA",
            "rubric": None,
            "test_cases": [{"input": "1", "expected_output": "1"}],
        })
        qid = q.json()["id"]
        response = client.post("/submit-code/", json={
            "question_id": qid, "code": "",
        }, headers=registered_user)
        assert response.status_code == 422

    def test_invalid_question_type_rejected(self, client):
        response = client.post("/questions/", json={
            "title": "Bad type",
            "question_type": "essay",  # not a valid type
            "prompt_text": "Test.",
            "domain": "DSA",
            "rubric": None,
            "test_cases": None,
        })
        assert response.status_code == 422

    def test_definition_question_without_rubric_rejected(self, client):
        response = client.post("/questions/", json={
            "title": "Missing rubric",
            "question_type": "definition",
            "prompt_text": "Test.",
            "domain": "DSA",
            "rubric": None,
            "test_cases": None,
        })
        assert response.status_code == 422

    def test_coding_question_without_test_cases_rejected(self, client):
        response = client.post("/questions/", json={
            "title": "Missing test cases",
            "question_type": "coding",
            "prompt_text": "Test.",
            "domain": "DSA",
            "rubric": None,
            "test_cases": None,
        })
        assert response.status_code == 422

    def test_compare_question_without_two_sides_rejected(self, client):
        response = client.post("/questions/", json={
            "title": "One-sided compare",
            "question_type": "compare",
            "prompt_text": "Test.",
            "domain": "Networking",
            "rubric": [{"concept": "x", "claim": "x is true.", "weight": 1.0, "side": "A"}],
            "test_cases": None,
        })
        assert response.status_code == 422

    def test_evaluate_on_question_with_no_rubric_type_mismatch(self, client, registered_user):
        """A coding question submitted to /evaluate/ (wrong endpoint) should fail cleanly."""
        q = client.post("/questions/", json={
            "title": "Coding question for evaluate mismatch test",
            "question_type": "coding",
            "prompt_text": "Test.",
            "domain": "DSA",
            "rubric": None,
            "test_cases": [{"input": "1", "expected_output": "1"}],
        })
        qid = q.json()["id"]
        response = client.post("/evaluate/", json={
            "question_id": qid, "answer_text": "some answer",
        }, headers=registered_user)
        assert response.status_code == 400


class TestInterviewTiming:
    def test_untimed_session_has_no_time_limit(self, client, registered_user):
        response = client.post("/interview/start", json={
            "num_questions": 1, "domain": "DSA",
        }, headers=registered_user)
        assert response.status_code == 200
        assert response.json()["time_limit_seconds"] is None

    def test_timed_out_answer_scores_zero_regardless_of_correctness(self, client, registered_user):
        start = client.post("/interview/start", json={
            "num_questions": 1, "domain": "DSA", "time_limit_seconds": 10,
        }, headers=registered_user)
        session_id = start.json()["session_id"]
        question_type = start.json()["current_question"]["question_type"]

        time.sleep(11)  # exceed the 10-second minimum limit

        payload = {"code": "print(1)"} if question_type == "coding" else {"answer_text": "some answer"}
        response = client.post(f"/interview/{session_id}/answer", json=payload, headers=registered_user)

        assert response.status_code == 200
        assert response.json()["timed_out"] is True
        assert response.json()["score"] == 0.0

    def test_answer_within_time_limit_is_scored_normally(self, client, registered_user):
        start = client.post("/interview/start", json={
            "num_questions": 1, "domain": "DSA", "time_limit_seconds": 300,
        }, headers=registered_user)
        session_id = start.json()["session_id"]
        current_q = start.json()["current_question"]

        if current_q["question_type"] == "coding":
            payload = {"code": "a, b = map(int, input().split())\nprint(a + b)"}
        else:
            payload = {"answer_text": "A test answer"}

        response = client.post(f"/interview/{session_id}/answer", json=payload, headers=registered_user)
        assert response.status_code == 200
        assert response.json()["timed_out"] is False


class TestProfileManagement:
    def test_update_full_name(self, client, registered_user):
        response = client.patch("/auth/me", json={"full_name": "Updated Name"}, headers=registered_user)
        assert response.status_code == 200
        assert response.json()["full_name"] == "Updated Name"

    def test_change_password_then_login_with_new_password(self, client):
        client.post("/auth/register", json={"email": "pwtest@example.com", "password": "originalPass123"})
        login = client.post("/auth/login", json={"email": "pwtest@example.com", "password": "originalPass123"})
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        change = client.post("/auth/change-password", json={
            "current_password": "originalPass123", "new_password": "newPass456",
        }, headers=headers)
        assert change.status_code == 200

        old_login = client.post("/auth/login", json={"email": "pwtest@example.com", "password": "originalPass123"})
        assert old_login.status_code == 401

        new_login = client.post("/auth/login", json={"email": "pwtest@example.com", "password": "newPass456"})
        assert new_login.status_code == 200

    def test_change_password_with_wrong_current_password_rejected(self, client, registered_user):
        response = client.post("/auth/change-password", json={
            "current_password": "definitelyWrongPassword", "new_password": "newPass456",
        }, headers=registered_user)
        assert response.status_code == 401

    def test_stats_reflects_attempts(self, client, registered_user):
        q = client.post("/questions/", json={
            "title": "Stats test question",
            "question_type": "definition",
            "prompt_text": "Test.",
            "domain": "StatsTestDomain",
            "rubric": [{"concept": "x", "claim": "x is true.", "weight": 1.0}],
            "test_cases": None,
        })
        qid = q.json()["id"]
        client.post("/evaluate/", json={"question_id": qid, "answer_text": "x is true."}, headers=registered_user)

        response = client.get("/auth/stats", headers=registered_user)
        assert response.status_code == 200
        assert response.json()["total_questions_attempted"] >= 1