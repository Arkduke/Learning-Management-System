from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Iterable

from .enums import Role


@dataclass(frozen=True, slots=True)
class User:
    id: str
    name: str
    role: Role


@dataclass(frozen=True, slots=True)
class Lesson(ABC):
    id: str
    title: str

    @property
    @abstractmethod
    def lesson_kind(self) -> str:
        """Human-readable lesson type identifier."""


@dataclass(frozen=True, slots=True)
class VideoLesson(Lesson):
    video_url: str
    duration_minutes: int

    @property
    def lesson_kind(self) -> str:
        return "video"


@dataclass(frozen=True, slots=True)
class QuizLesson(Lesson):
    question_count: int
    passing_score: int

    @property
    def lesson_kind(self) -> str:
        return "quiz"


@dataclass(frozen=True, slots=True)
class DocumentLesson(Lesson):
    document_url: str

    @property
    def lesson_kind(self) -> str:
        return "document"


@dataclass(frozen=True, slots=True)
class Module:
    id: str
    title: str
    lessons: tuple[Lesson, ...]

    def lesson_ids(self) -> tuple[str, ...]:
        return tuple(lesson.id for lesson in self.lessons)


@dataclass(frozen=True, slots=True)
class Course:
    id: str
    title: str
    instructor_id: str
    modules: tuple[Module, ...]

    def all_lessons(self) -> tuple[Lesson, ...]:
        lessons: list[Lesson] = []
        for module in self.modules:
            lessons.extend(module.lessons)
        return tuple(lessons)

    def all_lesson_ids(self) -> tuple[str, ...]:
        return tuple(lesson.id for lesson in self.all_lessons())

    def contains_lesson(self, lesson_id: str) -> bool:
        return lesson_id in set(self.all_lesson_ids())

    @property
    def lesson_count(self) -> int:
        return len(self.all_lessons())


@dataclass(slots=True)
class Enrollment:
    id: str
    course_id: str
    student_id: str
    completed_lesson_ids: set[str] = field(default_factory=set)

    def complete_lesson(self, lesson_id: str) -> None:
        self.completed_lesson_ids.add(lesson_id)

    def has_completed(self, lesson_id: str) -> bool:
        return lesson_id in self.completed_lesson_ids

    def completion_percentage(self, course: Course) -> float:
        if course.lesson_count == 0:
            return 0.0
        return round((len(self.completed_lesson_ids) / course.lesson_count) * 100, 2)


def ensure_unique_ids(values: Iterable[str]) -> bool:
    materialized = tuple(values)
    return len(materialized) == len(set(materialized))
