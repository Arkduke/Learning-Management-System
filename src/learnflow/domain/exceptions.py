class LearnFlowError(Exception):
    """Base exception for LMS domain and application errors."""


class AuthorizationError(LearnFlowError):
    """Raised when a user is not allowed to perform an action."""


class ValidationError(LearnFlowError):
    """Raised when provided data is invalid for the current state."""


class NotFoundError(LearnFlowError):
    """Raised when an entity is missing."""


class EnrollmentError(LearnFlowError):
    """Raised when enrollment constraints are violated."""


class DuplicateEnrollmentError(EnrollmentError):
    """Raised when a student enrolls in the same course twice."""


class AccessDeniedError(EnrollmentError):
    """Raised when a student tries to access a course without enrollment."""


class LessonCompletionError(LearnFlowError):
    """Raised when lesson completion rules are violated."""


class LessonAlreadyCompletedError(LessonCompletionError):
    """Raised when a lesson is marked complete more than once."""


class CourseDeletionError(LearnFlowError):
    """Raised when a course cannot be deleted safely."""
