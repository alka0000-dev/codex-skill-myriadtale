"""Exploratory comparison trace, outside the scored observations."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import more_itertools as mi  # noqa: E402


class Index(int):
    def __lt__(self, other):
        events.append(["lt", other])
        return super().__lt__(other)

    def __ge__(self, other):
        events.append(["ge", other])
        return super().__ge__(other)


results = {}
for name in (
    "nth_combination",
    "nth_combination_with_replacement",
    "nth_permutation",
    "nth_product",
):
    events = []
    fn = getattr(mi, name)
    if name == "nth_product":
        value = fn(Index(1), "abc", "xy")
    else:
        value = fn("abc", 2, Index(1))
    results[name] = [value, events]

print(json.dumps(results))
