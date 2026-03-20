# LearnFlow LMS Backend

This repository implements the assignment as a small but production-oriented Python backend for an LMS domain. The code is intentionally structured around clear boundaries instead of a single script.

## Design Summary

The implementation uses a layered architecture:

- `domain`: core entities, value types, repository contracts, and domain errors
- `application`: business workflows such as enrollment, lesson completion, course deletion, and progress tracking
- `infrastructure`: in-memory repository implementations that satisfy the repository contracts

The domain model is open for extension:

- `Lesson` is an abstract base class
- concrete lesson types such as `VideoLesson`, `QuizLesson`, and `DocumentLesson` plug into the same course model
- adding a future lesson type such as `LiveWebinarLesson` only requires a new subclass and no service rewrites

## Why This Structure

- Abstract base classes are used for `Lesson` because lesson types share required behavior and identity, and each subtype must expose a concrete `lesson_kind`
- Repository interfaces decouple storage from business logic, so SQLite or any other persistence layer can replace the in-memory implementation without changing the service layer
- Domain-specific exceptions make edge-case handling explicit and testable
- Business rules live in the application service instead of entities reaching into persistence concerns

## Main Business Rules

- Roles supported: `admin`, `instructor`, `student`
- Students must be enrolled before they can access or complete lessons
- Completing the same lesson twice raises a domain error instead of silently mutating state
- An instructor can only manage their own courses
- A course with active enrollments cannot be deleted
- Progress is calculated as completed lessons divided by total lessons in the course

## Project Layout

```text
src/learnflow/
  application/
  domain/
  infrastructure/
tests/
```

## Running Tests

Create and activate a virtual environment, install the project in editable mode, then run the standard library `unittest` suite.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
python -m unittest discover -s tests -v
```

## Running The Demo

After installing the project in editable mode, run:

```powershell
learnflow-demo
```

This executes a small end-to-end scenario: creates users, creates a course, enrolls a student, completes lessons, and prints progress updates.

## System Design Notes

ASCII architecture view:

```text
                         +-----------------------------+
                         |   LearningManagementService |
                         |   application orchestration |
                         +-------------+---------------+
                                       |
                  +--------------------+--------------------+
                  |                    |                    |
                  v                    v                    v
         +----------------+   +----------------+   +----------------------+
         | UserRepository |   | CourseRepo     |   | EnrollmentRepository |
         |    interface   |   |   interface    |   |      interface       |
         +--------+-------+   +--------+-------+   +----------+-----------+
                  |                    |                      |
                  +--------------------+----------------------+
                                       |
                                       v
                    +----------------------------------------+
                    |     In-memory infrastructure layer     |
                    | users / courses / enrollments storage  |
                    +----------------------------------------+


     +--------+        +------------+        +---------+        +--------+
     |  User  | -----> | Enrollment | -----> | Course  | -----> | Module |
     +--------+        +------------+        +----+----+        +----+---+
                                                     |                |
                                                     | contains        | contains
                                                     v                v
                                               +-----------------------------+
                                               |           Lesson            |
                                               | abstract base content type  |
                                               +------+-----------+----------+
                                                      |           |
                                                      |           |
                                           +----------+--+    +---+-----------+
                                           | VideoLesson |    |  QuizLesson   |
                                           +-------------+    +---------------+
                                                      |
                                                      +----------------------+
                                                      |   DocumentLesson     |
                                                      +----------------------+
```

Simple flow:

1. Users and courses are persisted through repository interfaces.
2. `LearningManagementService` orchestrates enrollment, access validation, progress tracking, and course lifecycle actions.
3. Infrastructure repositories provide the current in-memory backing store.

High-level model:

```text
User -> Enrollment -> Course -> Module -> Lesson
```

Each `Enrollment` owns progress state for one student-course pair, which keeps course structure immutable from the perspective of learner progress operations.
