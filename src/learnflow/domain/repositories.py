from __future__ import annotations

from abc import ABC, abstractmethod

from .models import Course, Enrollment, User


class UserRepository(ABC):
    @abstractmethod
    def add(self, user: User) -> None:
        raise NotImplementedError

    @abstractmethod
    def get(self, user_id: str) -> User | None:
        raise NotImplementedError


class CourseRepository(ABC):
    @abstractmethod
    def add(self, course: Course) -> None:
        raise NotImplementedError

    @abstractmethod
    def get(self, course_id: str) -> Course | None:
        raise NotImplementedError

    @abstractmethod
    def remove(self, course_id: str) -> None:
        raise NotImplementedError


class EnrollmentRepository(ABC):
    @abstractmethod
    def add(self, enrollment: Enrollment) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_by_student_and_course(self, student_id: str, course_id: str) -> Enrollment | None:
        raise NotImplementedError

    @abstractmethod
    def list_by_course(self, course_id: str) -> list[Enrollment]:
        raise NotImplementedError

    @abstractmethod
    def update(self, enrollment: Enrollment) -> None:
        raise NotImplementedError
