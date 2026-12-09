from enum import IntEnum, StrEnum

MINUTES_PER_QUESTION = 3


class InterviewRound(StrEnum):
    HR = "HR"
    TECHNICAL = "TECHNICAL"
    CODING = "CODING"
    SYSTEM_DESIGN = "SYSTEM_DESIGN"
    BEHAVIORAL = "BEHAVIORAL"


class Difficulty(StrEnum):
    EASY = "EASY"
    MEDIUM = "MEDIUM"
    HARD = "HARD"


class InterviewDuration(IntEnum):
    MINUTES_15 = 15
    MINUTES_30 = 30
    MINUTES_60 = 60

    @property
    def max_questions(self) -> int:
        return self.value // MINUTES_PER_QUESTION


class SessionStatus(StrEnum):
    CREATED = "CREATED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    EXPIRED = "EXPIRED"


class QuestionStatus(StrEnum):
    PENDING = "PENDING"
    ANSWERED = "ANSWERED"
    SKIPPED = "SKIPPED"
