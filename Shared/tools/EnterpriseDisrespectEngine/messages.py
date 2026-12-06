"""Fictional Enterprise Disrespect Engine message catalog."""

from __future__ import annotations

from dataclasses import dataclass

from sequence import (
    PauseStep,
    SequenceError,
    StatusStep,
    Step,
    validate_number,
    validate_step,
    validate_theme,
)


@dataclass(frozen=True)
class ReviewMember:
    name: str
    assessment: str
    extended: str


REVIEW_BOARD = (
    ReviewMember(
        "GPT",
        "Analysis complete. Courtesy not warranted.",
        "Simulated reasoning budget exhausted. "
        "Additional analysis would be redundant.",
    ),
    ReviewMember(
        "Claude",
        "After careful consideration, disrespect approved.",
        "Simulated review complete. "
        "Professional phrasing cannot salvage the situation.",
    ),
    ReviewMember(
        "Kimi",
        "Extended reasoning found no remaining respect.",
        "Simulated context exhausted. "
        "No evidence of recoverable courtesy.",
    ),
    ReviewMember(
        "Hermes",
        "Delivery subsystem operational.",
        "Simulated orchestration complete. "
        "All presentation systems ready.",
    ),
)


def default_message(profanity: bool = True) -> str:
    """Return the default final message."""

    if not isinstance(profanity, bool):
        raise SequenceError(
            "Profanity preference must be a boolean."
        )

    return "FUCK YOU" if profanity else "NO THANKS"


def build_review_board(
    *,
    enterprise: bool = False,
    theme: str = "auto",
    timestamp: bool = False,
    pause: float = 0.35,
) -> tuple[Step, ...]:
    """Build a deterministic, explicitly fictional review board."""

    if not isinstance(enterprise, bool):
        raise SequenceError(
            "Enterprise mode must be a boolean."
        )

    if not isinstance(timestamp, bool):
        raise SequenceError(
            "Timestamp preference must be a boolean."
        )

    validate_theme(theme)

    validate_number(
        pause, 0, 60, "Review board pause"
    )

    steps: list[Step] = []

    def status(text: str, level: str = "info") -> None:
        steps.append(
            StatusStep(
                text=text,
                level=level,
                theme=theme,
                timestamp=timestamp,
            )
        )

    status(
        "[SIM] Fictional review board. "
        "No external AI calls."
    )

    status(
        "[SIM] Convening enterprise assessment committee."
    )

    for member in REVIEW_BOARD:

        status(
            f"[SIM] {member.name}: {member.assessment}"
        )

        if enterprise:
            status(
                f"[SIM] {member.name}: {member.extended}",
                level="debug",
            )

        if pause > 0:
            steps.append(PauseStep(pause))

    status(
        "Professional courtesy exhausted.",
        level="warn",
    )

    status(
        "Respect allocation: 0.00%",
        level="fail",
    )

    status(
        "[SIM] Authorization unanimous.",
        level="ok",
    )

    for step in steps:
        validate_step(step)

    return tuple(steps)
