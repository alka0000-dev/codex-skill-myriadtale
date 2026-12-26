"""Mask evaluation paths without treating account names as code tokens."""

import re
from pathlib import Path


def sanitize_text(text: str, replacements: list[tuple[str, str]]) -> str:
    for source, target in sorted(replacements, key=lambda item: -len(item[0])):
        text = text.replace(source, target)

    home = Path.home()
    if home.name:
        # Handle native, slash-normalized and JSON-escaped paths.
        paths = {str(home), home.as_posix(), str(home).replace("\\", "\\\\")}
        for path in paths:
            text = re.sub(re.escape(path) + r"""(?=$|[/\\\s"'<>:])""", "<USER_HOME>", text)
    return text
