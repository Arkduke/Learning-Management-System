from __future__ import annotations

from dataclasses import dataclass

from learnflow.domain.enums import Role
from learnflow.domain.exceptions import (
    AccessDeniedError,
    AuthorizationError,
    CourseDeletionError,
    DuplicateEnrollmentError,
    LessonAlreadyCompletedError,
    NotFoundError,
    ValidationError,
)
from learnflow.domain.models import Course, Enrollment, User, ensure_unique_ids
from learnflow.domain.repositories import CourseRepository, EnrollmentRepository, UserRepository


@dataclass(slots=True)
class LearningManagementService:
    users: UserRepository
    courses: CourseRepository
    enrollments: EnrollmentRepository

    def register_user(self, user: User) -> None:
        self.users.add(user)

    def create_course(self, actor_id: str, course: Course) -> None:
        actor = self._require_user(actor_id)
        if actor.role not in {Role.ADMIN, Role.INSTRUCTOR}:
            raise AuthorizationError("Only admins and instructors can create courses.")
        if actor.role == Role.INSTRUCTOR and course.instructor_id != actor.id:
            raise AuthorizationError("Instructors can only create courses owned by themselves.")
        self._validate_course(course)
        self.courses.add(course)

    def enroll_student(self, actor_id: str, student_id: str, course_id: str, enrollment_id: str) -> Enrollment:
        actor = self._require_user(actor_id)
        student = self._require_user(student_id)
        course = self._require_course(course_id)

        if actor.role not in {Role.ADMIN, Role.STUDENT}:
            raise AuthorizationError("Only admins or students can create enrollments.")
        if actor.role == Role.STUDENT and actor.id != student_id:
            raise AuthorizationError("Students can only enroll themselves.")
        if student.role != Role.STUDENT:
            raise ValidationError("Only users with the student role can be enrolled.")
        if self.enrollments.get_by_student_and_course(student_id=student.id, course_id=course.id):
            raise DuplicateEnrollmentError("Student is already enrolled in this course.")

        enrollment = Enrollment(id=enrollment_id, course_id=course.id, student_id=student.id)
        self.enrollments.add(enrollment)
        return enrollment

    def mark_lesson_complete(self, student_id: str, course_id: str, lesson_id: str) -> float:
        self._require_student(student_id)
        course = self._require_course(course_id)
        if not course.contains_lesson(lesson_id):
            raise NotFoundError(f"Lesson '{lesson_id}' was not found in course '{course_id}'.")

        enrollment = self.enrollments.get_by_student_and_course(student_id=student_id, course_id=course_id)
        if enrollment is None:
            raise AccessDeniedError("Student must be enrolled before accessing course content.")
        if enrollment.has_completed(lesson_id):
            raise LessonAlreadyCompletedError("Lesson was already completed by this student.")

        enrollment.complete_lesson(lesson_id)
        self.enrollments.update(enrollment)
        return enrollment.completion_percentage(course)

    def get_course_progress(self, student_id: str, course_id: str) -> float:
        course = self._require_course(course_id)
        enrollment = self.enrollments.get_by_student_and_course(student_id=student_id, course_id=course_id)
        if enrollment is None:
            raise AccessDeniedError("Student must be enrolled before progress can be queried.")
        return enrollment.completion_percentage(course)

    def delete_course(self, actor_id: str, course_id: str) -> None:
        actor = self._require_user(actor_id)
        course = self._require_course(course_id)
        if actor.role not in {Role.ADMIN, Role.INSTRUCTOR}:
            raise AuthorizationError("Only admins and instructors can delete courses.")
        if actor.role == Role.INSTRUCTOR and course.instructor_id != actor.id:
            raise AuthorizationError("Instructors can only delete courses they own.")
        if self.enrollments.list_by_course(course_id):
            raise CourseDeletionError("Course cannot be deleted while students are actively enrolled.")
        self.courses.remove(course_id)

    def _require_user(self, user_id: str) -> User:
        user = self.users.get(user_id)
        if user is None:
            raise NotFoundError(f"User '{user_id}' was not found.")
        return user

    def _require_student(self, user_id: str) -> User:
        user = self._require_user(user_id)
        if user.role != Role.STUDENT:
            raise AuthorizationError("Only students can complete lessons.")
        return user

    def _require_course(self, course_id: str) -> Course:
        course = self.courses.get(course_id)
        if course is None:
            raise NotFoundError(f"Course '{course_id}' was not found.")
        return course

    def _validate_course(self, course: Course) -> None:
        module_ids = tuple(module.id for module in course.modules)
        if not ensure_unique_ids(module_ids):
            raise ValidationError("Module identifiers must be unique within a course.")

        lesson_ids = course.all_lesson_ids()
        if not ensure_unique_ids(lesson_ids):
            raise ValidationError("Lesson identifiers must be unique within a course.")
