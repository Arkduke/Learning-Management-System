from __future__ import annotations

from learnflow.bootstrap import build_in_memory_service
from learnflow.domain.enums import Role
from learnflow.domain.models import Course, DocumentLesson, Module, QuizLesson, User, VideoLesson


def main() -> None:
    service = build_in_memory_service()

    instructor = User(id="instructor-1", name="Instructor", role=Role.INSTRUCTOR)
    student = User(id="student-1", name="Student", role=Role.STUDENT)

    service.register_user(instructor)
    service.register_user(student)

    course = Course(
        id="course-1",
        title="LearnFlow Demo Course",
        instructor_id=instructor.id,
        modules=(
            Module(
                id="module-1",
                title="Getting Started",
                lessons=(
                    VideoLesson(
                        id="lesson-1",
                        title="Welcome Video",
                        video_url="https://example.com/welcome",
                        duration_minutes=8,
                    ),
                    QuizLesson(
                        id="lesson-2",
                        title="Basics Quiz",
                        question_count=5,
                        passing_score=60,
                    ),
                    DocumentLesson(
                        id="lesson-3",
                        title="Reference Notes",
                        document_url="https://example.com/notes.pdf",
                    ),
                ),
            ),
        ),
    )

    service.create_course(actor_id=instructor.id, course=course)
    service.enroll_student(
        actor_id=student.id,
        student_id=student.id,
        course_id=course.id,
        enrollment_id="enrollment-1",
    )

    print(f"Course: {course.title}")
    print(f"Student enrolled: {student.name}")
    print(f"Initial progress: {service.get_course_progress(student.id, course.id):.2f}%")

    for lesson_id in ("lesson-1", "lesson-2", "lesson-3"):
        progress = service.mark_lesson_complete(
            student_id=student.id,
            course_id=course.id,
            lesson_id=lesson_id,
        )
        print(f"Completed {lesson_id}; progress = {progress:.2f}%")


if __name__ == "__main__":
    main()
