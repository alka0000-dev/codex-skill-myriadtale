"""Exploratory probes outside the preselected observations."""

import json
from cachetools import TTLCache, TLRUCache, cached, cachedmethod


class Alias:
    pass


class Lock:
    def __init__(self):
        self.n = 0

    def __enter__(self):
        self.n += 1
        if self.n == 2:
            raise ValueError("enter")

    def __exit__(self, *args):
        pass


def observe(fn):
    try:
        return fn()
    except Exception as ex:
        return [type(ex).__name__, str(ex)]


results = {}
for cls in [TTLCache, TLRUCache]:

    class Derived(cls):
        @property
        def __class__(self):
            return Alias

    cache = Derived(2, 2 if cls is TTLCache else lambda k, v, t: t + 2)
    results[cls.__name__] = observe(cache.popitem)

for method in [True, False]:
    lock = Lock()
    if method:
        wrapper = cachedmethod(lambda obj: {}, lock=lambda obj: lock)(lambda obj: 42)
        results["method"] = observe(lambda: wrapper(object()))
    else:
        wrapper = cached({}, lock=lock)(lambda: 42)
        results["function"] = observe(wrapper)

print(json.dumps(results))
