"""
Quiz Service
Business logic for quiz operations, submissions, and scoring.
"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models.quiz import Quiz
from src.models.question import Question
from src.models.quiz_attempt import QuizAttempt
from src.models.chapter import Chapter


class QuizService:
    """Service for quiz operations."""

    async def get_quiz_by_chapter_slug(
        self,
        db: AsyncSession,
        chapter_slug: str,
    ) -> Optional[dict]:
        """
        Get quiz for a chapter by chapter slug.

        Args:
            db: Database session
            chapter_slug: Chapter URL slug

        Returns:
            Quiz dictionary with questions, or None if not found
        """
        # First get the chapter
        chapter_query = select(Chapter).where(Chapter.slug == chapter_slug)
        chapter_result = await db.execute(chapter_query)
        chapter = chapter_result.scalar_one_or_none()

        if not chapter:
            return None

        # Get the quiz with questions
        query = (
            select(Quiz)
            .where(Quiz.chapter_id == chapter.id)
            .options(selectinload(Quiz.questions))
        )
        result = await db.execute(query)
        quiz = result.scalar_one_or_none()

        if not quiz:
            return None

        return self._quiz_to_dict(quiz)

    async def get_quiz_by_id(
        self,
        db: AsyncSession,
        quiz_id: str,
    ) -> Optional[Quiz]:
        """
        Get quiz by ID with questions loaded.

        Args:
            db: Database session
            quiz_id: Quiz UUID

        Returns:
            Quiz object or None
        """
        query = (
            select(Quiz)
            .where(Quiz.id == quiz_id)
            .options(selectinload(Quiz.questions))
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def submit_quiz(
        self,
        db: AsyncSession,
        user_id: str,
        quiz_id: str,
        answers: dict[str, int],
        time_taken: Optional[int] = None,
    ) -> dict:
        """
        Submit quiz answers and calculate score.

        Args:
            db: Database session
            user_id: User UUID
            quiz_id: Quiz UUID
            answers: Dict mapping question_id to selected answer index
            time_taken: Time taken in seconds

        Returns:
            Quiz attempt result with score and feedback
        """
        quiz = await self.get_quiz_by_id(db, quiz_id)
        if not quiz:
            raise ValueError("Quiz not found")

        # Calculate score
        score = 0
        total = len(quiz.questions)
        question_results = []

        for question in quiz.questions:
            user_answer = answers.get(question.id)
            is_correct = user_answer is not None and question.is_correct(user_answer)
            if is_correct:
                score += 1

            question_results.append({
                "question_id": question.id,
                "question_text": question.question_text,
                "options": question.options,
                "correct_answer": question.correct_answer,
                "user_answer": user_answer,
                "is_correct": is_correct,
                "explanation": question.explanation,
            })

        # Determine if passed
        percentage = (score / total * 100) if total > 0 else 0
        passed = percentage >= quiz.passing_score

        # Create attempt record
        attempt = QuizAttempt(
            user_id=user_id,
            quiz_id=quiz_id,
            score=score,
            total_questions=total,
            answers=answers,
            passed=passed,
            time_taken=time_taken,
        )
        db.add(attempt)
        await db.commit()
        await db.refresh(attempt)

        return {
            "attempt_id": attempt.id,
            "quiz_id": quiz_id,
            "quiz_title": quiz.title,
            "score": score,
            "total_questions": total,
            "percentage": round(percentage, 1),
            "passed": passed,
            "passing_score": quiz.passing_score,
            "time_taken": time_taken,
            "questions": question_results,
            "created_at": attempt.created_at.isoformat(),
        }

    async def get_user_attempts(
        self,
        db: AsyncSession,
        user_id: str,
        quiz_id: Optional[str] = None,
        limit: int = 10,
    ) -> list[dict]:
        """
        Get user's quiz attempts.

        Args:
            db: Database session
            user_id: User UUID
            quiz_id: Optional quiz ID to filter by
            limit: Maximum number of attempts to return

        Returns:
            List of attempt dictionaries
        """
        query = (
            select(QuizAttempt)
            .where(QuizAttempt.user_id == user_id)
            .options(selectinload(QuizAttempt.quiz))
            .order_by(QuizAttempt.created_at.desc())
            .limit(limit)
        )

        if quiz_id:
            query = query.where(QuizAttempt.quiz_id == quiz_id)

        result = await db.execute(query)
        attempts = result.scalars().all()

        return [
            {
                "id": attempt.id,
                "quiz_id": attempt.quiz_id,
                "quiz_title": attempt.quiz.title if attempt.quiz else None,
                "score": attempt.score,
                "total_questions": attempt.total_questions,
                "percentage": attempt.percentage,
                "passed": attempt.passed,
                "time_taken": attempt.time_taken,
                "created_at": attempt.created_at.isoformat(),
            }
            for attempt in attempts
        ]

    async def get_attempt_by_id(
        self,
        db: AsyncSession,
        attempt_id: str,
        user_id: str,
    ) -> Optional[dict]:
        """
        Get a specific quiz attempt with full details.

        Args:
            db: Database session
            attempt_id: Attempt UUID
            user_id: User UUID (for authorization)

        Returns:
            Attempt dictionary with question details, or None
        """
        query = (
            select(QuizAttempt)
            .where(QuizAttempt.id == attempt_id)
            .where(QuizAttempt.user_id == user_id)
            .options(selectinload(QuizAttempt.quiz).selectinload(Quiz.questions))
        )
        result = await db.execute(query)
        attempt = result.scalar_one_or_none()

        if not attempt:
            return None

        quiz = attempt.quiz
        question_results = []

        for question in quiz.questions:
            user_answer = attempt.answers.get(question.id)
            is_correct = user_answer is not None and question.is_correct(user_answer)

            question_results.append({
                "question_id": question.id,
                "question_text": question.question_text,
                "options": question.options,
                "correct_answer": question.correct_answer,
                "user_answer": user_answer,
                "is_correct": is_correct,
                "explanation": question.explanation,
            })

        return {
            "id": attempt.id,
            "quiz_id": attempt.quiz_id,
            "quiz_title": quiz.title,
            "score": attempt.score,
            "total_questions": attempt.total_questions,
            "percentage": attempt.percentage,
            "passed": attempt.passed,
            "passing_score": quiz.passing_score,
            "time_taken": attempt.time_taken,
            "questions": question_results,
            "created_at": attempt.created_at.isoformat(),
        }

    async def get_chapter_quiz_stats(
        self,
        db: AsyncSession,
        user_id: str,
        chapter_slug: str,
    ) -> Optional[dict]:
        """
        Get user's quiz statistics for a chapter.

        Args:
            db: Database session
            user_id: User UUID
            chapter_slug: Chapter URL slug

        Returns:
            Stats dictionary or None if no quiz exists
        """
        # Get chapter
        chapter_query = select(Chapter).where(Chapter.slug == chapter_slug)
        chapter_result = await db.execute(chapter_query)
        chapter = chapter_result.scalar_one_or_none()

        if not chapter:
            return None

        # Get quiz
        quiz_query = select(Quiz).where(Quiz.chapter_id == chapter.id)
        quiz_result = await db.execute(quiz_query)
        quiz = quiz_result.scalar_one_or_none()

        if not quiz:
            return None

        # Get user's attempts for this quiz
        attempts_query = (
            select(QuizAttempt)
            .where(QuizAttempt.quiz_id == quiz.id)
            .where(QuizAttempt.user_id == user_id)
            .order_by(QuizAttempt.created_at.desc())
        )
        attempts_result = await db.execute(attempts_query)
        attempts = attempts_result.scalars().all()

        if not attempts:
            return {
                "quiz_id": quiz.id,
                "quiz_title": quiz.title,
                "attempts_count": 0,
                "best_score": None,
                "latest_score": None,
                "passed": False,
            }

        best_attempt = max(attempts, key=lambda a: a.percentage)
        latest_attempt = attempts[0]

        return {
            "quiz_id": quiz.id,
            "quiz_title": quiz.title,
            "attempts_count": len(attempts),
            "best_score": {
                "score": best_attempt.score,
                "total": best_attempt.total_questions,
                "percentage": best_attempt.percentage,
            },
            "latest_score": {
                "score": latest_attempt.score,
                "total": latest_attempt.total_questions,
                "percentage": latest_attempt.percentage,
            },
            "passed": any(a.passed for a in attempts),
        }

    def _quiz_to_dict(self, quiz: Quiz) -> dict:
        """Convert quiz to dictionary without correct answers (for quiz taking)."""
        return {
            "id": quiz.id,
            "chapter_id": quiz.chapter_id,
            "title": quiz.title,
            "description": quiz.description,
            "question_count": len(quiz.questions),
            "passing_score": quiz.passing_score,
            "questions": [
                {
                    "id": q.id,
                    "order": q.order,
                    "question_text": q.question_text,
                    "options": q.options,
                    # Note: correct_answer is NOT included here
                }
                for q in sorted(quiz.questions, key=lambda x: x.order)
            ],
        }


# Global service instance
quiz_service = QuizService()
