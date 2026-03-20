from __future__ import annotations

from dataclasses import dataclass, field

from learnflow.domain.models import Course, Enrollment, User
from learnflow.domain.repositories import CourseRepository, EnrollmentRepository, UserRepository


@dataclass(slots=True)
class InMemoryUserRepository(UserRepository):
    _users: dict[str, User] = field(default_factory=dict)

    def add(self, user: User) -> None:
        self._users[user.id] = user

    def get(self, user_id: str) -> User | None:
        return self._users.get(user_id)


@dataclass(slots=True)
class InMemoryCourseRepository(CourseRepository):
    _courses: dict[str, Course] = field(default_factory=dict)

    def add(self, course: Course) -> None:
        self._courses[course.id] = course

    def get(self, course_id: str) -> Course | None:
        return self._courses.get(course_id)

    def remove(self, course_id: str) -> None:
        self._courses.pop(course_id, None)


@dataclass(slots=True)
class InMemoryEnrollmentRepository(EnrollmentRepository):
    _enrollments: dict[str, Enrollment] = field(default_factory=dict)
    _index: dict[tuple[str, str], str] = field(default_factory=dict)

    def add(self, enrollment: Enrollment) -> None:
        self._enrollments[enrollment.id] = enrollment
        self._index[(enrollment.student_id, enrollment.course_id)] = enrollment.id

    def get_by_student_and_course(self, student_id: str, course_id: str) -> Enrollment | None:
        enrollment_id = self._index.get((student_id, course_id))
        if enrollment_id is None:
            return None
        return self._enrollments.get(enrollment_id)

    def list_by_course(self, course_id: str) -> list[Enrollment]:
        return [enrollment for enrollment in self._enrollments.values() if enrollment.course_id == course_id]

    def update(self, enrollment: Enrollment) -> None:
        self._enrollments[enrollment.id] = enrollment
        self._index[(enrollment.student_id, enrollment.course_id)] = enrollment.id
