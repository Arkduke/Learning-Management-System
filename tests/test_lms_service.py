from __future__ import annotations

import unittest

from learnflow.application.services import LearningManagementService
from learnflow.bootstrap import build_in_memory_service
from learnflow.domain.enums import Role
from learnflow.domain.exceptions import (
    AccessDeniedError,
    CourseDeletionError,
    DuplicateEnrollmentError,
    LessonAlreadyCompletedError,
)
from learnflow.domain.models import Course, DocumentLesson, Module, QuizLesson, User, VideoLesson


class LearningManagementServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.service: LearningManagementService = build_in_memory_service()
        self.admin = User(id="u-admin", name="Admin", role=Role.ADMIN)
        self.instructor = User(id="u-instructor", name="Instructor", role=Role.INSTRUCTOR)
        self.student = User(id="u-student", name="Student", role=Role.STUDENT)

        for user in (self.admin, self.instructor, self.student):
            self.service.register_user(user)

        self.course = Course(
            id="course-1",
            title="Python Backend Foundations",
            instructor_id=self.instructor.id,
            modules=(
                Module(
                    id="module-1",
                    title="Basics",
                    lessons=(
                        VideoLesson(
                            id="lesson-1",
                            title="Intro Video",
                            video_url="https://example.com/intro",
                            duration_minutes=12,
                        ),
                        QuizLesson(
                            id="lesson-2",
                            title="Intro Quiz",
                            question_count=10,
                            passing_score=70,
                        ),
                    ),
                ),
                Module(
                    id="module-2",
                    title="Reference",
                    lessons=(
                        DocumentLesson(
                            id="lesson-3",
                            title="Architecture Notes",
                            document_url="https://example.com/architecture.pdf",
                        ),
                    ),
                ),
            ),
        )
        self.service.create_course(actor_id=self.instructor.id, course=self.course)

    def test_student_can_enroll_and_progress_is_tracked(self) -> None:
        self.service.enroll_student(
            actor_id=self.student.id,
            student_id=self.student.id,
            course_id=self.course.id,
            enrollment_id="enrollment-1",
        )

        first_progress = self.service.mark_lesson_complete(
            student_id=self.student.id,
            course_id=self.course.id,
            lesson_id="lesson-1",
        )
        second_progress = self.service.mark_lesson_complete(
            student_id=self.student.id,
            course_id=self.course.id,
            lesson_id="lesson-2",
        )

        self.assertEqual(33.33, first_progress)
        self.assertEqual(66.67, second_progress)
        self.assertEqual(66.67, self.service.get_course_progress(self.student.id, self.course.id))

    def test_duplicate_enrollment_is_rejected(self) -> None:
        self.service.enroll_student(
            actor_id=self.admin.id,
            student_id=self.student.id,
            course_id=self.course.id,
            enrollment_id="enrollment-1",
        )

        with self.assertRaises(DuplicateEnrollmentError):
            self.service.enroll_student(
                actor_id=self.admin.id,
                student_id=self.student.id,
                course_id=self.course.id,
                enrollment_id="enrollment-2",
            )

    def test_unenrolled_student_cannot_complete_lesson(self) -> None:
        with self.assertRaises(AccessDeniedError):
            self.service.mark_lesson_complete(
                student_id=self.student.id,
                course_id=self.course.id,
                lesson_id="lesson-1",
            )

    def test_lesson_cannot_be_completed_twice(self) -> None:
        self.service.enroll_student(
            actor_id=self.student.id,
            student_id=self.student.id,
            course_id=self.course.id,
            enrollment_id="enrollment-1",
        )
        self.service.mark_lesson_complete(
            student_id=self.student.id,
            course_id=self.course.id,
            lesson_id="lesson-1",
        )

        with self.assertRaises(LessonAlreadyCompletedError):
            self.service.mark_lesson_complete(
                student_id=self.student.id,
                course_id=self.course.id,
                lesson_id="lesson-1",
            )

    def test_course_with_active_students_cannot_be_deleted(self) -> None:
        self.service.enroll_student(
            actor_id=self.admin.id,
            student_id=self.student.id,
            course_id=self.course.id,
            enrollment_id="enrollment-1",
        )

        with self.assertRaises(CourseDeletionError):
            self.service.delete_course(actor_id=self.instructor.id, course_id=self.course.id)


if __name__ == "__main__":
    unittest.main()
