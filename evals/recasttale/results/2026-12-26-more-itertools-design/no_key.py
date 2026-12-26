"""Exploratory variant. Use upstream code with just the candidate test changes."""

import sys

import mutations

mutations.variants["no_key"] = (
    "is_sorted",
    "next(b, None)",
    "next(b, None)\n    if key is None:\n        a = iter(list(a))",
)
sys.argv[1:] = ["no_key"]
mutations.run()
