"""Prepare final answers for judges without editing the raw evidence."""

import re

_NAME = r"\x60?\$?refinetale\x60?"
_ATTRIBUTION = re.compile(
    rf"(?:{_NAME}[ \t]*(?:スキル)?(?:の方針に従い|に従い|の観点では|を使い|を使用し)、"
    rf"|(?:I )?(?:used|followed) (?:the )?{_NAME}(?: skill)?[.,][ \t]*"
    r"|スキル(?:あり|なし)で実施しました。)",
    re.IGNORECASE,
)
_DISCLOSURE = re.compile(
    r"refinetale|スキル(?:あり|なし)|\b(?:with|without) (?:the |a )?skill\b",
    re.IGNORECASE,
)


def blind_answer(answer: str) -> str:
    cleaned = _ATTRIBUTION.sub("", answer).strip()
    # Unknown phrasing may carry technical evidence. Do not silently drop a
    # sentence, alter a code sample or send a disclosed condition to judges.
    if _DISCLOSURE.search(cleaned):
        raise ValueError("Condition disclosure in final answer; review wording before grading")
    return cleaned
