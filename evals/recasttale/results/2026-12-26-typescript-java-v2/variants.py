"""Mutate upstream code one change at a time."""

from pathlib import Path

pkg = Path("com.eclipsesource.json/src/main/java/com/eclipsesource/json")


def replace_at(s, old, new, i=0):
    start = 0
    for _ in range(i + 1):
        start = s.index(old, start) + len(old)
    return s[: start - len(old)] + new + s[start:]


def variants(base, lang):
    if lang == "ts":
        p = Path("src/withTimeout.ts")
        s = (base / p).read_text()
        for i, op in enumerate(["acquire", "waitForUnlock"]):
            for tag, old, new in [
                ("mutex", "priority = weightOrPriority;", "priority = undefined;"),
                (
                    "default",
                    "weight = weightOrPriority;",
                    "weight = weightOrPriority; if (weight === undefined) priority = undefined;",
                ),
                ("negative", "weight <= 0", "weight === 0"),
            ]:
                yield op + "_" + tag, p, replace_at(s, old, new, i)
        p = Path("src/Semaphore.ts")
        s = (base / p).read_text()
        for i, tag in enumerate(["queue", "waiter"]):
            yield (
                tag + "_ties",
                p,
                replace_at(
                    s, "priority <= other.priority", "priority < other.priority", i
                ),
            )
    else:
        p = pkg / "JsonObject.java"
        s = (base / p).read_text()
        for op in ["add", "set"]:
            start = s.index(
                "public JsonObject " + op + "(String name, JsonValue value)"
            )
            yield (
                op + "_null",
                p,
                s[:start]
                + replace_at(
                    s[start:],
                    "if (name == null) {",
                    'if (name == null && value == null) throw new NullPointerException("value is null");\n      if (name == null) {',
                ),
            )
        yield (
            "virtual_add",
            p,
            replace_at(
                s,
                "table.add(name, names.size());\n      names.add(name);\n      values.add(value);",
                "add(name, value);",
            ),
        )
        yield (
            "first",
            p,
            replace_at(
                s, "int index = indexOf(name);", "int index = names.indexOf(name);"
            ),
        )
        p = pkg / "Json.java"
        s = (base / p).read_text()
        for kind, other in [("Float", "Double"), ("Double", "Float")]:
            old = kind + ".toString(value)"
            yield (
                kind + "_zero",
                p,
                replace_at(s, old, kind + ".toString(value == 0 ? 0 : value)"),
            )
            yield (
                kind + "_precision",
                p,
                replace_at(s, old, other + ".toString((" + other.lower() + ")value)"),
            )
