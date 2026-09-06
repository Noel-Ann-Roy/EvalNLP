from collections import defaultdict
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models.evaluation import Evaluation
from app.models.follow_up import FollowUpAttempt
from app.services.skill_graph import compute_skill_graph


def compute_heatmap(user_id: int, db: Session) -> dict[str, int]:
    """Returns {date_iso: submission_count} for the past 365 days."""
    cutoff = date.today() - timedelta(days=365)
    evaluations = (
        db.query(Evaluation)
        .filter(Evaluation.user_id == user_id, Evaluation.created_at.isnot(None))
        .all()
    )

    counts: dict[str, int] = defaultdict(int)
    for ev in evaluations:
        ev_date = ev.created_at.date()
        if ev_date >= cutoff:
            counts[ev_date.isoformat()] += 1

    return dict(counts)


def compute_streak(user_id: int, db: Session) -> dict:
    """
    current_streak: consecutive active days ending today or yesterday (still
    "current" if the user hasn't submitted yet today but did yesterday).
    max_streak: longest run of consecutive active days ever.
    """
    evaluations = (
        db.query(Evaluation)
        .filter(Evaluation.user_id == user_id, Evaluation.created_at.isnot(None))
        .all()
    )

    active_dates = sorted({ev.created_at.date() for ev in evaluations})

    if not active_dates:
        return {"current_streak": 0, "max_streak": 0, "total_active_days": 0}

    max_streak = 1
    run = 1
    for i in range(1, len(active_dates)):
        if active_dates[i] == active_dates[i - 1] + timedelta(days=1):
            run += 1
        else:
            run = 1
        max_streak = max(max_streak, run)

    today = date.today()
    last_active = active_dates[-1]

    if last_active not in (today, today - timedelta(days=1)):
        current_streak = 0
    else:
        current_streak = 1
        cursor = last_active
        active_set = set(active_dates)
        while (cursor - timedelta(days=1)) in active_set:
            current_streak += 1
            cursor -= timedelta(days=1)

    return {
        "current_streak": current_streak,
        "max_streak": max_streak,
        "total_active_days": len(active_dates),
    }


BADGE_DEFINITIONS = [
    {"id": "first_verification", "name": "First Verification", "description": "Submit your first evaluation."},
    {"id": "steady_hand", "name": "Steady Hand", "description": "Reach a 3-day streak."},
    {"id": "consistent_verifier", "name": "Consistent Verifier", "description": "Reach a 7-day streak."},
    {"id": "unbroken", "name": "Unbroken", "description": "Reach a 30-day streak."},
    {"id": "ten_confirmed", "name": "Ten Confirmed", "description": "Attempt 10 unique questions."},
    {"id": "half_century", "name": "Half Century", "description": "Attempt 50 unique questions."},
    {"id": "century", "name": "Century", "description": "Attempt 100 unique questions."},
    {"id": "definition_specialist", "name": "Definition Specialist", "description": "Score 80%+ on 10 definition questions."},
    {"id": "comparative_thinker", "name": "Comparative Thinker", "description": "Score 80%+ on 5 compare questions."},
    {"id": "code_verified", "name": "Code Verified", "description": "Score 80%+ on 10 coding questions."},
    {"id": "domain_mastered", "name": "Domain Mastered", "description": "Reach 90%+ mastery in any domain."},
    {"id": "course_corrected", "name": "Course Corrected", "description": "Resolve your first adaptive follow-up."},
    {"id": "clean_sweep", "name": "Clean Sweep", "description": "5 questions in a row with no contradictions."},
]


def compute_badges(user_id: int, db: Session) -> list[dict]:
    evaluations = (
        db.query(Evaluation)
        .filter(Evaluation.user_id == user_id)
        .order_by(Evaluation.created_at.desc())
        .all()
    )

    streak_info = compute_streak(user_id, db)
    skill_graph = compute_skill_graph(user_id, db)

    unique_by_type: dict[str, set[int]] = defaultdict(set)
    high_score_by_type: dict[str, set[int]] = defaultdict(set)

    # question_type isn't stored directly on Evaluation, so we derive it from
    # whether concept_results/submitted_code is present - coding evaluations
    # never have concept_results, NLP ones always do (even if empty list would
    # be unusual, but None means coding).
    for ev in evaluations:
        is_coding = ev.submitted_code is not None
        q_type = "coding" if is_coding else None  # definition/compare distinguished below if needed

    # Simpler and more accurate: join with Question to get real question_type.
    from app.models.question import Question
    rows = (
        db.query(Evaluation, Question.question_type)
        .join(Question, Evaluation.question_id == Question.id)
        .filter(Evaluation.user_id == user_id)
        .all()
    )
    for ev, q_type in rows:
        unique_by_type[q_type].add(ev.question_id)
        if ev.score >= 0.8:
            high_score_by_type[q_type].add(ev.question_id)

    total_unique = len({ev.question_id for ev in evaluations})

    resolved_follow_ups = (
        db.query(FollowUpAttempt)
        .filter(FollowUpAttempt.user_id == user_id, FollowUpAttempt.resolved.is_(True))
        .count()
    )

    # Clean sweep: longest current run (most recent first) of evaluations with
    # no contradicted concept. Coding evaluations (concept_results is None)
    # count as clean by default since there's no concept-level verification.
    clean_run = 0
    for ev in evaluations:
        has_contradiction = any(
            c.get("status") == "contradicted" for c in (ev.concept_results or [])
        )
        if has_contradiction:
            break
        clean_run += 1

    any_domain_mastered = any(d["mastery_percent"] >= 90 for d in skill_graph)

    earned_ids = set()
    if len(evaluations) >= 1:
        earned_ids.add("first_verification")
    if streak_info["current_streak"] >= 3 or streak_info["max_streak"] >= 3:
        earned_ids.add("steady_hand")
    if streak_info["current_streak"] >= 7 or streak_info["max_streak"] >= 7:
        earned_ids.add("consistent_verifier")
    if streak_info["current_streak"] >= 30 or streak_info["max_streak"] >= 30:
        earned_ids.add("unbroken")
    if total_unique >= 10:
        earned_ids.add("ten_confirmed")
    if total_unique >= 50:
        earned_ids.add("half_century")
    if total_unique >= 100:
        earned_ids.add("century")
    if len(high_score_by_type.get("definition", set())) >= 10:
        earned_ids.add("definition_specialist")
    if len(high_score_by_type.get("compare", set())) >= 5:
        earned_ids.add("comparative_thinker")
    if len(high_score_by_type.get("coding", set())) >= 10:
        earned_ids.add("code_verified")
    if any_domain_mastered:
        earned_ids.add("domain_mastered")
    if resolved_follow_ups >= 1:
        earned_ids.add("course_corrected")
    if clean_run >= 5:
        earned_ids.add("clean_sweep")

    return [
        {**badge, "earned": badge["id"] in earned_ids}
        for badge in BADGE_DEFINITIONS
    ]