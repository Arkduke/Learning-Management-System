from __future__ import annotations

from learnflow.application.services import LearningManagementService
from learnflow.infrastructure.memory_repositories import (
    InMemoryCourseRepository,
    InMemoryEnrollmentRepository,
    InMemoryUserRepository,
)


def build_in_memory_service() -> LearningManagementService:
    return LearningManagementService(
        users=InMemoryUserRepository(),
        courses=InMemoryCourseRepository(),
        enrollments=InMemoryEnrollmentRepository(),
    )
