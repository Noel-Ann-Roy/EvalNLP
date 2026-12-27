import random
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.interview_session import InterviewSession
from app.models.question import Question
from app.models.evaluation import Evaluation
from app.nlp.scoring import score_answer
from app.nlp.scoring_compare import score_compare_answer
from app.sandbox.executor import run_code_against_tests
from app.services.skill_graph import compute_skill_graph

ALLOWED_FLAG_TYPES = {
    "tab_switch", "fullscreen_exit", "paste_attempt", "window_blur",
    "no_face", "multiple_faces", "looking_away", "phone_detected",
}


def start_interview(user_id: int, num_questions: int, domain: str | None, time_limit_seconds: int | None, db: Session) -> InterviewSession:
    query = db.query(Question).filter(Question.question_type != "prompt_image")
    if domain:
        query = query.filter(Question.domain == domain)
    else:
        skill_graph = compute_skill_graph(user_id, db)
        if skill_graph:
            weakest_domain = skill_graph[0]["domain"]
            weak_query = query.filter(Question.domain == weakest_domain)
            if weak_query.count() >= num_questions:
                query = weak_query

    all_questions = query.all()
    if not all_questions:
        raise ValueError("No questions available for this domain")

    selected = random.sample(all_questions, min(num_questions, len(all_questions)))
    question_ids = [q.id for q in selected]

    session = InterviewSession(
        user_id=user_id, question_ids=question_ids, current_index=0, status="in_progress",
        time_limit_seconds=time_limit_seconds, proctoring_flags=[],
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def get_session(session_id: int, user_id: int, db: Session) -> InterviewSession:
    session = (
        db.query(InterviewSession)
        .filter(InterviewSession.id == session_id, InterviewSession.user_id == user_id)
        .first()
    )
    if not session:
        raise ValueError("Interview session not found")
    return session


def get_current_question(session: InterviewSession, db: Session) -> Question | None:
    if session.current_index >= len(session.question_ids):
        return None
    question_id = session.question_ids[session.current_index]
    return db.query(Question).filter(Question.id == question_id).first()


def record_flag(session_id: int, user_id: int, flag_type: str, db: Session) -> dict:
    if flag_type not in ALLOWED_FLAG_TYPES:
        raise ValueError(f"Unknown flag type: {flag_type}")

    session = get_session(session_id, user_id, db)
    flags = list(session.proctoring_flags or [])
    flags.append({"type": flag_type, "at": datetime.now(timezone.utc).isoformat()})
    session.proctoring_flags = flags
    db.commit()

    return {"total_flags": len(flags)}


def _seconds_elapsed_on_current_question(session: InterviewSession) -> float | None:
    if not session.question_started_at:
        return None
    now = datetime.now(timezone.utc)
    started = session.question_started_at
    if started.tzinfo is None:
        started = started.replace(tzinfo=timezone.utc)
    return (now - started).total_seconds()


def submit_interview_answer(
    session_id: int,
    user_id: int,
    db: Session,
    answer_text: str | None = None,
    code: str | None = None,
) -> dict:
    session = get_session(session_id, user_id, db)
    if session.status == "completed":
        raise ValueError("This interview session is already completed")

    question = get_current_question(session, db)
    if not question:
        raise ValueError("No current question - session may already be complete")

    elapsed = _seconds_elapsed_on_current_question(session)
    timed_out = (
        session.time_limit_seconds is not None
        and elapsed is not None
        and elapsed > session.time_limit_seconds
    )

    if timed_out:
        score = 0.0
        evaluation = Evaluation(
            user_id=user_id, question_id=question.id, session_id=session.id,
            score=score, domain=question.domain, concept_results=None,
            answer_text=answer_text, submitted_code=code,
        )
    elif question.question_type in ("definition", "compare"):
        if not answer_text:
            raise ValueError("answer_text is required for this question type")
        if question.question_type == "definition":
            result = score_answer(answer_text, question.rubric)
        else:
            result = score_compare_answer(answer_text, question.rubric)
        score = result["score"]
        concept_results = [{"concept": c["concept"], "status": c["status"]} for c in result["concept_results"]]
        evaluation = Evaluation(
            user_id=user_id, question_id=question.id, session_id=session.id,
            score=score, domain=question.domain, concept_results=concept_results,
            answer_text=answer_text,
        )
    else:
        if not code:
            raise ValueError("code is required for this question type")
        result = run_code_against_tests(code, question.test_cases)
        score = result["score"]
        evaluation = Evaluation(
            user_id=user_id, question_id=question.id, session_id=session.id,
            score=score, domain=question.domain, concept_results=None,
            submitted_code=code,
        )

    db.add(evaluation)
    session.current_index += 1
    session.question_started_at = datetime.now(timezone.utc)

    if session.current_index >= len(session.question_ids):
        session.status = "completed"
        session.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(session)

    return {
        "question_id": question.id,
        "score": score,
        "timed_out": timed_out,
        "time_taken_seconds": round(elapsed, 1) if elapsed is not None else None,
        "session_status": session.status,
        "questions_remaining": len(session.question_ids) - session.current_index,
    }


def get_interview_report(session_id: int, user_id: int, db: Session) -> dict:
    session = get_session(session_id, user_id, db)
    evaluations = (
        db.query(Evaluation, Question.title, Question.question_type)
        .join(Question, Evaluation.question_id == Question.id)
        .filter(Evaluation.session_id == session.id)
        .order_by(Evaluation.created_at.asc())
        .all()
    )

    flags = session.proctoring_flags or []
    flag_counts: dict[str, int] = {}
    for f in flags:
        flag_counts[f["type"]] = flag_counts.get(f["type"], 0) + 1

    if not evaluations:
        return {
            "session_id": session.id, "status": session.status,
            "questions_attempted": 0, "average_score": 0.0,
            "domain_breakdown": {}, "weak_concepts": [], "duration_seconds": None,
            "question_results": [], "flag_counts": flag_counts, "total_flags": len(flags),
        }

    average_score = sum(ev.score for ev, _, _ in evaluations) / len(evaluations)

    domain_totals: dict[str, list[float]] = {}
    for ev, _, _ in evaluations:
        domain_totals.setdefault(ev.domain, []).append(ev.score)
    domain_breakdown = {
        domain: round(sum(scores) / len(scores) * 100, 2) for domain, scores in domain_totals.items()
    }

    weak_concepts = []
    question_results = []
    for ev, title, q_type in evaluations:
        for cr in (ev.concept_results or []):
            if cr.get("status") in ("contradicted", "omitted"):
                weak_concepts.append(cr.get("concept"))
        question_results.append({
            "question_title": title,
            "question_type": q_type,
            "domain": ev.domain,
            "score": ev.score,
        })

    duration_seconds = None
    if session.completed_at and session.started_at:
        duration_seconds = (session.completed_at - session.started_at).total_seconds()

    return {
        "session_id": session.id,
        "status": session.status,
        "questions_attempted": len(evaluations),
        "average_score": round(average_score, 4),
        "domain_breakdown": domain_breakdown,
        "weak_concepts": weak_concepts,
        "duration_seconds": duration_seconds,
        "question_results": question_results,
        "flag_counts": flag_counts,
        "total_flags": len(flags),
    }