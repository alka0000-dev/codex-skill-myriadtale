"""Run against the checkout on PYTHONPATH."""

import json
from itertools import product
from cachetools import Cache, cached, cachedmethod, TTLCache, TLRUCache, func, keys

data = {}


def call(fn, *args):
    try:
        return ["ok", fn(*args)]
    except Exception as exc:
        return [type(exc).__name__, str(exc)]


class Lock:
    def __init__(self, events):
        self.events = events

    def __enter__(self):
        self.events.append("enter")

    def __exit__(self, *args):
        self.events.append("exit")


def memo(method, info, locked, mode):
    events = []
    lock = Lock(events) if locked else None
    cache = None if mode == "off" else Cache(0) if mode == "large" else {}

    def compute(*args):
        events.append("compute")
        if mode == "race":
            cache[keys.hashkey(1)] = "existing"
        if mode == "error":
            raise ValueError("compute")
        return "new"

    if method:
        w = cachedmethod(lambda obj: cache, lock=(lambda obj: lock) if lock else None)(
            compute
        )
        args = (object(), 1)
    else:
        w = cached(cache, lock=lock, info=info)(compute)
        args = (1,)
    results = [call(w, *args), call(w, *args)]
    if info:
        results.append(w.cache_info())
    w.cache_clear(*args[:-1])
    if info:
        results.append(w.cache_info())
    data[str((method, info, locked, mode))] = [results, events]


for method, info, locked, mode in product(
    [False, True],
    [False, True],
    [False, True],
    ["normal", "off", "race", "large", "error"],
):
    if not (method and info):
        memo(method, info, locked, mode)


def timed(cls, size, now, touch):
    ticks = []
    t = 0

    def timer():
        ticks.append(t)
        return t

    c = cls(4, 2 if cls is TTLCache else lambda k, v, t: t + 2, timer=timer)
    for i in range(size):
        t = i
        c[i] = i
    if touch and size:
        c[0]
    t = now
    ticks.clear()
    result = call(c.popitem)
    data[str((cls.__name__, size, now, touch))] = [
        result,
        list(map(str, ticks)),
        list(c.items()),
    ]


for params in product(
    [TTLCache, TLRUCache], [0, 1, 2], [1, 2, 3, float("nan")], [False, True]
):
    timed(*params)

for factory, size, typed in product(
    [func.fifo_cache, func.lfu_cache, func.lru_cache],
    ["bare", None, 0, 2],
    [False, True],
):

    def value(x):
        return type(x).__name__

    w = (
        factory(value, typed=typed)
        if size == "bare"
        else factory(size, typed=typed)(value)
    )
    data[str((factory.__name__, size, typed))] = [
        type(w.cache).__name__,
        w.cache_parameters(),
        [w(i) for i in [1, 1.0, 2, 1, 3, 2]],
        w.cache_info(),
    ]
assert len(data) == 102
print(json.dumps(data, sort_keys=True, allow_nan=False))
